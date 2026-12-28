# What does the separate interval annotation cover?

T-4100 · Performed by: @weals-theater with OpenAI Codex

We recovered the complete file after the first report. The SHA-256
and byte count matched before analysis. These measurements use the
same encounter that contributed 47 of 55 paired gaps. The original
[forecast](README.md) and its support failure are unchanged.

## What was marked?

BUZZ intervals overlapped 47/48 windows with a rapid triple and 3/46 without one.
They touched at least one of the two tag windows in 39 of 47 pairs.
The overlap fraction with a rapid triple was higher. This agrees with
the [directional expectation](rapid-plan.md). The two windows in one
pair, windows on the same tag and labels on the same sound are linked.
These fractions describe agreement between annotations. They do not
estimate detection accuracy or establish feeding.

At both 0.25 s shifts the count among windows with a triple stays at
47 of 48. Among other windows it changes by at most one. Thirty-nine pairs
have a BUZZ overlap at each setting. These are counts at three clock
settings on the same pair of recordings.

| Shift in seconds | No triple, no BUZZ | No triple, BUZZ | Triple, no BUZZ | Triple, BUZZ | Pairs with BUZZ |
|---:|---:|---:|---:|---:|---:|
| 0 | 43 | 3 | 1 | 47 | 39 |
| -0.25 | 42 | 4 | 1 | 47 | 39 |
| 0.25 | 43 | 3 | 1 | 47 | 39 |

Each row covers 94 tag windows. A fast triple needs at least three
consecutive raw marks from S429C inside the window with both gaps at
most 0.25 seconds. Each BUZZ overlap must exceed one microsecond.
We keep every positive finite interval with a finite start and that
exact label. Consecutive buzzes count for coverage.

## The two tags separately

Following the [review](https://github.com/DenisSergeevitch/whales2human/pull/4100#pullrequestreview-6529778422)
we counted each tag separately in clock-table order. At zero shift
the first tag has BUZZ overlap on 28 of 29 windows with a rapid triple
and 0 of 18 without. The second has 19 of 19 and 3 of 28. At −0.25 s
the first 0 of 18 becomes 1 of 18. No other cell changes at either
shift. These are two views of the same encounter. To reproduce with
the inputs below, run `python3 -IB experiments/joint-pause/per_tag.py "$OSF" "$CLALL"`.
The output order is tag, triple absent/present, BUZZ absent/present.

## Could pooling the two tags explain the difference?

**No. The difference must hold within each tag.** This is a deduction
after seeing the counts. Each pair has one window per tag. The
[raw recount](annotation.txt) found at least one triple in 39 of
47 pairs. The 48 positive windows thus imply nine pairs positive on
both tags and eight on neither. Each tag has at least nine positives
and eight negatives. At each shift only one window with a triple
lacks a BUZZ overlap, and at most four windows without a triple have
one. Thus on each tag the overlap fractions must be at least 8/9
with a triple and at most 4/8 without.

The same recount gives a stronger bound. The tags exchange roles
when the forecast direction reverses. Add its counts of positive windows
as A and as B across directions. They are 28 + 1 and 7 + 12, leaving
18 and 28 windows without a triple. On each tag the overlap fraction
is therefore **at least 18/19 with a triple and at most 4/18 without**
at every tested shift. At the nominal clock the second bound is 3/18.
These are deterministic limits for the observed windows. Common
activity, changing coverage within a tag and errors shared by both
annotations remain possible.

## Can an ordinary-click gap overlap a regular-click interval?

At nominal timing the interval label RC covered some part of either
tag window in 41 of 47 pairs. In the exact common 2.3 seconds
it overlapped at least one list in 41 pairs. RC labels can span
gaps between marks. Different definitions, timing and coverage can
produce disagreement even with the same underlying sound.

On B the 39 overlaps sum to only 4.926 seconds in 141 seconds of
windows. No three-second window on either side was fully covered.
Moving the intervals 0.25 seconds earlier brings the B overlap count
down to 11. Both gaps then lack RC in 22 pairs, including five quick
returns, compared with six pairs and zero returns at nominal timing.
A short tail of a preceding annotation can cross the boundary.
These counts do not establish an unmarked click in the gap.

Each A, B and outcome cell gives the number with overlap, the number
fully covered and the total duration in seconds over 47 windows. Empty
and full pairs refer to both three-second gaps. Y counts quick returns
on B among pairs with both gaps uncovered.

| Shift in seconds | A gap | B gap | B outcome | Empty pairs | Y | Full pairs |
|---:|---|---|---|---:|---:|---:|
| 0 | 13 / 0 / 6.0056 | 39 / 0 / 4.9260 | 10 / 0 / 7.5270 | 6 | 0 | 0 |
| -0.25 | 16 / 0 / 5.2408 | 11 / 0 / 1.6302 | 12 / 0 / 9.2174 | 22 | 5 | 0 |
| 0.25 | 13 / 0 / 6.9725 | 39 / 0 / 14.4260 | 7 / 0 / 6.2976 | 6 | 0 | 0 |

The [annotation plan](annotation-plan.md), [clock note](clock-note.md)
and [intersection plan](overlap-plan.md) fix the rules. On the common
representation, if t is the forecast time, A starts at t−3.95 seconds,
B at t−3.25 and the outcome at t. Label shifts apply to both lists.
Use the T-429 constant offset without realignment and verify the
two time origins within one second. No propagation correction is
fitted. Treat duration discrepancies below one microsecond as zero.

## Replay

Obtain [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals),
[supplement v1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1)
from [Burslem, Miller and Isojunno](https://doi.org/10.17605/osf.io/g698z)
under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Credit the 3S-2019-OPS field and acoustic audit teams for recording
and annotation. Keep the original file outside the repository. Set
OSF to its path and CLALL as in [the main instructions](README.md).

```sh
python3 -IB experiments/joint-pause/second.py "$OSF" "$CLALL"
python3 -IB experiments/joint-pause/second_check.py "$OSF" experiments/joint-pause/second.txt "$CLALL"
```

Both programs verify the file hash before reading the primitive
vectors by the offsets of [T-2648](../click-imprint/intervals.py).
Neither evaluates R objects. The [first count](second.txt) merges
intervals before clipping windows. The [separate check](second_check.py)
uses [another timeline](check.py), codes RC from the original three
categories and sweeps clipped endpoints separately within each window
with rational arithmetic on the stored binary times. It checks the
released aggregates, including durations to four places. The [local
check plan](recount-plan.md) preceded completion of the download and
is submitted with the [check result](second_check.txt). This verifies
arithmetic on the same data. The two programs share source offsets
and assumptions about clocks and labelling.

## What changed since the first report?

The later work adds an S2648R measurement audit to T-4100. The entry
in LOG.md keeps the original sample, scores and failed support rule.
The source credit above adds the interval table and the T-2648
reading method to the S429C analysis recorded in SOURCES.md. No
original data were copied. The judgement in DISCOVERY_REVIEWS.md
stands because the two annotations concern a single reused encounter.
