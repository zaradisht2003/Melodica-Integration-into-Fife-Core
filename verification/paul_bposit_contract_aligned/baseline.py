#!/usr/bin/env python3
"""Snapshot, build and test without changing the working RTL or old results."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from datetime import datetime, timezone

ROOT = Path(os.environ.get("ORIGINAL_ROOT", Path(__file__).resolve().parents[2]))


def run(args, cwd, log, env=None, timeout=600, check=True):
    with log.open('w') as out:
        out.write(json.dumps([str(a) for a in args]) + '\n')
        out.flush()
        return subprocess.run([str(a) for a in args], cwd=cwd, env=env,
                              stdout=out, stderr=subprocess.STDOUT, check=check, timeout=timeout)


def prepare(dest, es, rs, correctness_fixes=False, retire_fence=False):
    dest.mkdir(parents=True, exist_ok=False)
    code = ROOT / 'Learn_Bluespec_and_RISCV_Design/Code'
    for name in ('src_Top', 'src_Fife', 'src_Common', 'vendor'):
        shutil.copytree(code / name, dest / 'Code' / name)
    shutil.copytree(ROOT / 'Melodica/src_bsv', dest / 'Melodica/src_bsv', symlinks=True)
    shutil.copy2(ROOT / 'scripts/generate_posit_config.py', dest / 'generator.py')
    spec = importlib.util.spec_from_file_location('generator', dest / 'generator.py')
    gen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gen)
    valid, reason = gen.validate_config(es, rs)
    if not valid:
        raise ValueError(reason)
    lib = dest / 'Melodica/src_bsv/lib'
    # Pure string generators only: configure_posit would mutate the live sources.
    for name, source in {
        'Posit_Numeric_Types.bsv': gen.generate_posit_numeric_types(es),
        'Posit_User_Types.bsv': gen.generate_posit_user_types(es, rs),
        'Extracter.bsv': gen.generate_extracter(es, rs),
        'Normalizer_2stage.bsv': gen.generate_normalizer(es, rs),
    }.items():
        (lib / name).write_text(source)
    if correctness_fixes:
        from fixes import apply_fixes
        apply_fixes(lib, es, rs)
    if retire_fence:
        from retirement import apply_retirement_fence
        apply_retirement_fence(dest/'Code')
    manifest = {
        'created_utc': datetime.now(timezone.utc).isoformat(),
        'parent_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
        'branch': subprocess.check_output(['git', 'branch', '--show-current'], cwd=ROOT, text=True).strip(),
        'configuration': {'es': es, 'rs': rs, 'legacy_quire': gen.compute_quire_metrics(es, rs),
                          'correctness_fixes': correctness_fixes,
                          'retire_fence': retire_fence,
                          'types_source': (lib/'Posit_User_Types.bsv').read_text()},
        'source_sha256': {str(p.relative_to(dest)): hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in sorted(dest.rglob('*')) if p.is_file()},
        'tool_versions': {},
        'correctness': 'UNVERIFIED',
    }
    for name, args in {'bsc': [ROOT/'bsc/bin/bsc', '-v'], 'verilator': ['verilator', '--version'],
                       'yosys': ['yosys', '-V'], 'gcc': ['riscv64-unknown-elf-gcc', '--version']}.items():
        manifest['tool_versions'][name] = subprocess.check_output(args, text=True).splitlines()[0]
    (dest / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    (dest / 'initial_git_status.txt').write_text(subprocess.check_output(['git', 'status', '--short'], cwd=ROOT, text=True))


def build(dest):
    for name in ('build_v', 'verilog'):
        (dest / name).mkdir(exist_ok=True)
    code = dest / 'Code'
    mel = dest / 'Melodica/src_bsv'
    paths = [code/n for n in ('src_Top', 'src_Fife', 'src_Common', 'vendor/bsc-contrib_Misc', 'vendor/RVFI_DII_Types')]
    paths += [mel] + [mel/n for n in ('common', 'Fused_Op', 'lib', 'FtoP', 'QtoP', 'PtoF', 'PtoQ', 'Adder', 'Multiplier', 'Divider')]
    dirs = ['-bdir', 'build_v', '-info-dir', 'build_v', '-vdir', 'verilog']
    bsc = Path(os.environ.get('BSC', ROOT / 'bsc/bin/bsc'))
    run([bsc, '-u', '-elab', '-verilog', *dirs, '-D', 'RV32', '-D', 'STANDALONE',
         '-use-dpi', '-keep-fires', '-aggressive-conditions', '-no-warn-action-shadowing',
         '-show-range-conflict', '-opt-undetermined-vals', '-unspecified-to', 'X',
         '-show-schedule', '-steps-max-intervals', '500', '-steps-warn-interval', '1000000',
         '-p', ':'.join(map(str, paths))+':+', code/'src_Top/Top.bsv'], dest, dest/'compile.log')
    run([bsc, '-verilog', '-vsim', 'verilator', '-use-dpi', '-keep-fires', *dirs,
         '-e', 'mkTop', '-o', 'simulator', '-Xc', '-O3', '-Xc++', '-O3',
         code/'src_Top/C_Mems_Devices.c', code/'src_Top/UART_model.c',
         code/'vendor/EDB/Dbg_Pkts.c', code/'vendor/EDB/BDPI_RSPS_TCP_server.c'], dest, dest/'link.log')


def simulate(dest, assembly):
    # A build may still be linking even after Verilog generation succeeds.
    if not (dest/'simulator').is_file() or 'Verilog binary file created: simulator' not in (dest/'link.log').read_text():
        raise RuntimeError('Simulator link has not completed; no test was started')
    out = dest / 'tests' / assembly.stem
    out.mkdir(parents=True, exist_ok=False)
    shutil.copy2(assembly, out/'program.S')
    run(['riscv64-unknown-elf-gcc', '-march=rv32i', '-mabi=ilp32', '-c', 'program.S', '-o', 'program.o'], out, out/'assemble.log')
    run(['riscv64-unknown-elf-ld', '-m', 'elf32lriscv', '-Ttext', '0x80000000', 'program.o', '-o', 'program.elf'], out, out/'ld.log')
    run(['riscv64-unknown-elf-objcopy', '-O', 'binary', 'program.elf', 'program.bin'], out, out/'objcopy.log')
    binary = (out/'program.bin').read_bytes()
    binary += b'\0' * (-len(binary) % 4)
    memhex = out/'program.memhex32'
    memhex.write_text('@20000000\n' + ''.join(f'{int.from_bytes(binary[i:i+4], "little"):08X}\n' for i in range(0, len(binary), 4)))
    env = dict(os.environ, MEMHEX32=str(memhex))
    completed = run([dest/'simulator', '+tohost', '+log'], out, out/'simulation.log', env, timeout=30, check=False)
    # Require one explicit terminal marker, never substring "PASS".
    import re
    log = (out/'simulation.log').read_text()
    markers = re.findall(r'GPIO tohost (PASS|FAIL)', log)
    result = {'termination': 'PASS' if markers == ['PASS'] and completed.returncode == 0 else 'FAIL',
              'returncode': completed.returncode,
              'arithmetic_correctness': 'UNVERIFIED (depends on assembly assertions)',
              'program_sha256': hashlib.sha256(binary).hexdigest()}
    for key in ('CYCLES', 'INSTRET', 'STALL', 'FLUSH'):
        values = re.findall(rf'^BENCHMARK_{key}:\s*(\d+)\s*$', log, re.M)
        result[key.lower()] = int(values[-1]) if values else None
    if result['cycles'] and result['instret'] is not None:
        result['ipc'] = result['instret'] / result['cycles']
    (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result))
    if result['termination'] != 'PASS':
        raise RuntimeError(f'Explicit terminal PASS missing: {out}')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('action', choices=['prepare', 'build', 'simulate'])
    ap.add_argument('--directory', type=Path, required=True)
    ap.add_argument('--es', type=int, default=2)
    ap.add_argument('--rs', type=int, default=6)
    ap.add_argument('--assembly', type=Path)
    ap.add_argument('--correctness-fixes', action='store_true')
    ap.add_argument('--retire-fence', action='store_true')
    a = ap.parse_args()
    dest = a.directory.resolve()
    if a.action == 'prepare':
        prepare(dest, a.es, a.rs, a.correctness_fixes, a.retire_fence)
    elif a.action == 'build':
        build(dest)
    else:
        if a.assembly is None:
            ap.error('--assembly is required for simulate')
        simulate(dest, a.assembly.resolve())


if __name__ == '__main__':
    main()
