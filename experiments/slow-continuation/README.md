# T-2105 · Reproduce the short continuation check

[Result](../../theories/current/slow-continuation.md) · [plan](plan.md) ·
[planned checks](checks.md) · [decisions and follow-up](decisions.md) ·
[source credit](../../SOURCES.md#s2105c-aeon-continuation) ·
[PR #2105](https://github.com/DenisSergeevitch/whales2human/pull/2105)

## Table calculation

From the repository root, use a POSIX shell, curl and Python 3.12 (tested
on 3.12.14). The main calculation uses only the standard library. Get 11
small files from [@abarsegov's T-2038](https://github.com/abarsegov/whales2human/tree/c440555ba207f693c512ffba5528ecfb594922f4/experiments/slow-listeners).
Use a new directory outside the checkout. Both programs fail on changed
bytes. No code from the other PR is run.

```sh
E=experiments/slow-continuation
D=$(mktemp -d)
BASE=https://raw.githubusercontent.com/abarsegov/whales2human/c440555ba207f693c512ffba5528ecfb594922f4/experiments/slow-listeners
while read -r digest file ; do
  curl -fsSL --retry 2 "$BASE/$file" -o "$D/$file" || exit 1
done < "$E/inputs.sha256"
python3 -IB "$E/test_synthetic.py"
python3 -IB "$E/score.py" "$D" --dates --rows "$D/cases.csv" > "$D/results.txt"
diff -u "$E/results.txt" "$D/results.txt"
python3 -IB "$E/check.py" "$D" --compare "$D/cases.csv"
python3 -IB "$E/plot.py" > "$D/intervals.svg"
diff -u "$E/intervals.svg" "$D/intervals.svg"
```

Expect seven tests, 196/275 on the original grid, 142/196 versus
136.60063893 expected on the matched grid, and 428 eligible rows
checked, including 146 on AMAR700. See [results by date](results.txt).
The first date block combines AMAR511 and AMAR370. The second is AMAR700.
Intervals and deletion ranges use percentage points. The four history
rows were added after scoring.

[score.py](score.py) searches backwards from each eligible event.
[check.py](check.py) constructs seven-bin words before visiting bouts,
indexes clean comparison windows by their end times and adds exact
fractions. It also enumerates every half-second cell of the old random
clock independently. Both implementations are by the same agent.
The case file gives 1-based source lines including the header, skipped
bin k, earliest-to-latest history, binary continuation and control counts
and indices. Zero matches means abstention. To list the 54 primary misses
and trace any of them to the source tables, use

```sh
awk -F, 'NR==1 || ($1 != 2023 && $7 == 0 && $8 > 0)' "$D/cases.csv"
```

## Acoustic checks

The four planned examples require 266 MB. The first follow-up checks
54 apparent breaks in 50 recordings. The final accounting includes
every earlier comparison that also failed to continue. It needs 118
recordings. The three steps together use **119 distinct files, 9.15 GB**,
from [AEON](https://doi.org/10.25921/3xxc-dy12), University of New
Hampshire and JASCO Applied Sciences. The main score needs no audio.

Keep the same shell and D. Run these blocks in order. The download loop
reuses files already present. The first block runs five tests and the
examples. The next two are post-score checks.

```sh
python3 -m venv "$D/env"
P="$D/env/bin/python"
"$P" -m pip install --only-binary=:all: numpy==1.26.4 scipy==1.15.3 numba==0.61.2 soundfile==0.13.1 llvmlite==0.44.0 cffi==2.1.1 pycparser==3.12
export NUMBA_CACHE_DIR="$D/numba" OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
mkdir -p "$D/audio"
fetch_aeon () {
  while read -r name ; do
    dest="$D/audio/${name##*/}"
    if [ ! -f "$dest" ] ; then
      curl -fsSL --retry 3 "https://storage.googleapis.com/noaa-passive-bioacoustic/$name" -o "$dest.part" || return 1
      mv "$dest.part" "$dest" || return 1
    fi
  done
}
"$P" -IB "$E/test_audio.py"
"$P" -IB "$E/audio.py" "$D" > "$D/four"
fetch_aeon < "$D/four" && "$P" -IB "$E/audio.py" "$D" "$D/audio" > "$D/examples.txt"
```

```sh
"$P" -IB "$E/audio.py" "$D" --misses > "$D/misses"
fetch_aeon < "$D/misses" && "$P" -IB "$E/audio.py" "$D" "$D/audio" --misses --rows "$D/timing.csv" > "$D/audit.txt"
cat "$D/examples.txt" "$D/audit.txt" | diff -u "$E/audio-results.txt" -
```

```sh
"$P" -IB "$E/partition.py" "$D" > "$D/needed"
fetch_aeon < "$D/needed" && "$P" -IB "$E/partition.py" "$D" "$D/audio" --rows "$D/windows.csv" > "$D/partition.txt"
diff -u "$E/partition.txt" "$D/partition.txt"
```

[Audio code](audio.py) checks the size and SHA-256 of each file against
the pinned `sha256.csv`. It uses [the repository detector](../adeon/lander.py)
as at `4ba6d7d26`, with the parent's array calibration. It remeasures
arrivals around **given** directions. It does not rediscover the slow bouts
or prove their sources. The four examples give 24/24 matching activity
bins. The [acoustic summary](audio-results.txt) also lists the follow-up.
The values of `tried` and `controls` are counts of earlier misses before
and after verifying their six activity flags. Expect 39/54 already
overdue, with 28 versus 27.87 among cases with an earlier miss.

[partition.py](partition.py) counts **failures**. It writes 312 local
rows, one per use of a window that missed, including repeats. Join to
the cases by deployment and the two source line numbers. A one in
`actual` means a real onset. Everyone who continued contributes zero
to every failure count, retaining the original denominator of 196.
The [output](partition.txt) gives 39 already overdue versus 45.54
expected, plus 15 other breaks versus 13.86. Before rounding, the sum
of the components recovers the negative of the original difference
(−2.7548 points). Positive values now mean **more breaks**.
The bounds assign unknown timings to the remaining breaks on one side
at a time. The files written by `--rows` are local diagnostics and must
be new paths. No manual edits to labels are needed.

## Cross-check the original 200 draws

I also replayed [the original random clock](https://github.com/abarsegov/whales2human/blob/c440555ba207f693c512ffba5528ecfb594922f4/experiments/slow-listeners/after.py)
after scoring. This optional check needs only NumPy 1.26.4 in the
environment above. It gives mean **0.759668** and central 95% of
the draws **0.716595 to 0.804386**, compared to the integrated
ratio 0.760645. Each start draws one clock for all its directions.

```sh
"$P" -IB - "$D" <<'PY'
import sys
from collections import Counter
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path("experiments/slow-continuation").resolve()))
import score
d = Path(sys.argv[1])
score.verify(d)
starts = [(length, bs) for yr in score.MAIN for _, _, length, bouts, bs in score.read(d, yr)
          for a in score.anchors(bouts, length, Counter())]
rng = np.random.default_rng(2)
means = []
for _ in range(200):
    hits = []
    for length, bs in starts:
        j = round(rng.uniform(60, length-60)/5)
        hits.extend("1" in b.active[j:j+3] for b in bs if b.active[j-3:j].count("1") >= 2)
    means.append(sum(hits)/len(hits))
print(np.mean(means), np.percentile(means, [2.5, 97.5]))
PY
```
