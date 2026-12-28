# Reproduce T-3466

[Question and result](../../theories/current/end-capacity.md) ·
[Original plan](https://github.com/weals-theater/whales2human/blob/da7b932de5ebf55a4fa68259836a6c69208957bd/experiments/end-capacity/plan.md)
· [Later deletion test](https://github.com/weals-theater/whales2human/blob/627d9dfa9bf093265007b14c28e5db7b81cd7b8b/experiments/end-capacity/deletions.md) · [Proof](proof.md) · [Output](results.txt)

The verification uses the original readers for selection. It
reconstructs all profiles and checks the supplied proofs with
integer arithmetic. No numerical optimizer is needed for replay.
The last digits of a printed gain are rounded for display only.

## Original records and code

Set `D` to a directory **outside the repository** containing the 23
files in the [T-429 manifest](../heard-call.sha256). Keep them there.

* `S19A/retag.csv` from [S19A](../../SOURCES.md#s19a-retagged-deployment).
  Dominica Sperm Whale Project recordings. Maor Assayag, Shane Gero,
  Orr Paradise and Roee Diamant (2026), [Exploring statistical relations
  between coda sequences of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665).
  [Retagged table at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  Separate data terms unclear. Link only.
* `S06/*.mat` from [S06](../../SOURCES.md#s06-depth-and-posture).
  Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian
  Beedholm, Stacy DeRuiter and Peter Teglberg Madsen (2024), [The
  active space of sperm whale codas](https://doi.org/10.1242/jeb.246442).
  [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Use the 22 original sensor files for selection only.

Use separate checkouts if needed. Point `P` to [experiments/width-guard
at 3cb6ca13](https://github.com/weals-theater/whales2human/tree/3cb6ca137854eaa44dd294e0bfc4db685280eea9/experiments/width-guard)
from #3381. Point `T` to the experiments directory in [b3bc4525](https://github.com/DenisSergeevitch/whales2human/tree/b3bc4525b80f8edf86041a67d0f390ee607d981e).
Keep its sibling tools directory. The replay checks code and data
hashes. The [pair reader](https://github.com/weals-theater/whales2human/blob/3cb6ca137854eaa44dd294e0bfc4db685280eea9/experiments/width-guard/cohort.py)
requires agreement of both T-429 selections and all comparison times.
This includes the original orientations, with [known selection
limitations](../../discoveries/compass-repair.md). The 14 date codes
in the output are year and day of year. All are reused, including
same-date S01 annotations. No held-out events.

## Run

Use Linux x86-64 with CPython 3.12, NumPy 2.3.5, SciPy 1.17.0 and
assertions on. Review code before running. Use Bash in the root.
No movement contrast is computed here.

```bash
set -eo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
N=experiments/end-capacity
python3 -IB "$N/replay.py" "$D" "$P" --ref "$T" | diff -u "$N/results.txt" -
```

## How to inspect one certificate

[full.json](full.json) and [half.json](half.json) contain a
`packing` and the calls in `delete` that meet every valid comparison.
A `bounds` entry gives the proof for a class left after deletion
where the short identities do not suffice. [controls.json](controls.json)
checks the positive triple at half retention and the minimum size on
sw078a. Only fitted coefficients and S19A line references are needed.
The input header counts as line one.

* In [verify.py](verify.py), `decode` reads sparse integer vectors
  as pairs of zero-based index and value, with no duplicates.
  Times start at 1.5 s and advance by .1 through 7.5 s.
  Each `w` row divided by `den` belongs to the corresponding entry
  of `lines`. Verify each comparison separately, then check the
  start distances between every pair of same-tag calls used.
* For exclusions, `b` is the common profile. The entry at
  `r[line]` gives the nuisance coefficients and the nonnegative
  vertex multipliers. Control order is constant, time, eleven
  onset pulses in increasing width, then pace. Vertex order is
  lexicographic by left and right endpoints in units of 10⁻¹⁶ s.
  Multiplying every coefficient of a class by the same positive
  number has no effect. Check both inequalities in [proof.md](proof.md)
  at all 61 times for every call.
* [tiny.py](tiny.py) also runs alone with Python. For 100 small
  exact examples, each call has a nonempty set of coordinate
  templates. A shared coordinate blocks a subset. Otherwise give
  each required coordinate weight one and offset its sum on any
  row where it is absent. After rescaling, these weights pass even
  with half retention. Enumerate all 8,308 nonempty subsets and
  compare two packing algorithms and two cover computations. The
  synthetic examples test the counting logic. They have no timing
  or animal interpretation.

## How the certificates were found

For a fixed positive candidate we maximized the least gain across all
members in SciPy HiGHS with separate nonnegative parts of the weights.
We solved the equality system again over rationals, rounded free
coefficients, recovered pivots and scaled all rows together. Search
started from earlier pairs and triples. On sw078a a relaxation pointed
to high and low durations. We tested combinations around those calls.
Some promising examples failed the fixed gain or spacing test. For
instance, 1304/1334/1434/1438 fails spacing and contributes nothing.

For exclusions we used linear programs seeking the two inequalities
directly or extracting their multipliers from a relaxation. With split
weights of total mass at most one across the class, maximize that
mass under a gain threshold proportional to each row's own mass.
We used .000099 and also .00009 for search to leave room for rounding.
The exact check always uses .0001. On sw061b we accelerated the
search by grouping neighboring durations, requiring common dip
mixtures over the intersection of allowed regions and dropping pace
from multi-call groups. We split groups involved in a positive
relaxation until a common-profile certificate was found. Each point
in a group mixture was then expressed as a convex combination of
individual cell vertices and coefficients rounded to integers.
The public checks use each call's own duration, pace and vertex list.

The full check also passed a separate audit. We re-read the printed
gaps as rational numbers, checked the 551 durations and pace
predictions, rebuilt the vertices with the pinned #3381 endpoint
enumeration and computed overlap by center distance. This reproduced
the positive checks and all 373 exclusion rows across the main and
supplemental certificates, counting repeated checks separately.

Failed or interrupted searches, including whole-class timeouts,
supply no bound. The files above allow independent verification
of both endpoints without reproducing numerical search paths.

## Individual deletions

The [supplement](deletions.md) used the original bounds, two
additional packings and one conditional exclusion. In the search
for that exclusion we made 1334, 1430 and 1434 compulsory. For
those calls maximize a common minimum gain. On other calls demand
at least .000099 times each row's own mass. We converted the dual
multipliers to integers and checked the exact conditional bound
at .00010001 in [deletions.py](deletions.py). The verification
does not assume any optional member will be selected.

A search for a cover replacing 817 by 1059 was inconclusive.
Solving smaller problems with some members compulsory suggested
a six-call alternative avoiding 1059. The verifier tests all six
together with the other three comparisons. No claim that six
is the minimum size for that replacement.
