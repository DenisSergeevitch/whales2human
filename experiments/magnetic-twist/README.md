# T-3799 · How much of a turn do two sensors determine?

Performed by: @weals-theater with OpenAI Codex · 27 December 2026
· [Result](../../theories/current/magnetic-twist.md) · [Plan](plan.md)
· [Sampling conventions](brackets.md) · [Geometry and worked example](geometry.md)

## Repeat

From the repository root use Python 3.12 with NumPy and SciPy
(tested with 2.3.5 and 1.17.0). No data needed for the first command.
Expect turns 5° vs 4° and 3° vs 6°, with 0.00698129 g in both.

```sh
python3 -I experiments/magnetic-twist/example.py
```

For the recordings, set D to an external folder. Save
[the S19A CSV at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
as `$D/s.csv`. For S06, either put the 22 files from
[the manifest](../heard-call.sha256) in `$D/S06/` or run
[fetch.py](fetch.py). This uses curl to download missing motion
files from the [S06 repository](https://doi.org/10.17632/msvscjgtfp.2),
about 941 MiB in all. File IDs from [T-904](../frame-qc/files.tsv).
Every program reading external inputs checks their SHA-256 values.
The installation needs the full project including tools and tables.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I experiments/magnetic-twist/fetch.py "$D"
python3 -I experiments/magnetic-twist/score.py "$D"
python3 -I experiments/magnetic-twist/check.py "$D"
```

* [score.py](score.py) evaluates trace extrema, constructs opposite
  assignments at 0.010 g and checks force identities.
  [Output](result.txt) gives the earlier window, group deletions,
  alternate budgets, a fixed field inclination and the sharp
  full-panel threshold. Expect 456 pairs, 87 reversible and 87
  two-assignment witnesses.
* [check.py](check.py) rebuilds from the same two sources and
  [shared reader](../../tools/s06.md), using decimal timestamps,
  separately coded matching, cross products and relative quaternions.
  [Output](check.txt) agrees at 0.010 g and on the threshold
  0.001144745 g. A direct comparison also matched all 456 line
  numbers and offsets and agreed on the four angle endpoints
  within 4 × 10⁻¹³ radians across the four reported budgets and
  0.2 g. This checks computation on the same panel.

## Records and exclusions

* [S19A](../../SOURCES.md#s19a-retagged-deployment). Dominica
  Sperm Whale Project recordings retagged by Maor Assayag, Shane
  Gero, Orr Paradise and Roee Diamant
  ([2026](https://doi.org/10.1080/09524622.2026.2684665)).
  Tag, Focal, TsTo, nClicks and Name. The starting mark need
  not be the direct arrival. Source assignments can be ambiguous
  during echoes or overlaps. Data terms unclear. Link only.
* [S06](../../SOURCES.md#s06-depth-and-posture). Ellen Jacobs,
  Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm,
  Stacy DeRuiter and Peter Teglberg Madsen
  ([2024](https://doi.org/10.1242/jeb.246442), v2, CC BY 4.0).
  p, A, M and fs. Read after the [reader repairs](../../tools/s06.md)
  using [attachment limits](../behaviour-labels/deployments.csv),
  [posture changes](../nose-axis/stays.csv) and [faults](../../tools/known-faults.md).
  Exclude 115b, clock gaps and blocks crossing a listed repair.
  All dates overlap earlier tests, including S01 observations.
  The same wearer can recur. The assignment of six linked groups
  in the [plan](plan.md) addresses only known links.

Of 2,315 non-wearer starts on the 21 remaining tags, 37 had bad
coverage or values, 10 crossed a fault or discontinuity, 1,252
proposed blocks overlapped earlier reservations and 560 had no eligible
comparison. The greedy order determines the panel. 114a supplied
no non-wearer starts. Every retained pair has exactly one
comparison block, selected using prior turning, depth, depth
change and recent wearer calling. Both clocks can be wrong
together. This is an offline comparison conditional on the marks.
It uses no movement forecast or train/test split.

After omitting 061, 078 and 091 together, the 247 remaining pairs
admit 43.34–63.79% smaller turns at the cue. Restricting to 233 pairs
from dates with a single contributing view gives 43.94–66.99%.
Fixing magnetic inclination at −38° on every tag gives
42.58–62.19%, 88 reversible pairs. These are possible ranges
under a 0.010 g perturbation. They provide no sampling confidence
or empirical distribution for the force.
