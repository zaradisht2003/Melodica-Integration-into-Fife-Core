"""Exact Variant A model, independent of the BSV field extraction."""
from fractions import Fraction

MASK = 0xffffffff
MAX = 0x7fffffff

def fields(word):
    if word in (0, 0x80000000):
        return {}
    sign = word >> 31
    magnitude = (-word & MASK) if sign else word
    bits = f"{magnitude:032b}"[1:]
    polarity = bits[0]
    run = len(bits[:6]) - len(bits[:6].lstrip(polarity))
    consumed = min(6, run + 1)
    k = run - 1 if polarity == "1" else -run
    exp = int(bits[consumed:consumed+2], 2)
    fraction = bits[consumed+2:]
    return dict(run=run, consumed=consumed, k=k, exponent=exp,
                fraction_width=len(fraction), fraction=int(fraction, 2),
                scale=4*k+exp)

def decode(word):
    if word == 0x80000000:
        return None
    if word == 0:
        return Fraction(0)
    d = fields(word)
    return (-1 if word >> 31 else 1) * Fraction(2)**d["scale"] * (
        1 + Fraction(d["fraction"], 2**d["fraction_width"]))

def encode(value):
    if value is None:
        return 0x80000000
    if not value:
        return 0
    magnitude = abs(value)
    low, high = 1, MAX
    while low < high:
        mid = (low + high) // 2
        if decode(mid) < magnitude:
            low = mid + 1
        else:
            high = mid
    if low > 1:
        low = min((low-1, low), key=lambda word: (abs(decode(word)-magnitude), word & 1))
    return (-low & MASK) if value < 0 else low
