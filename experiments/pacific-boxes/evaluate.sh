#!/bin/bash
# The one evaluation of the test year, in the order of plan.md. Written before any drift of 2024 was looked at. Stops if it was run before.
#
#     ONC_TOKEN=... bash evaluate.sh ROOT OUT CURRENT PLACE...      ROOT/PLACE of weeks.py, OUT a new folder for tables and output, CURRENT the files of water.py get
set -euo pipefail
cd "$(dirname "$0")"
root=$1 out=$2 current=$3; shift 3
mkdir "$out"
{
echo "# Does the array fit? A place counts with 95% of its loud clicks or more"
good=()
for p in "$@"; do
  python3 - "$root/$p" <<'P' && good+=("$p") || true
import pickle, sys
r = pickle.load(open(sys.argv[1] + "/together.pkl", "rb"))
c = r["cal"]
print(f"{r['place']}: {c['on_ellipsoid']:.1%} of {c['clicks']} loud clicks fit, {len(r['files'])} stretches with a whale")
sys.exit(c["on_ellipsoid"] < .95)
P
done
echo "counted: ${good[*]}"
python3 together.py count "${good[@]/#/$root/}"
python3 together.py write "$out/all.csv.gz" "${good[@]/#/$root/}"
for p in "${good[@]}"; do python3 together.py write "$out/$p.csv.gz" "$root/$p"; done
echo; echo "# THE SCORE, all places together"
python3 together.py score "$out/all.csv.gz"
echo; echo "# The same by a second program"
python3 recount.py "$out/all.csv.gz"
echo; echo "# Without a vote from here on. Each place alone"
for p in "${good[@]}"; do echo "$p"; python3 together.py score "$out/$p.csv.gz" || echo "  too little for a score"; done
echo; echo "# Do two whales tremble together?"
for p in "${good[@]}"; do echo "$p"; python3 jitter.py "$out/$p.csv.gz" || echo "  too little"; done
echo; echo "# Do bearings jump between files?"
python3 seams.py "${good[@]/#/$root/}"
} > "$out/evaluation.txt" 2> "$out/errors.txt"
for p in "$@"; do                                    # the two rivals that need the archive or the current
  case $p in
    BACNH) [ -f "$out/BACNH.csv.gz" ] && { echo; echo "# Barkley: does the frame turn with the whales?"; python3 compass.py "$out/BACNH.csv.gz" "$out/headings.npz"; } ;;
    CQSH) [ -f "$out/CQSH.csv.gz" ] && { echo; echo "# Clayoquot Slope: does the current carry them?"; python3 water.py ask "$out/CQSH.csv.gz" "$current" 93; } ;;
  esac
done >> "$out/evaluation.txt" 2>> "$out/errors.txt" || echo "one of the last checks failed, see errors.txt"
echo "done, see $out/evaluation.txt"
