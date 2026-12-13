#!/usr/bin/env python3
"""Check extractor/product alignment and every raw quire bit against Fraction.

Only an output-local copy of Quire.bsv gains a guarded observation method.
The input snapshot remains immutable. No encoder/rounded output is involved.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import random
import re

from baseline import ROOT, run
from reference import decode, encode, power2, required_product_fraction
from reference_model import decode as variant_decode
def decode(word, es, rs):
    assert (es,rs) == (2,6)
    return variant_decode(word)


def vectors(es, rs):
    """Explicit regime/exponent coverage plus deterministic cancellation chains."""
    rows = []
    total = 0

    def init(word, name):
        nonlocal total
        total = decode(word, es, rs=rs)
        rows.append(dict(kind='init', x=word, y=0, total=total, name=name))

    def product(x, y, name):
        nonlocal total
        value = decode(x, es, rs=rs) * decode(y, es, rs=rs)
        total += value
        rows.append(dict(kind='product', x=x, y=y, product=value,
                         total=total, name=name))

    one = encode(1, es, rs=rs)
    minpos = 1 << (31-rs)
    init(one, 'init_one')
    init((-one) & 0xffffffff, 'init_negative_one')
    init(0, 'init_zero')
    product(0, one, 'zero_left')
    product((-one) & 0xffffffff, 0, 'zero_right')
    # Attain the exact product lattice, then cancel all but its bottom bit.
    a, b = minpos+1, minpos
    product(a, a, 'lattice_square')
    product((-a) & 0xffffffff, b, 'lattice_cross_1')
    product((-a) & 0xffffffff, b, 'lattice_cross_2')
    product(b, b, 'lattice_residual')
    # Traverse every canonical regime/exponent with first/last fraction bits.
    for k in range(-(rs-1), rs-1):
        prefix = ('1'*(k+1)+'0') if k >= 0 else ('0'*(-k)+'1')
        f = 31-len(prefix)-es
        for exponent in range(1 << es):
            for fraction in (0, 1, (1 << f)-1):
                word = int(prefix+f'{exponent:0{es}b}'+f'{fraction:0{f}b}', 2)
                init(0, f'reset_k{k}_e{exponent}_f{fraction}')
                product(word, word, 'square')
                product((-word) & 0xffffffff, word, 'exact_cancel')
    # Widely separated values force long carry/borrow and negative accumulators.
    rng = random.Random(20261011)
    low = minpos
    high = (((1 << (rs-1))-1) << (32-rs)) | (low-1)
    init(0, 'random_reset')
    for i in range(128):
        x, y = rng.randint(low, high), rng.randint(low, high)
        if rng.randrange(2): x = (-x) & 0xffffffff
        if rng.randrange(2): y = (-y) & 0xffffffff
        product(x, y, f'random_{i}')
    # Sum through powers on either side of each 32-bit segment boundary.
    init(0, 'segments_reset')
    for exponent in range(-(rs-1)*(1 << es), (rs-1)*(1 << es)):
        word = encode(power2(exponent), es, rs=rs)
        product(word, one, f'power_{exponent}')
        product((-word) & 0xffffffff, one, f'borrow_{exponent}')
    for x in (1, 0x7fffffff):
        for y in (1, 0x7fffffff):
            init(0, "extreme_reset")
            product(x,y,"extreme")
            product((-x) & 0xffffffff,y,"extreme_cancel")
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source', type=Path, required=True)
    ap.add_argument('--directory', type=Path, required=True)
    ap.add_argument('--burst', action='store_true',
                    help='Drain/check only at initialization boundaries, allowing overlapping additions')
    a = ap.parse_args()
    src, out = a.source.resolve(), a.directory.resolve()
    m = json.loads((Path(__file__).with_name('raw_inputs.json')).read_text())
    for name, expected_hash in m['source_sha256'].items():
        if hashlib.sha256((src/name).read_bytes()).hexdigest() != expected_hash:
            raise ValueError(f'Input snapshot differs from its manifest: {name}')
    es, rs = m['configuration']['es'], m['configuration']['rs']
    types = (src/'Melodica/src_bsv/lib/Posit_User_Types.bsv').read_text()
    width = int(re.search(r'typedef\s+(\d+)\s+QuireWidth;', types)[1])
    fraction = width//2-16
    if fraction < required_product_fraction(es, rs):
        raise ValueError('Snapshot cannot represent the full exact product lattice')
    out.mkdir(parents=True, exist_ok=False)
    rows = vectors(es, rs)
    check_indices = [i for i, r in enumerate(rows) if not a.burst or
                     r['kind'] == 'init' or i == len(rows)-1 or rows[i+1]['kind'] == 'init']
    def bits(value):
        scaled = value*(1 << fraction)
        if scaled.denominator != 1:
            raise ValueError('Nonintegral exact oracle value')
        if not -(1 << (width-1))+1 <= scaled < (1 << (width-1)):
            raise ValueError('Oracle exceeds finite quire range')
        return scaled.numerator & ((1 << width)-1)
    serialized = [{**r, 'total': str(r['total']),
                   'product': str(r.get('product', 0)),
                   'expected_raw': hex(bits(r['total']))} for r in rows]
    (out/'oracle.json').write_text(json.dumps(serialized, indent=2)+'\n')
    qpath = src/'Melodica/src_bsv/Fused_Op/Quire.bsv'
    original = qpath.read_text()
    instrumented = original.replace('interface Quire_IFC;',
        'interface Quire_IFC;\n   method Quire debug_raw;')
    instrumented = instrumented.replace('   interface Get read_rsp =',
        '   method Quire debug_raw if (!seg_adder.busy && !rg_read_busy && rg_seg_zero_upd);\n'
        '      return pack (readVReg (vrg_quire));\n   endmethod\n\n   interface Get read_rsp =')
    instrumented = instrumented.replace('   method Action accumulate (Quire_Acc q) if (!rg_read_busy);',
        '   method Action accumulate (Quire_Acc q) if (!rg_read_busy);\n'
        '      if (seg_adder.busy) $display ("RAW_OVERLAPPING_ADDITION");')
    if instrumented.count('method Quire debug_raw') != 2:
        raise ValueError('Observation method insertion failed')
    (out/'Quire.bsv').write_text(instrumented)
    table = []
    for i, row in enumerate(rows):
        table.append(f"{i}: return tuple5 ({'True' if row['kind']=='init' else 'False'}, "
                     f"32'h{row['x']:08x}, 32'h{row['y']:08x}, "
                     f"{width}'h{bits(row.get('product', 0)):x}, {width}'h{bits(row['total']):x});")
    group_table = []
    begin = 0
    for end in check_indices:
        for i in range(begin, end+1):
            group_table.append(f'{i}: return {end};')
        begin = end+1
    tb = '''package RawQuireTb;
import GetPut :: *;
import ClientServer :: *;
import FIFO :: *;
import Quire :: *;
import Extracter :: *;
import Multiplier_fma :: *;
import Posit_User_Types :: *;
import Posit_Numeric_Types :: *;
import Fused_Commons :: *;
function Tuple5 #(Bool, Posit, Posit, Quire, Quire) operation (UInt #(16) pc);
   case (pc)
'''+'\n'.join(table)+'''
      default: return tuple5 (False, 0, 0, 0, 0);
   endcase
endfunction
function UInt #(16) group_end (UInt #(16) pc);
   case (pc)
'''+ '\n'.join(group_table)+'''
      default: return pc;
   endcase
endfunction
(* synthesize *)
module mkRawQuireTb (Empty);
   Server #(Posit, Posit_Extract) ext1 <- mkExtracter (0);
   Server #(Posit, Posit_Extract) ext2 <- mkExtracter (0);
   Server #(Tuple2 #(Posit_Extract, Posit_Extract), Quire_Acc) mul <- mkMultiplier (0);
   Quire_IFC quire <- mkQuire (0);
   Reg #(UInt #(16)) pc <- mkReg (0);
   Reg #(UInt #(16)) next_issue <- mkReg (0);
   Reg #(UInt #(16)) limit <- mkReg (0);
   Reg #(Bool) waiting <- mkReg (False);
   FIFO #(UInt #(16)) extract_indices <- mkSizedFIFO (4);
   FIFO #(UInt #(16)) multiply_indices <- mkSizedFIFO (4);
   Reg #(UInt #(32)) cycles <- mkReg (0);
   rule timeout;
      cycles <= cycles + 1;
      if (cycles == 100000) begin $display ("RAW_TIMEOUT"); $finish (1); end
   endrule
   rule issue (!waiting && next_issue <= limit);
      match {.initialize, .x, .y, .product, .expected} = operation (next_issue);
      ext1.request.put (x);
      ext2.request.put (y);
      extract_indices.enq (next_issue);
      next_issue <= next_issue + 1;
   endrule
   rule extract;
      let index = extract_indices.first;
      extract_indices.deq;
      match {.initialize, .x, .y, .product, .expected} = operation (index);
      let p1 <- ext1.response.get;
      let p2 <- ext2.response.get;
      if (initialize) begin quire.init (p1); pc <= index; waiting <= True; end
      else begin mul.request.put (tuple2 (p1, p2)); multiply_indices.enq (index); end
   endrule
   rule accumulate;
      let index = multiply_indices.first;
      multiply_indices.deq;
      match {.initialize, .x, .y, .product, .expected} = operation (index);
      let q <- mul.response.get;
      Quire raw_product = zeroExtend (q.qif);
      if (q.sign == 1) raw_product = twos_complement (raw_product);
      if (q.meta.zi == ZERO) raw_product = 0;
      if (q.meta.nan || raw_product != product) begin
         $display ("RAW_PRODUCT_FAIL index=%0d x=%h y=%h expected=%h actual=%h", index, x, y, product, raw_product);
         $finish (1);
      end
      quire.accumulate (q);
      $display ("RAW_PRODUCT_PASS index=%0d", index);
      if (index == limit) begin pc <= index; waiting <= True; end
   endrule
   rule check (waiting);
      match {.initialize, .x, .y, .product, .expected} = operation (pc);
      let actual = quire.debug_raw;
      if (actual != expected) begin
         $display ("RAW_QUIRE_FAIL index=%0d expected=%h actual=%h", pc, expected, actual);
         $finish (1);
      end
      $display ("RAW_CASE_PASS index=%0d", pc);
      limit <= group_end (pc + 1);
      waiting <= False;
'''+f'''      if (pc == {len(rows)-1}) begin
         $display ("RAW_QUIRE_PASS checks={len(rows)} width={width} fraction={fraction}");
         $finish (0);
      end
'''+'''   endrule
endmodule
endpackage
'''
    (out/'RawQuireTb.bsv').write_text(tb)
    mel, code = src/'Melodica/src_bsv', src/'Learn_Bluespec_and_RISCV_Design/Code'
    paths = [out, mel, mel/'Fused_Op', mel/'lib', mel/'common',
             code/'vendor/bsc-contrib_Misc', code/'src_Common']
    env = dict(os.environ, PATH=str(Path(os.environ.get('BSC',ROOT/'bsc/bin/bsc')).parent)+':'+os.environ['PATH'])
    dirs = ['-bdir', out, '-simdir', out, '-info-dir', out]
    result = dict(source=str(src), es=es, rs=rs, quire_width=width,
                  fraction_bits=fraction, checks=len(rows), raw_checks=len(check_indices),
                  burst=a.burst, status='INCOMPLETE',
                  created_utc=datetime.now(timezone.utc).isoformat(),
                  source_manifest_sha256=hashlib.sha256((Path(__file__).with_name('raw_inputs.json')).read_bytes()).hexdigest(),
                  quire_original_sha256=hashlib.sha256(original.encode()).hexdigest(),
                  runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  instrumentation='output-local guarded read-only raw observation; '+
                      ('overlapping additions, drain at initialization boundaries' if a.burst else 'serialized operations'))
    (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    try:
        run([Path(os.environ.get('BSC',ROOT/'bsc/bin/bsc')), '-u', '-sim', '-g', 'mkRawQuireTb', *dirs,
             '-p', ':'.join(map(str, paths))+':+', out/'RawQuireTb.bsv'], out, out/'compile.log', env)
        run([Path(os.environ.get('BSC',ROOT/'bsc/bin/bsc')), '-sim', '-e', 'mkRawQuireTb', *dirs,
             '-o', out/'simulator'], out, out/'link.log', env)
        completed = run([out/'simulator'], out, out/'simulation.log', env, timeout=30, check=False)
        log = (out/'simulation.log').read_text()
        passed = re.findall(r'^RAW_CASE_PASS index=(\d+)$', log, re.M)
        products = re.findall(r'^RAW_PRODUCT_PASS index=(\d+)$', log, re.M)
        result['passed_checks'] = len(passed)
        result['passed_products'] = len(products)
        result['overlapping_additions'] = log.count('RAW_OVERLAPPING_ADDITION')
        result['status'] = 'REFERENCE_PASS' if (completed.returncode == 0 and
            (not a.burst or result['overlapping_additions'] > 0) and
            passed == [str(i) for i in check_indices] and
            products == [str(i) for i, r in enumerate(rows) if r['kind'] == 'product'] and
            f'RAW_QUIRE_PASS checks={len(rows)} width={width} fraction={fraction}' in log) else 'FAIL'
    except Exception as exc:
        result['status'] = 'INFRASTRUCTURE_FAILURE'
        result['error'] = str(exc)
        raise
    finally:
        result['evidence_sha256'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in out.iterdir() if p.is_file() and
            (p.suffix in ('.bsv', '.log') or p.name == 'oracle.json')}
        (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result))
    if result['status'] != 'REFERENCE_PASS':
        raise RuntimeError('Raw quire regression failed; retained output logs')


if __name__ == '__main__':
    main()
