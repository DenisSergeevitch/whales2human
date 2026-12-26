#!/usr/bin/env bash
# Runs every script of this folder and prints its output under its command line, trailing spaces removed.
# Usage: bash replay.sh <S62R folder> | cmp - score.txt        (PYTHON picks the interpreter, default python3)
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
run() {
  local script=$1; shift
  printf '\n$ python3 -I experiments/hear-overlap-split/%s <S62R folder>%s\n' "$script" "${*:+ $*}"
  "${PYTHON:-python3}" -I -B "$here/$script" "$data" "$@" | sed 's/[[:space:]]*$//'
}
data=$1
echo 'Printed by replay.sh. The first three runs are the plan and its recount; the rest are post hoc.'
run split.py
run split.py --wide
run recount.py
run posthoc.py
run stereo027.py
run posthoc_review.py
run posthoc_controls.py
