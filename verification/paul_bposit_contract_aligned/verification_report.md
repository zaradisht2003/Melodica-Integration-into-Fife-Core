# Verification of bposit<32,6,2> — Bola Warsy

**Conclusion:** The corrected active Melodica codec and 224-bit, seven-segment quire pass the tested Variant A cases. Full project alignment is not claimed: the specified wider architectural suites were not identified as runnable fixtures, and the other configurations are historical designs, not corrected variants.

**Intent.** Likely decoder implementation oversight; the later canonical encoder clamp, by contrast, was intentional for a narrower domain. See the local historical investigation. The six-bit fields 000000, 000001, 111110, 111111 now give k = −6, −5, 4, 5, respectively; all consume six bits. Bits 24:23 and 22:0 remain the exponent and fraction. The active paths are Melodica/src_bsv/lib/Extracter.bsv and Normalizer.bsv → Normalizer_2stage.bsv. Full-range saturation does not convert nonzero underflow to zero or positive overflow to NaR. Rounding metadata is not used to build the encoded word, but PositCore reads it for exception flags. We did not change or validate those flags.

**Measured results.** See the original matched comparisons and [28 exact values](golden_decode_vectors.csv). The independent exact-rational model compares numerical distances, not widened posit codes. All 301 directed decoder words and both sets of 100,000 random words passed. For seed 54321 both signs of 100,000 sampled adjacent positive pairs passed strict ordering and symmetry. The hardware round trips passed for all 100,301 seed-314159 inputs and all 400,301 adjacent-suite inputs. This is sampled hardware evidence, not exhaustive 32-bit RTL verification. The [contract](numerical_contract.md) proves the format ordering. All eleven fastexp words agreed exactly and were unchanged; exp(x) comparisons are host computations on simulated outputs, not Milk-V measurements. Paul's standalone decoder was unavailable.

**Quire.** All 462 full-suite pre-accumulation products and 256 raw accumulator checks matched exact fixed-point integers at binary point 96. There were 103 observed overlapping additions. All 17 final conversions passed, including cancellation, cap products, midpoint and NaR/reset. These results do not measure maximum dot length.

**Processor.** The ordered processor was rebuilt with the corrected sources. 31/36 archived assertions passed unchanged. Five old expectations failed. Recomputing each exact dot before rounding (not copying observed outputs) explained all five: max_repeat, random_13, random_15, random_18 and tiny_cancellation. All five reruns passed. All 36 cycle counts matched the archived counts. Twelve canonical workload images reached terminal PASS on both processors, including conversion, convolution, matrix, polynomial, IIR and MAC. These termination checks are not substitutes for the eight audited successor workloads. No comprehensive architectural-state trace equivalence claim is made. The separately named 24-assertion, six precise-state, 61 timer-interrupt, reserved-encoding and audited successor suites were not independently identified and run.

**Other configurations.** Five directed words per historical generated decoder were run through Verilator. Both endpoints failed in each of the four configurations. At es/rs 3/6, 4/6, 5/6 and 4/11 the historical width-derived fraction bits are respectively 128,224,416,368 versus full-domain requirements 140,234,424,384. Do not propagate the primary change without addressing those shortfalls. The historical generator still targets a different contract.

**Scope and provenance.** The mapping is a cell-only proxy. The historical provenance review cannot tie the final manuscript to an exact experiment. No historical paper or dataset was revised. The [arXiv b-posit paper](https://arxiv.org/abs/2603.01615) specifies a six-bit cap; its abstract discusses es=5, not this es=2 validation. Neither general posit-standard compliance nor external platform validation is claimed.

A separate protected 224-bit segmented-adder simulation observed modular sum bits but verified signed overflow detection, reserved NaR, sticky status and reset. This was direct boundary injection, not accumulation to capacity. See the release audit for the candidate revisions.

The expanded encoder suite passed **830/830** exact input checks (the original 320 plus 510 signed transition probes).

## Golden decoder words

|Word|Original|Corrected|Variant A|Status|
|---|---:|---:|---:|---|
|0x40000000|1|1|1|PASS|
|0x60000000|16|16|16|PASS|
|0x20000000|1/16|1/16|1/16|PASS|
|0x00000001|8388609/8796093022208|8388609/140737488355328|8388609/140737488355328|PASS|
|0x7FFFFFFF|16777215/16|16777215|16777215|PASS|
|0xC0000000|-1|-1|-1|PASS|
|0x00000000|0|0|0|PASS|
|0x80000000|None|None|None|PASS|
|0x00000002|4194305/4398046511104|4194305/70368744177664|4194305/70368744177664|PASS|
|0x007FFFFF|16777215/8796093022208|16777215/140737488355328|16777215/140737488355328|PASS|
|0x00800000|1/524288|1/8388608|1/8388608|PASS|
|0x01FFFFFF|16777215/1099511627776|16777215/17592186044416|16777215/17592186044416|PASS|
|0x02000000|1/1048576|1/1048576|1/1048576|PASS|
|0x02000001|8388609/8796093022208|8388609/8796093022208|8388609/8796093022208|PASS|
|0x03FFFFFF|16777215/1099511627776|16777215/1099511627776|16777215/1099511627776|PASS|
|0x04000000|1/65536|1/65536|1/65536|PASS|
|0x7BFFFFFF|33554431/512|33554431/512|33554431/512|PASS|
|0x7C000000|65536|65536|65536|PASS|
|0x7DFFFFFF|16777215/16|16777215/16|16777215/16|PASS|
|0x7E000000|65536|1048576|1048576|PASS|
|0x7E000001|8388609/128|8388609/8|8388609/8|PASS|
|0x7FFFFFFE|8388607/8|16777214|16777214|PASS|
|0x80000001|-16777215/16|-16777215|-16777215|PASS|
|0x82000000|-65536|-1048576|-1048576|PASS|
|0x82000001|-16777215/16|-16777215/16|-16777215/16|PASS|
|0x84000000|-65536|-65536|-65536|PASS|
|0xFFFFFFFE|-4194305/4398046511104|-4194305/70368744177664|-4194305/70368744177664|PASS|
|0xFFFFFFFF|-8388609/8796093022208|-8388609/140737488355328|-8388609/140737488355328|PASS|


Bola Warsy. The primary hardware passed the executed Variant A tests. All 28 golden words matched. The decoder eliminates the tested regime-cap alias and the encoder implements the full tested saturation range. All executed full-range quire tests passed. The 36 ordered processor programs passed with appropriate numerical expectations; five expectations were independently recomputed. All 36 measured cycle counts matched the archive. Twelve canonical workload images reached terminal PASS; this does not establish complete numerical correctness.

Not established as executed: the separate 24-arithmetic-assertion suite, six precise-state programs, 61 timer-interrupt programs, reserved funct7/funct3 tests, and eight audited numerical workload successors. Other historical es/rs configurations are not fully aligned and require further quire-precision investigation. Published CoNGA'26 result provenance remains unresolved. This is not full-project verification.

Full CPU mapping: 94,471 to 94,560 cells (+0.09%); synthetic-library proxy delay 707 to 715 ps (+1.13%). Not post-route timing, measured silicon frequency or physical chip area.

