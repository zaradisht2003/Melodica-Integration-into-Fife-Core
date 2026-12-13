#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=${ORIGINAL_ROOT:-$(cd "$here/../.." && pwd)}
export PATH="$(dirname "${BSC:-$repo/bsc/bin/bsc}"):$PATH"
bsc=${BSC:-$repo/bsc/bin/bsc}
work=$(mktemp -d "${TMPDIR:-/tmp}/bposit-verification.XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
out=${OUTPUT_DIR:-$PWD/verification-output}
mkdir -p "$out/logs"
out=$(cd "$out" && pwd)
export PYTHONDONTWRITEBYTECODE=1
"$bsc" -v > "$out/logs/compiler_version.log"
cd "$work"
read -r decode_count encode_count < <(python3 "$here/cases.py")
revisions=("$@")
if (( ${#revisions[@]} == 0 )); then revisions=(ordered); fi
for commit in "${revisions[@]}"; do
    mkdir -p "$commit/build" "$out/$commit"
    src="$work/$commit/src_bsv"
    build="$work/$commit/build"
    if [[ "$commit" == ordered ]]; then
      snapshot=${SNAPSHOT:-$repo}
      test -d "$snapshot/Melodica/src_bsv"
      cp -a "$snapshot/Melodica/src_bsv" "$src"
    else
      git -C "$repo/Melodica" archive "$commit" src_bsv | tar -xf - -C "$commit"
      ln -s Posit_Numeric_Types.32.2.bsv "$src/lib/Posit_Numeric_Types.bsv"
    fi
    vendor="$repo/Learn_Bluespec_and_RISCV_Design/Code/vendor/bsc-contrib_Misc"
    (
      set -x
      "$bsc" -u -sim -g mkCodecTB -bdir "$build" -simdir "$build" -info-dir "$build" \
        -p "+:$src/lib:$src/common:$vendor" -D "DECODE_COUNT=$decode_count" \
        -D "ENCODE_COUNT=$encode_count" "$here/testbenches/CodecTB.bsv"
      "$bsc" -sim -e mkCodecTB -bdir "$build" -simdir "$build" -o "$build/codec"
    ) > "$out/logs/$commit-compile.log" 2>&1
    "$build/codec" | gzip -n > "$out/logs/$commit-codec.log.gz"
    gzip -dc "$out/logs/$commit-codec.log.gz" > codec.log
    python3 "$here/cases.py" "$commit" codec.log "$out/$commit"
    gzip -n -f "$out/$commit/decode_comparison.csv"
    if [[ "$commit" != eb53c9d ]]; then
      if [[ "$commit" == ordered ]]; then
        vendor="$repo/Learn_Bluespec_and_RISCV_Design/Code/vendor/bsc-contrib_Misc"
      fi
      op_count=$(python3 "$here/quire_cases.py")
      mkdir -p "$build/quire"
      qbuild="$build/quire"
      (
        set -x
        "$bsc" -u -sim -g mkQuireTB -bdir "$qbuild" -simdir "$qbuild" -info-dir "$qbuild" \
          -D STANDALONE -D ONLY_POSITS -D "OP_COUNT=$op_count" \
          -p "+:$src:$src/lib:$src/common:$src/Fused_Op:$vendor" "$here/testbenches/QuireTB.bsv"
        "$bsc" -sim -e mkQuireTB -bdir "$qbuild" -simdir "$qbuild" -o "$qbuild/simulator"
      ) > "$out/logs/$commit-quire-compile.log" 2>&1
      "$qbuild/simulator" > "$out/logs/$commit-quire.log"
      python3 "$here/quire_cases.py" "$out/logs/$commit-quire.log" "$out/$commit/quire_results.csv"
    fi
done

# The inherited collector tabulates discrepancies. Make them fail the replay.
python3 - "$out" <<'CHECK'
import csv,gzip,sys
from pathlib import Path
p=Path(sys.argv[1])/"ordered"
for name in ("decode_comparison.csv.gz","rounding_results.csv","saturation_results.csv","quire_results.csv"):
    with (gzip.open(p/name,"rt") if name.endswith(".gz") else (p/name).open()) as f:
        if any(r["status"]!="PASS" for r in csv.DictReader(f)):
            raise SystemExit(f"Hardware mismatch in {name}")
CHECK
