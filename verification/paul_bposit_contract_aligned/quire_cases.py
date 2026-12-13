"""Standalone PositCore requests and exact dot-product checks."""
from fractions import Fraction
from pathlib import Path
import sys

from cases import csv_file
from reference_model import decode, encode

ONE = 0x40000000
NEG_ONE = 0xc0000000
TWO = 0x48000000
MAX = 0x7fffffff
NAR = 0x80000000
MID_FACTOR = encode(Fraction(1, 2**14))
assert decode(MID_FACTOR)**2 == Fraction(1, 2**28)
products = [(ONE, ONE), (TWO, ONE), (NEG_ONE, ONE)]
cases = [
    ("power_on_zero", None, []),
    ("single_exact", 0, [(TWO, TWO)]),
    ("multiple_positive", 0, [(ONE, ONE), (TWO, TWO)]),
    ("mixed", 0, products),
    ("reordered", 0, list(reversed(products))),
    ("exact_cancel", 0, [(ONE, ONE), (ONE, NEG_ONE)]),
    ("minimum_times_maximum", 0, [(1, MAX)]),
    ("maximum_squared", 0, [(MAX, MAX)]),
    ("minimum_squared", 0, [(1, 1)]),
    ("canonical_quire_underflow", 0, [(0x02000000, 0x02000000)]),
    ("midpoint_even_low", 0, [(ONE, ONE), (MID_FACTOR, MID_FACTOR)]),
    ("midpoint_even_high", 0, [(ONE+1, ONE), (MID_FACTOR, MID_FACTOR)]),
    ("nar_product", 0, [(NAR, ONE)]),
    ("nar_times_zero", 0, [(NAR, 0)]),
    ("nar_sticky", 0, [(NAR, ONE), (ONE, ONE)]),
    ("reset_after_nar", 0, []),
    ("negative_init", NEG_ONE, []),
]

if len(sys.argv) == 1:
    ops = []
    for _, init, pairs in cases:
        if init is not None:
            ops.append(init << 32)
        ops.extend((1 << 64) | (a << 32) | b for a,b in pairs)
        ops.append(2 << 64)
    Path("quire.hex").write_text("".join(f"{x:017x}\n" for x in ops))
    print(len(ops))
else:
    rows = []
    log = Path(sys.argv[1]).read_text().splitlines()
    for line in log:
        if not line.startswith("Q "):
            continue
        _, index, observed, invalid = line.split()
        assert int(index) == len(rows)
        name, init, pairs = cases[int(index)]
        operands = [(decode(a),decode(b)) for a,b in pairs]
        expected = (None if any(None in pair for pair in operands) else
                    decode(init or 0) + sum(a*b for a,b in operands))
        actual_word = int(observed,16)
        rows.append(dict(case=name, init="" if init is None else f"{init:08x}",
            products=" ".join(f"{a:08x}*{b:08x}" for a,b in pairs), exact_sum=str(expected),
            expected=f"0x{encode(expected):08X}", actual=f"0x{actual_word:08X}",
            actual_variant_a_value=str(decode(actual_word)), invalid=invalid,
            status="PASS" if actual_word==encode(expected) else "FAIL"))
    assert "DONE" in log and len(rows)==len(cases)
    csv_file(Path(sys.argv[2]),rows)
    print("quire",len(rows),sum(row["status"]=="PASS" for row in rows))
