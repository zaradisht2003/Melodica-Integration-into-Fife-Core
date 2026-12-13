import os
from decimal import Decimal, localcontext
from pathlib import Path
import csv
import json
import random
import sys

from reference_model import Fraction, MASK, MAX, decode, encode, fields

P = Fraction(2)
gold = [0x40000000, 0x60000000, 0x20000000, 1, MAX, 0xc0000000]
extra = [0, 0x80000000, 2, 0x007fffff, 0x00800000, 0x01ffffff,
         0x02000000, 0x02000001, 0x03ffffff, 0x04000000, 0x7bffffff,
         0x7c000000, 0x7dffffff, 0x7e000000, 0x7e000001, 0x7ffffffe,
         0x80000001, 0x82000000, 0x82000001, 0x84000000, 0xfffffffe, MASK]
fast = [int(x,16) for x in """232566C3 28EAB89C 2EB00A75 34755C4E 3A3AAE27
40000000 45C551D9 4B8AA3B2 514FF58B 57154764 5CDA993D""".split()]

boundaries = []
for bit in ("0", "1"):
    for run in range(1, 7):
        regime = bit * run + (str(1-int(bit)) if run < 6 else "")
        for exponent in range(4):
            boundaries.append(int(f"{regime}{exponent:02b}".ljust(31, "0"), 2))
edges = [x+i for x in boundaries for i in (-1,0,1) if 0 < x+i <= MAX]
directed = list(dict.fromkeys(gold + extra + fast + edges + [-x & MASK for x in edges]))
rng = random.Random(int(os.getenv("SEED", "20261211")))
words = directed + [rng.getrandbits(32) for _ in range(100000)]

if os.getenv("ADJACENT"):
    pairs = [rng.randint(1, MAX-1) for _ in range(100000)]
    words = directed + [word for a in pairs for word in (a,a+1,(-a) & MASK,(-a-1) & MASK)]
rounding = [("around_one", 1 + i*P**-29) for i in (0,1,2,3,4,6,8)]
for high in boundaries + [0x40000001, 0x40000002, 2, MAX]:
    if high < 2:
        continue
    a, b = decode(high-1), decode(high)
    midpoint = (a+b)/2
    for offset in (-1,0,1):
        rounding.append((f"adjacent_{high-1:08x}_{high:08x}_{offset}",
                         midpoint + offset*(b-a)/4))

if os.getenv("EXTRA_ROUNDING"):
    for high in sorted(set(boundaries + [2, 3, MAX-1, MAX])):
        if high < 2:
            continue
        a, b = decode(high-1), decode(high)
        # Two exact endpoints and three interior probes, before posit rounding.
        for numerator in range(5):
            x = a + (b-a)*numerator/4
            rounding.append((f"transition_{high:08x}_quarter_{numerator}", x))

minimum, maximum = decode(1), decode(MAX)
saturation = [("max_exact", maximum), ("max_below", maximum-P**-2),
              ("max_above", maximum+P**-2), ("far_over", P**80),
              ("min_exact", minimum), ("min_below", minimum-P**-49),
              ("min_half", minimum/2), ("tiny", P**-100)]
enc_cases = [(group, name, value*s) for group, cases in
             (("rounding", rounding), ("saturation", saturation))
             for name, value in cases for s in (1,-1)]
enc_cases += [("saturation", "zero", Fraction(0)), ("saturation", "NaR", None)]

def prenorm(x):
    if x is None or not x:
        return (1 if x is None else 2) << 39
    a = abs(x)
    scale = a.numerator.bit_length() - a.denominator.bit_length()
    if a < P**scale:
        scale -= 1
    normalized_fraction = (a/P**scale-1)*2**28
    # All directed values fit the retained bits + guard + one sticky bit.
    assert (normalized_fraction * 2).denominator == 1
    truncated = int(normalized_fraction)
    return ((x<0)<<41) | ((scale & 1023)<<29) | (truncated<<1) | (normalized_fraction==truncated)

def csv_file(path, rows):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def prepare():
    Path("decode.hex").write_text("".join(f"{word:08x}\n" for word in words))
    Path("encode.hex").write_text("".join(f"{prenorm(x):011x}\n" for _,_,x in enc_cases))
    print(len(words), len(enc_cases))

def collect(revision, log, output):
    decoded, encoded = [], []
    for line in log.read_text().splitlines():
        if line.startswith("D "):
            _, i, w, sign, scale, frac, flag = line.split()
            word = int(w,16)
            assert int(i) == len(decoded) and words[int(i)] == word
            sign, scale, frac, flag = map(int,(sign,scale,frac,flag))
            actual = (None if flag == 1 else Fraction(0) if flag == 2 else
                      (-1)**sign * P**scale * (1+Fraction(frac,2**27)))
            expected = decode(word)
            decoded.append(dict(word=f"0x{word:08X}", sign=sign, hw_scale=scale,
                hw_fraction_q27=frac,
                hw_k_from_scale=scale//4 if revision != "1377ed8" and flag==0 else "",
                hw_exponent_from_scale=scale%4 if revision != "1377ed8" and flag==0 else "",
                zero=flag==2, nar=flag==1,
                actual=str(actual), expected=str(expected),
                reference_fields=json.dumps(fields(word)), paul_reference="NOT RUN",
                difference=str(actual-expected) if None not in (actual,expected) else "",
                status="PASS" if actual==expected and sign==word>>31 else "FAIL"))
        elif line.startswith("E "):
            _, i, word, flag, nan, rounding_flag = line.split()
            assert int(i) == len(encoded)
            group,name,x = enc_cases[int(i)]
            expected = encode(x)
            encoded.append(dict(group=group, name=name, exact_input=str(x),
                actual=f"0x{int(word,16):08X}", expected=f"0x{expected:08X}",
                zi=flag, nan=nan, rounding_flag=rounding_flag,
                actual_variant_a_value=str(decode(int(word,16))),
                difference=str(decode(int(word,16))-decode(expected))
                if None not in (decode(int(word,16)),decode(expected)) else "",
                status="PASS" if int(word,16)==expected else "FAIL"))
    assert len(decoded)==len(words) and len(encoded)==len(enc_cases)
    assert "DONE" in log.read_text().splitlines()
    by_word = dict(zip(words[:len(directed)], decoded))
    golden = [by_word[w] for w in gold+extra]
    csv_file(output/"golden_decode_vectors.csv", golden)
    (output/"golden_decode_vectors.json").write_text(json.dumps(golden,indent=2)+"\n")
    csv_file(output/"decode_comparison.csv", decoded)
    for group in ("rounding","saturation"):
        csv_file(output/f"{group}_results.csv",[row for row in encoded if row["group"]==group])
    with localcontext() as ctx:
        ctx.prec = 70
        rows = []
        for i,word in enumerate(fast):
            x = Decimal(i-5)/2
            row = by_word[word]
            actual = Fraction(row["actual"])
            exact_exp = x.exp()
            relative = (Decimal(actual.numerator)/actual.denominator-exact_exp)/exact_exp
            rows.append(dict(x=str(x), **row, exp_x=str(exact_exp), relative_error=str(relative)))
        csv_file(output/"fastexp_crosscheck.csv", rows)
    for label, rows in [("decode", decoded), ("directed", decoded[:len(directed)]),
                        *[(g,[row for row in encoded if row["group"]==g])
                          for g in ("rounding","saturation")]]:
        print(revision, label, len(rows), sum(r["status"]=="PASS" for r in rows))

if __name__ == "__main__":
    if len(sys.argv)==1:
        prepare()
    else:
        collect(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
