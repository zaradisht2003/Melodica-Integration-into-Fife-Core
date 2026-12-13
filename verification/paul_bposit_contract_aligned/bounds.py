"""Check the Variant A fixed-point lattice and range with exact integers."""
from fractions import Fraction
from reference_model import decode, fields

least_bit_exponents = []
for polarity in (0, 1):
    for run in range(1, 7):
        regime = str(polarity)*run + (str(1-polarity) if run < 6 else "")
        for exponent in range(4):
            word = int(f"{regime}{exponent:02b}".ljust(31, "0"), 2)
            d = fields(word or 1)
            least_bit_exponents.append(d["scale"] - d["fraction_width"])

assert min(least_bit_exponents) == -47
minimum_units = decode(1) * 2**47
assert minimum_units == 2**23+1 and minimum_units.numerator % 2
assert decode(0x7fffffff) == 2**24-1
product_limit = (2**24-1)**2 * 2**94
assert product_limit.bit_length() == 142
assert (decode(1)**2 / Fraction(1,2**94)).denominator == 1
print("minpos:", decode(1), "maxpos:", decode(0x7fffffff))
print("Single product:", product_limit.bit_length(), "magnitude bits;",
      product_limit.bit_length()+1, "signed bits; quantum 2^-94")
print("Maximum integer in units of 2^-94:", product_limit)
