# T-3377 · Replaying the fade warning

[First plan](plan.md) · [Larger independent repeat](extension.md) ·
[Data credits](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada)

## From the published counts

From the repository root, use Python 3.11+ with NumPy alone.
These commands need no recordings or network.

```sh
python3 -I experiments/fade-warning/score.py
python3 -I experiments/fade-warning/score.py --extra
```

[First two deployments](dates.csv) and [both winters](winter.csv)
include dates without matches. Each line gives the UTC date, ISO week,
file count, detected peaks, candidate groups of four, three sequential
exclusions, and eligible histories in each class. For each comparison
the first column counts pairs. Suffixes `_a` and `_b` count empty
windows after fades and controls. Subtract the two counts and divide
by the number of pairs within the week before averaging across weeks
with matches. Windows on the same train can share peaks.

- `main` uses a 9 dB detection threshold for both history and outcome.
- `weak` lowers only the outcome threshold to 6 dB.
- `tight` keeps only pairs within 0.5 dB in final relative level.

## From the original sound

Allow about 6 GiB for partial FLAC files in temporary storage. Tested
with Python 3.12.13, NumPy 2.5.5, SciPy 1.18.1 and SoundFile 0.14.0
(libsndfile 1.2.2). Use the file lists directly. No manual labeling.

```sh
set -e
P=experiments/fade-warning
D="$(mktemp -d)"
python3 -I "$P/fetch.py" "$D/first" > "$D/audio.sha256"
diff "$P/audio.sha256" "$D/audio.sha256"
python3 -I "$P/fetch.py" "$D/winter" --extra > "$D/extra.sha256"
diff "$P/extra.sha256" "$D/extra.sha256"
python3 -I "$P/score.py" "$D" --both
diff "$P/dates.csv" "$D/first/dates.csv"
diff "$P/winter.csv" "$D/winter/dates.csv"
python3 -I "$P/check.py" "$D/first"
python3 -I "$P/check.py" "$D/winter" --extra
```

The combined run checks SHA-256 of the decoded 120 s sample arrays
across both manifests. It stops on a duplicate and otherwise prints
`2688 distinct decoded excerpts`. Each test retains its own matched
pairs, weekly summaries and verdict. Running the two folders separately
checks duplicates only within each folder.

Each scratch folder gets a `pairs.csv` file with the matched decisions.
`a_d` and `b_d` are the zero-based fourth peak frames, in units of
2 ms from the file start. Add 51 frames to locate the end of the
decision window. A 1 in `a9` or `b9` means the detector missed the
expected beat. `a6` and `b6` show the same test with the lower threshold.
A fade with `a9=0` is a false alarm. A control with `b9=1` is a miss.

The check reads integer samples, projects onto sines and cosines,
uses a second-largest filter, reconstructs matches independently,
and checks every outcome and date count. It also cuts the audio
at the first eligible decision per file and compares all earlier
mark times and the four peak levels. A second implementation by
the same analyst checks calculation only.

## Expected results

- First test, 53 matches. Differences of −15.27778 and +4.46429
  percentage points. The cutoff check covers 132 recordings.
- Winter repeat, 331 matches. Differences of +5.87595 and −2.25890
  points. The cutoff check covers 657 recordings.
- Both verdicts are inconclusive. See the [report](../../theories/current/fade-warning.md).

For the post hoc level check below, use the winter scratch folder
created above. Split by instrument and by the planned 0.5 dB limit.

```sh
python3 -I - "$D/winter/pairs.csv" <<'PY'
import csv, statistics, sys
from collections import defaultdict
groups = defaultdict(list)
with open(sys.argv[1]) as f:
    for r in csv.DictReader(f):
        delta = float(r['a_level']) - float(r['b_level'])
        groups[r['file'][:7], abs(delta) <= .5].append((delta, int(r['a9']), int(r['b9'])))
for group, rows in sorted(groups.items()):
    delta, fades, controls = zip(*rows)
    print(group, len(rows), sum(fades), sum(controls), round(statistics.mean(delta), 3))
PY
```
