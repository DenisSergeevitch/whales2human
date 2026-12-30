#!/bin/sh
# Run from experiments/hearing-the-middle. Keep the output directory private.
set -eu
: "${S01:?provide the S01 CSV}" "${MAY:?provide the May folder}" "${REMOTE:?provide the Remote folder}"
: "${WHAM:?provide the WhAM folder}" "${MAURITIUS:?provide the Mauritius folder}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 MKL_NUM_THREADS=1
py=${PYTHON:-python3}
out=$(mktemp -d)
echo "Local tables and logs in $out"
set -- "$S01" "$MAY" "$REMOTE"

"$py" -IB inventory.py "$REMOTE" "$out/repeats.tsv"
cmp repeats.tsv "$out/repeats.tsv"
for part in forecast audit omit; do
    "$py" -IB "$part.py" "$@" "$out" > "$out/$part.log"
done
"$py" -IB check/check.py "$PWD" "$@" "$out" "$out/independent" --chronological > "$out/check-final.txt"
cmp check/check-final.txt "$out/check-final.txt"
echo "Endpoint replay and independent check passed"

"$py" -IB stream.py "$@" "$WHAM" "$MAURITIUS" "$out" > "$out/online-main.txt"
"$py" -IB report.py "$out" > "$out/report.log"
"$py" -IB check/online.py "$out" "$MAY" "$REMOTE" "$WHAM" "$MAURITIUS" > "$out/online.txt"
for table in results/*.tsv check/online*.txt; do
    cmp "$table" "$out/${table##*/}"
done
echo "Stream replay and acoustic checks passed"

for variant in transfer portable within wave adapt; do
    dest="$out/launch/$variant"
    mkdir -p "$dest"
    "$py" -IB launch/launch.py "$@" "$out" "$dest" "$variant" > "$dest/replay.log"
    echo "Finished $variant"
done
"$py" -IB launch/review.py "$out/launch"
for table in launch/*.tsv launch/*/*.tsv; do
    cmp "$table" "$out/$table"
done
"$py" -IB launch/forward.py fit "$@" "$out/model.json" "$out" > "$out/forward.txt"
"$py" -IB launch/forward.py score "$@" "$out/model.json" >> "$out/forward.txt"
cmp launch/forward.txt "$out/forward.txt"
echo "Trigger comparisons and forward replay passed"
