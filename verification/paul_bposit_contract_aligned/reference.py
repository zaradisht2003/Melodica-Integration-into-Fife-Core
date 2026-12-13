"""Exact rational oracle for canonical terminated-regime posit encodings.

Bounded tests use the standard encoding subset with regime length <= rs,
including its termination bit. Noncanonical overlong bit patterns are rejected;
this is deliberately independent of the RTL's forced final decode selection.
"""
from fractions import Fraction


def power2(exponent):
    return Fraction(2**exponent) if exponent >= 0 else Fraction(1, 2**-exponent)


def decode(word, es=2, n=32, rs=None):
    mask = (1 << n) - 1
    if not 0 <= word <= mask:
        raise ValueError('word outside format')
    if word == 1 << (n-1):
        return None  # NaR
    if word == 0:
        return Fraction(0)
    sign = -1 if word >> (n-1) else 1
    mag = (-word & mask) if sign < 0 else word
    bits = f'{mag:0{n}b}'[1:]
    lead = bits[0]
    run = len(bits) - len(bits.lstrip(lead))
    if rs is not None and (run == len(bits) or run+1 > rs):
        raise ValueError('noncanonical bounded regime')
    k = run-1 if lead == '1' else -run
    rest = bits[run+1:]
    exp = int((rest[:es] + '0'*es)[:es], 2) if es else 0
    frac = rest[es:]
    significand = 1 + Fraction(int(frac, 2), 2**len(frac)) if frac else Fraction(1)
    return sign * significand * power2(k*(1 << es) + exp)


def encode(value, es=2, n=32, rs=None):
    """Nearest exact value, ties to even; clamp nonzero under/overflow."""
    if value is None:
        return 1 << (n-1)
    value = Fraction(value)
    if not value:
        return 0
    sign = -1 if value < 0 else 1
    value = abs(value)
    if rs is None:
        low, high = 1, (1 << (n-1))-1
    else:
        low = 1 << (n-1-rs)
        high = ((1 << (rs-1))-1) << (n-rs)
        high |= (1 << (n-1-rs))-1
    floor = low
    left, right = low, high
    while left <= right:
        middle = (left+right)//2
        if decode(middle, es, n, rs) <= value:
            floor = middle
            left = middle+1
        else:
            right = middle-1
    ceil = min(high, floor+1)
    a, b = abs(value-decode(floor, es, n, rs)), abs(value-decode(ceil, es, n, rs))
    result = floor if a < b or (a == b and floor % 2 == 0) else ceil
    return result if sign > 0 else (-result & ((1 << n)-1))


def required_product_fraction(es, rs, n=32):
    """Exact dyadic lattice of all canonical bounded operands/products.

    Lowest operand scale-minus-fraction occurs at the longest negative regime,
    exponent zero, with its full fraction. Squaring an odd significand attains
    the product lattice bound, so minpos**2 alone is insufficient.
    """
    frac = n-1-rs-es
    return 2*((rs-1)*(1 << es)+frac)
