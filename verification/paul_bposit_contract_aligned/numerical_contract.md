Bola Warsy — Variant A, bposit<32,6,2>

Undo two's complement for negative magnitudes. Count at most six identical prefix bits. For m ones use k=m−1; for m zeros use k=−m. Consume a terminator only if m<6. With e from the next two bits and F remaining bits, magnitude=(2^F+f)·2^(4k+e−F). Zero and NaR are reserved.

Within each (k,e) block adjacent fractions strictly increase. The block ends one outgoing ULP below the next power of two; the next block starts at that power, including both cap transitions. Prefix order enumerates k=−6 through 5 and e=0 through 3. Negative encoding reverses magnitude order. This proves uniqueness and monotonicity of the format, not formal equivalence of RTL. The gap across each boundary equals the outgoing spacing, so binary guard/sticky before increment implements numerical nearest-even there too. Clamp nonzero underflow to minpos, not zero. No widened-encoding standard compliance is asserted.

Scale spans −24 through 23. The smallest quantum is 2^-47 (F=23); minpos has odd numerator 8388609. Its square attains denominator 2^94. Maxpos=2^24−1; ((2^24−1)^2 << 94) has bit length 142, requiring 143 signed bits. Tight signed width for N is 1+(N*((2**24-1)**2 << 94)).bit_length(). Q224.96 devotes two more bits to fractions; same-sign capacity is ((1<<223)-1)//(((1<<24)-1)**2 << 96). This is a bound, not a simulated accumulation count.
