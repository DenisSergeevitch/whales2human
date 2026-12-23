#!/bin/bash
# Full replay of the W01 Watkins evidence gap from the pinned public inputs.
# usage: bash replay.sh D O [--all-headers]
#   D: folder holding the files of inputs.sha256 (fetch.py puts them there); O: new, empty output folder.
#   PY: Python with NumPy, SciPy and soundfile (default python3). Up to 3 processes at a time.
#   Stops if any step fails, including a background job.
set -euo pipefail
S="$(cd "$(dirname "$0")" && pwd)"
D="$1"; O="$2"; ALLH="${3:-}"; PY="${PY:-python3}"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
if [ -e "$O" ] && [ -n "$(ls -A "$O")" ]; then echo "replay.sh: $O is not empty; use a new output folder" >&2; exit 1; fi
mkdir -p "$O/runs" "$O/runs_k12" "$O/inject"
sha() { if command -v sha256sum >/dev/null 2>&1; then sha256sum "$@"; else shasum -a 256 "$@"; fi; }
"$PY" -I "$S/fetch.py" "$S/inputs.sha256" "$D" --check-only
"$PY" -I "$S/check.py" --self-test > "$O/selftest.txt"
"$PY" -I "$S/s01_ratio.py" "$D" > "$O/s01_ratio.txt"

pids=()
slot() { while [ "$(jobs -rp | wc -l)" -ge 3 ]; do sleep 1; done; }
waitall() {   # wait for every background job started since the last call; stop if one failed
  local p fail=0
  for p in "${pids[@]}"; do wait "$p" || fail=1; done
  pids=()
  if [ "$fail" != 0 ]; then echo "replay.sh: a background step failed; see the .log files in $O" >&2; exit 1; fi
}
ng=$(grep -c . "$S/groups.txt"); nk=$(grep -c ' 02-Apr-1990 ' "$S/groups.txt")

# 1. every four-channel group: separator, trains, openings (K = 20), then the K = 12 variant on 2 Apr 1990
while read -r id date tape hum a b c d; do
  slot; "$PY" -I "$S/run_group.py" "$D" "$O/runs/$id" "$date" "$tape" "$hum" "$a" "$b" "$c" "$d" > "$O/runs/$id.log" 2>&1 & pids+=($!)
done < "$S/groups.txt"
waitall
while read -r id date tape hum a b c d; do
  slot; PARAMS=K=12 "$PY" -I "$S/run_group.py" "$D" "$O/runs_k12/$id" "$date" "$tape" "$hum" "$a" "$b" "$c" "$d" > "$O/runs_k12/$id.log" 2>&1 & pids+=($!)
done < <(grep ' 02-Apr-1990 ' "$S/groups.txt")
waitall
"$PY" -I "$S/aggregate.py" "$O/runs" "$O/by_date.csv" "$ng" > "$O/aggregate.txt"
"$PY" -I "$S/aggregate.py" "$O/runs_k12" "$O/by_date_k12.csv" "$nk" > "$O/aggregate_k12.txt"

# 2. recovery control: synthetic trains in five development groups (group, seed)
for gs in 9000800C:1 90009002:1 9000700C:2 90010002:3 90008002:6; do
  g="${gs%%:*}"; seed="${gs##*:}"
  set -- $(grep " $g " "$S/groups.txt")
  slot; "$PY" -I "$S/inject.py" "$O/inject/inj_${1}_$seed.json" "$seed" "$D/$5.flac" "$D/$6.flac" "$D/$7.flac" "$D/$8.flac" > "$O/inject/inj_${1}_$seed.log" 2>&1 & pids+=($!)
done
waitall
"$PY" -I "$S/injsum.py" "$O/inject" 5 > "$O/inject.txt"
"$PY" -I "$S/ceilings.py" "$O" > "$O/ceilings.txt"

# 3. time base (2 processes, plus the network-bound header scan): hum per channel at the 40 kHz
#    channel rate, and the 4/3 check at header rates
files=(); while read -r id date tape hum a b c d; do for f in "$a" "$b" "$c" "$d"; do files+=("$D/$f.flac"); done; done < "$S/groups.txt"
"$PY" -I "$S/hum.py" --rate 40000 --groups "$S/groups.txt" "$O/hum.csv" "${files[@]}" > "$O/hum.log" & pids+=($!)
kay=(); for f in 87011001 87011002 93591002 91003001 91003002 91003003 91003005 84014007 84014008 90007007 90039002 90039003; do kay+=("$D/$f.flac"); done
"$PY" -I "$S/humcheck.py" "${kay[@]}" > "$O/humcheck.txt" & pids+=($!)

# 4. header rates and lengths against the catalogue (network: 1 KB per FLAC)
"$PY" -I "$S/headers.py" "$D" "$O" > "$O/headers.txt" 2> "$O/headers.log" & pids+=($!)
waitall
if [ "$ALLH" = "--all-headers" ]; then "$PY" -I "$S/headers.py" "$D" "$O" --all --threads 12 > "$O/headers_all.txt" 2> "$O/headers_all.log"; fi

# 5. second implementation of the counting stage, and a separate recount of the front end
"$PY" -I "$S/check.py" "$D" "$O" "$S/groups.txt" > "$O/check.txt"
tail -n 12 "$O/check.txt"
"$PY" -I "$S/check_mono.py" "$D" "$S/groups.txt" "$O" > "$O/check_mono.txt"
tail -n 9 "$O/check_mono.txt"
(cd "$O" && find . -type f ! -name '*.log' ! -name SHA256SUMS | LC_ALL=C sort | while read -r f; do sha "$f"; done > SHA256SUMS)
echo "replay done: $O"
