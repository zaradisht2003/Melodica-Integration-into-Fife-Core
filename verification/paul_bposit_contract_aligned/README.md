# B-posit 32/6/2 — numerical verification

Bola Warsy. The primary hardware passed the executed Variant A tests. All 28 golden words matched. The decoder eliminates the tested regime-cap alias and the encoder implements the full tested saturation range. All executed full-range quire tests passed. The 36 ordered processor programs passed with appropriate numerical expectations; five expectations were independently recomputed. All 36 measured cycle counts matched the archive. Twelve canonical workload images reached terminal PASS; this does not establish complete numerical correctness.

Not established as executed: the separate 24-arithmetic-assertion suite, six precise-state programs, 61 timer-interrupt programs, reserved funct7/funct3 tests, and eight audited numerical workload successors. Other historical es/rs configurations are not fully aligned and require further quire-precision investigation. Published CoNGA'26 result provenance remains unresolved. This is not full-project verification.

Full CPU mapping: 94,471 to 94,560 cells (+0.09%); synthetic-library proxy delay 707 to 715 ps (+1.13%). Not post-route timing, measured silicon frequency or physical chip area.

## Replay from a recursive checkout

From the integration root, with Python 3 and a Linux C++ toolchain:

    tar xf bsc-2024.01-ubuntu-22.04.tar.gz
    export BSC="$PWD/bsc-2024.01-ubuntu-22.04/bin/bsc" GHCRTS=-K256M
    P=verification/paul_bposit_contract_aligned
    OUTPUT_DIR="$PWD/results-primary" EXTRA_ROUNDING=1 bash "$P/run_verification.sh"
    OUTPUT_DIR="$PWD/results-independent" SEED=314159 bash "$P/run_verification.sh"
    OUTPUT_DIR="$PWD/results-adjacent" SEED=54321 ADJACENT=1 bash "$P/run_verification.sh"

The release uses the pinned Fife checkout for vendor dependencies. No extraction of the historical baseline archive is required.
