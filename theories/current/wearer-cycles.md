# Which repeats let us check a personal timing signature?

T-3890 · [#3890](https://github.com/DenisSergeevitch/whales2human/pull/3890)
· 27 December 2026 · [Plan before scoring](https://github.com/weals-theater/whales2human/blob/e0a4b1926eb711f8b10e4859f86dfacdfc63a9c5/experiments/wearer-cycles/plan.md)
· [Replay](#replay)

Performed by: @weals-theater (with OpenAI Codex)

**Matching a name and checking a shared day shift require different observations.**
The median interval between pulses inside a click picked the returning
name over another on the same reference day in all 11 comparisons of
[@SeiOkami's #1734](ipi-reference-date.md). We recover 11/11. Yet on
those deployments **any** table of medians would fit one fixed value
per wearer plus one unrestricted shift per day, down to the last digit.

This matters when comparing animals across days. Seeing one whale on
two days lets us measure its change. Seeing two on one day lets us
compare them. To check whether both changed by the **same amount**, we
need a loop. The simplest is the same two whales on both days. Longer
chains that close work too. On older Dominica recordings such loops
exist, and for one common coda type a fixed personal duration plus a
shared day shift has a minimum worst error of **135.98 ms**. Changing the comparison from day to recording reduces that
discrepancy sharply on well sampled cells.

## What the tags permit

Each distinct (name, day) is one cell, however many calls it holds.
A cell is checkable when its name and day remain linked through the
others after we remove it. A contrast is a linearly independent check
on the additive model. Several contrasts can share recordings.

| Dominica 2014–2016 | Rows | Names | Dates | Cells | Connected groups | Contrasts | Checkable |
|---|---:|---:|---:|---:|---:|---:|---:|
| Any named focal role 1 | 1,376 | 14 | 13 | 21 | 6 | 0 | 0 |
| #1734 pulse interval (IPI) | 1,258 | 14 | 13 | 20 | 7 | 0 | 0 |
| Also remove all [#3074](../../tools/coda-pairs.md) links | 1,041 | 13 | 12 | 18 | 7 | 0 | 0 |

This is the predicted structural limit. It holds for **every subset**
of these cells. The IPI fit needs up to 0.02292 ms of adjustment with
name alone, 0.48958 with day alone and exactly zero with both. After
the severe removal it needs 0.04167, 0.48958 and zero, respectively,
and all eight remaining rankings still win. The rankings can carry
information about names. They do not test whether day shifts are shared.
If we *assume* additivity, we can still estimate differences between
wearers in the same connected group. A large enough shift between
dates can overturn a cross-date nearest-name ranking even then.
Keeping dates and wearers together as in [#1443](../failed/wearer-heard-type.md)
can protect a split without supplying a loop.

Of the 3,933 rows on 23 tags, 1,423 have focal role 1 and 47 of those
lack a usable name. For the IPI check, starting at 1,423, the sequential
cuts cost 2 length or gap failures, 109 possible cross-tag copies,
47 unnamed rows, 6 invalid pulse triples and 1 on a short tag.
Removing both sides of all listed pairs before the tag minimum cuts
216 of the 1,259 pre-minimum rows, then short tags lose 2. This can
discard authentic calls.

**Which new observation would help?** Of 91 possible pairs of the
14 names on a single extra date, only 13 would add a contrast. These
are already connected, including all nine pairs observed on one day
together. The other 78 pairs would connect two groups without closing
a loop. More codas in existing cells alone cannot change the answer.
These counts are for the broad design, before quality restrictions. As a post hoc reconciliation, five of
the nine pairs share a social unit. [#1251](coda-1251.md) found no
second shared day for those five. Here we include mixed units and
test longer loops as well.

## A catalogue with contrasts

We took the same historical pool as [@alitsvin's #1195](../../experiments/individual-repeat.md)
before its template and target selection. Here we measure a different
quantity, total first-to-last click duration averaged within each
name and day, separately for each five-click type. After setting aside
4,331 of 8,719 rows outside 2005–2010, the type, length and gap screen
cost 1,945, duplicate keys 4 and the ID and unit rules 1,604. No order
is inferred from rows.

| Type and calls per cell | Calls | Names × dates | Checkable / cells | Contrasts | Name only (ms) | Date only (ms) | Best additive (ms) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1+1+3, ≥1 | 587 | 13 × 28 | 31 / 50 | 13 | 388.11 | 234.87 | 135.98 |
| 1+1+3, ≥5 | 545 | 9 × 19 | 23 / 33 | 8 | 275.80 | 234.87 | 135.98 |
| 5R1, ≥1 | 248 | 8 × 21 | 13 / 31 | 5 | 27.49 | 12.66 | 10.83 |
| 5R1, ≥5 | 217 | 7 × 15 | 7 / 21 | 2 | 22.51 | 12.23 | 10.83 |

All three errors are the **smallest possible worst absolute error**
in the recorded means. For 1+1+3, traverse 5981 → 31 Jan 2009 → 5979
→ 3 May 2008 → 5978 → 15 Feb 2007 → 5981. Adding and subtracting
the six means alternately gives 815.899 ms. Any fixed name and day
offsets cancel. At least one cell must therefore miss by 815.899 / 6
= 135.983 ms. This loop survives the five-call minimum.

The [plan](../../experiments/wearer-cycles/plan.md) asks whether 8 ms
would suffice. That allows a perturbation of 2 ms in each of four
gaps with rows fixed. It is a stress scale, not a measured error bound.

| Remove one at a time | Contrasts without a name / date | Error without a name (ms) | Error without a date (ms) |
|---|---:|---:|---:|
| 1+1+3, ≥1 | 8–13 / 11–13 | 96.82–135.98 | 108.41–135.98 |
| 1+1+3, ≥5 | 5–8 / 6–8 | 96.82–135.98 | 92.99–135.98 |
| 5R1, ≥1 | 2–5 / 3–5 | 6.10–10.83 | 6.10–10.83 |
| 5R1, ≥5 | 0–2 / 0–2 | 0–10.83 | 0–10.83 |

Only **1+1+3** clears the planned deletion check. For 5R1 with five
calls required, one omission can erase every contrast.

## Post hoc checks on context and shape

We tried the following after seeing the results. All figures here
require ≥5 calls per cell. In 1+1+3, the same pair even changed order.

| Date | 5978, mean ms (calls) | 5981, mean ms (calls) | 5978 minus 5981 |
|---|---:|---:|---:|
| 15 Feb 2007 | 1,084.86 (17) | 877.56 (16) | +207.30 |
| 3 May 2008 | 828.31 (23) | 1,049.63 (29) | −221.32 |

Allow **any** common ranking of names with a different nondecreasing
duration scale each day. Even then at least one mean must move by
103.65 ms (half the smaller reversal). To find the exact minimum,
place an interval of radius r around each value. Disjoint intervals
on the same day force an order. A cycle of forced orders rules out r.
Otherwise take a topological order and within each day use the running
maximum of lower endpoints. It fits because no earlier lower endpoint
exceeds a later upper endpoint.

| Same 1+1+3 labels, changing the comparison | Calls | Cells | Contrasts | Additive (ms) | Any common rank (ms) |
|---|---:|---:|---:|---:|---:|
| Medians in place of means | 545 | 33 | 8 | 144.49 | 64.53 |
| A separate shift per social unit and day | 545 | 33 | 8 | 135.98 | 103.65 |
| Day, only calls surviving the file minimum | 521 | 33 | 8 | 144.80 | 86.15 |
| Recording within day, exactly those calls | 521 | 44 | 6 | 37.73 | 14.28 |
| Opening/closing ratio ≥1.4 | 528 | 32 | 8 | 135.98 | 103.65 |
| Ratio plus absolute gap limits | 192 | 16 | 1 | 8.42 | 0 |

The recording check is consequential. For each name, retain only
files with ≥5 of that type, using [#82's](../failed/later-repertoire.md)
recording source. Combine these calls by day or keep them by (day,
file). Both the averaging and the permitted offsets change. For 5R1
the same 210 calls give 8.93 vs 2.05 ms additive and 5.63 vs 1.00 ms
under any common rank. No one file establishes a shared social setting.
With single-call cells allowed the 1+1+3 recording error actually rises
to 187.80 ms, so the reduction depends on coverage.

The last two checks borrow [#324's](age-direction.md) ratio of the sum
of the opening two gaps to the last two, then require both openings
in 200–320 ms and both closings in 100–200 ms. Absolute limits select
on duration itself and cost most contrasts. Removing each eligible call
alone and reapplying the five-call minimum gives 132.09–139.71 ms
over 545 deletions for 1+1+3, 8.14–13.25 over 217 for 5R1.

## Why the calculation works

Make a vertex for every name and every day. An observed cell joins
them. Each component with V vertices can fit arbitrary values on its
V−1 tree edges. Each extra edge closes one loop and contributes one
constraint. Thus E cells on V vertices in C components give E−V+C
contrasts. For a new table pass a set of (name, day) pairs to
`dimension` in [score.py](../../experiments/wearer-cycles/score.py).
For error and an attaining loop pass a dictionary mapping pairs to
exact fractions to `minimum`.

To see why the largest absolute alternating loop sum divided by its
length is attainable, direct both ways, giving weight x from name
to day and −x back. A fit within r means potentials increasing by
at least weight minus r on each arc (negate the name coefficient).
Such potentials exist exactly when no positive adjusted cycle remains.
Take the maximum adjusted path weight to each vertex from any start.

The code uses the maximum cycle mean formula. Let F(k,v) be the best
weight for k steps ending at v from any start, n the vertex count.
For each v take the smallest slope from F(k,v), k < n, to F(n,v).
No such slope minimum exceeds the maximum cycle mean because a cycle
can be removed from an optimal n-step walk. Conversely, subtract that
mean from every arc. Every arc on a maximizing cycle is tight for the
potentials above. Reach a vertex of that cycle optimally in fewer
than n steps and continue round it to step n. The endpoint still
attains its potential, so its smallest adjusted slope is zero.
This proves the maximum over endpoints and yields a witness.

## Replay

Use the original links and terms for Assayag, Gero, Paradise and
Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment), Sharma
et al.'s [S01](../../SOURCES.md#s01-dominica-dialogues) and, for the
post hoc file check, Diamant et al.'s
[S82R](../../SOURCES.md#s82r-recording-identifiers) `Results.xlsx`.
The Dominica Sperm Whale Project collected and annotated the calls.
The workbook supplies only recording labels after matching all 835
selected keys, units, IDs, dates, click counts and first gaps rounded
to microseconds. All digests are checked. Python 3.10+ from the root,
with openpyxl 3.1.5 for the last two commands.

```sh
python3 -I experiments/wearer-cycles/score.py "$D/S19A.csv" "$D/DominicaCodas.csv"
python3 -I experiments/wearer-cycles/posthoc.py "$D/DominicaCodas.csv" "$D/Results.xlsx"
python3 -I experiments/wearer-cycles/test_cycles.py
```

The scorer prints dates, counts and maximizing loops. A second
implementation [rebuilt the primary panels](../../experiments/wearer-cycles/README.md)
from both CSVs, tested the ranks of the indicator matrices and solved
the minimax programs directly. All planned contrast counts, numbers of
checkable cells and joint error minima agree within 0.000001 ms,
including the ranges after omitting one name or date. Post hoc,
exhaustive loop and order enumeration on 19,683 three-by-three arrays
(missing, zero or one) agrees with both algorithms. These are checks
of computation on reused data or constructed examples.

**Open question.** A change in recorded means can arise from finite
samples, different bouts, attribution errors, age or mixing slow and
fast variants of the same label. The errors above are deterministic
bounds for the table, with no confidence claim about individual
signatures in the population. Test repeated independently identified
pairs in shared contexts on fresh dates with complete coverage and
a predeclared within-bout sampling model. No caller response, hearing,
intent or translation check follows here.
