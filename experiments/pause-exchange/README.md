# T-4315 · Where the excess of close starts falls

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**The original count reproduces. Our narrower prediction fails.**
On the starts we can move, 73 pairs are less than 150 ms apart.
Moving whole streams by seconds gives 27.54 expected pairs. Trading
nearby pauses instead gives 57.82. If each date also keeps its
number of pairs less than 300 ms apart, we expect 70.92. The
remaining difference is 2.08 pairs, with conditional upper tail
0.359. That final comparison asks about the distribution *inside*
the 300 ms window. It deliberately removes any signal carried by
the total number in that window.

A [post hoc order check](#does-the-order-of-the-two-roles-explain-the-contrast)
also scores the original 590 starts. Fixing the number of recorded
role changes by date raises the local expectation before conditioning
on T from 57.82 to 58.21. Fixing the entire order raises it to 69.58.

[Question](../../theories/current/pause-exchange.md) ·
[Initial plan](plan.md) · [Later diagnostics](weights-plan.md) ·
[Full counts and checks](results.txt)

## Which starts could move?

We reconstruct @NikitaZhidkov's
[T-2357](../../theories/failed/answering-alone.md) from the
[external tables](#replay-and-credit). This was the whale comparison
in [T-2627](../../theories/current/known-callers.md). Both analyses
already knew every date. We use the same two recorded roles, W
for the putative tag wearer and O for all other attributed starts.
The historical shifts draw a displacement on either side from 2 to
10 seconds, wrapping inside a cluster. Direct integration gives
116 near pairs against 48.351625, a ratio of 2.399.

* The 23 S19A tag views have 3,933 entries including 157 missing
  role labels. Choosing one view per date leaves 3,071 labeled rows.
  The original click and similarity screens remove 146 O. Clustering
  and minimum counts remove 366 more rows. The 65 retained clusters
  on 14 dates have 1,076 W and 1,483 O. No independent test set.
* In runs with usable W clicks, take up to four successive pauses,
  each from a W end to the next W start. Hold both ends of this
  batch fixed and try every distinct order of its pauses. Each coda
  moves intact at the same rank. Every O stays fixed. Keep both
  original screen decisions for each W with **every** O on the tag,
  including O originally screened out. Full eligibility, constants,
  ties and batch boundaries appear in the [plan](plan.md).
* Of 4,805 candidate orders summed across 285 batches, 3,692 remain.
  There are 249 batches with at least one W that can move. We count
  every pair of a movable W and a retained O in its cluster. This
  leaves 590 W in 63 clusters, excluding 486 W and 43 of the 116
  near pairs. W and O can each contribute more than one pair.
  All comparisons below use this support within their own panel.
  The date with most clustered rows ranks fourth chronologically.
  It supplies 248 movable W and 34 near pairs.

The support stays fixed under reassignment. A batch has the same
multiset of pauses between 2 ms and 30 s in every order. Thus the
endpoints, coda order, recording boundaries and run breaks stay
fixed. Each movable stretch is still connected through W alone,
with successive pauses at most 30 s. It spans the same fixed
endpoints, so it cannot detach a retained O or merge clusters.
Every W–O screen decision depends on just one moving batch, since
O stays fixed. Starting from any admissible order thus yields the
same orders and movable rows. The calculation also checks the
reconstructed pauses and cluster limits for each allowed order.

## Exact conditional comparison

Let N count absolute lags below 150 ms and T those below 300 ms.
Give every distinct admissible order equal weight independently
within each batch before conditioning. Multiply the polynomials
whose coefficients count orders with each (N,T) in a batch.
Within each date keep just the coefficient of its observed T,
a polynomial in N. Multiply those polynomials across dates.
Coefficients at each N count entire schedules. Normalize by their
sum for exact probabilities. Several orders can have the same counts.
No individual pair is treated as an independent trial.

| Panel | N / T observed | N under local exchange | N given T by date | N / conditional mean | Conditional upper tail |
| --- | ---: | ---: | ---: | ---: | ---: |
| All dates | 73 / 134 | 57.817 | 70.918 | 1.029 | 0.359 |
| Drop largest date | 39 / 66 | 31.594 | 37.791 | 1.032 | 0.403 |

The planned rule required a ratio at least 1.20 and an inclusive
upper tail at most 0.01 on **both** panels. Both missed. Leaving out
each date in turn, the ratio ranges from 1.018 to 1.065 and the
tail from 0.206 to 0.433. Removing each of the 12 maximal runs of
consecutive dates gives the same extremes. See [date contributions](results.txt).

| Conditional support | All | Drop largest |
| --- | ---: | ---: |
| Dates with variable N | 11 | 10 |
| Batches whose N can vary | 97 | 49 |
| Specific near pairs that cannot leave | 8 | 7 |
| Attainable range of N, every integer | 15–126 | 14–60 |
| Smallest attainable upper tail | 8.56 × 10⁻⁵¹ | 1.03 × 10⁻¹⁷ |
| First passing N | 86 | 46 |
| Pass probability under hypothetical doubling | 35.5% | 23.7% |

For each batch we check which orders can be extended to the day's
total T by combining reachable totals before and after the batch.
Intersect the near pairs across these orders. The fixed identities
are fewer than the minimum N because *some* pairs can be required
without specifying which. The individual date results illustrate
the danger. At rank 9 the only inner pair is forced. Rank 14 must
put its one close pair outside the inner window.

The final row is exact **sensitivity under a proposed preference**.
Weight each admissible schedule after conditioning by 2 raised to N.
Even that alternative seldom reaches the planned cutoff. These
are theoretical probabilities in each panel separately. The actual
observed shares were 73/134 and 39/66. No empirical detection rate
or frequency of biological coordination follows.

### Five planned changes

Each starts again at the main rule. The disputed-row control freezes
flagged W and drops flagged O from scoring, keeping the original
flags fixed. The last row allows orders that would alter eligibility
and serves only to expose dependence on the screen.

| Change | Movable W | All, N vs conditional mean | Tail | Drop largest, N vs mean | Tail |
| --- | ---: | ---: | ---: | ---: | ---: |
| Two pauses | 383 | 49 vs 46.32 | 0.221 | 27 vs 26.23 | 0.435 |
| Offset first batch | 438 | 54 vs 56.47 | 0.774 | 30 vs 30.49 | 0.645 |
| Match preceding click count | 504 | 66 vs 64.56 | 0.407 | 35 vs 33.72 | 0.382 |
| Disputed rows | 552 | 66 vs 63.85 | 0.348 | 33 vs 31.87 | 0.410 |
| Drop screen preservation | 661 | 74 vs 72.10 | 0.382 | 39 vs 37.18 | 0.334 |

## Why the comparison changes

We added these [diagnostics](weights-plan.md) after seeing the
primary scores. Each local tail below is inclusive and calculated
**before** fixing the number of pairs within 300 ms.

| Panel and lag | Observed | Wide shifts | Local exchange | Local upper tail |
| --- | ---: | ---: | ---: | ---: |
| All, under 150 ms | 73 | 27.54 | 57.82 | 0.00422 |
| All, 150 to <300 ms | 61 | 27.65 | 48.65 | 0.0157 |
| All, under 300 ms | 134 | 55.19 | 106.47 | 0.0000594 |
| Drop largest, under 150 ms | 39 | 12.47 | 31.59 | 0.0407 |
| Drop largest, 150 to <300 ms | 27 | 12.54 | 22.30 | 0.121 |
| Drop largest, under 300 ms | 66 | 25.01 | 53.89 | 0.00978 |

Both bands have more pairs than expected under local exchange.
A coherent surplus across both bands can therefore leave little
extra concentration in the inner one. The local tails describe
this specific exchange law. Multiple diagnostics on the same
recordings cannot serve as new confirmation.

Suppose a whole schedule has weight λ to the power N times one
positive factor per date raised to that date's T. Conditional on T
by date, the latter factors cancel. For counts c(k) of allowed
schedules with N=k, the remaining mass is proportional to c(k)λᵏ.
Find the λ matching the measured N in expectation, then bound it
by inverting the inclusive upper and lower tails at 0.025 apiece.
Increasing λ shifts mass to larger N. We bracket every root by
rational bisection. The interval has at least 95% coverage under
this stipulated conditional sampling law for a fixed common λ.

| Panel | Fitted λ | Interval | Probability of N at most observed if λ=2 |
| --- | ---: | ---: | ---: |
| All | 1.115 | 0.694–1.794 | 0.00756 |
| Drop largest | 1.155 | 0.554–2.423 | 0.0786 |

The main cutoff is demanding even under λ=2. Yet on the full panel
73 is unusually *low* under that same doubling law. These probabilities
refer to different tails and different thresholds, 86 versus 73.
After removing the largest date, doubling is inside the interval.
A schedule weight per extra pair is a statistical assumption.
It cannot measure an animal's preference on these recordings.

## Limits

Local pauses may depend on their position, neighbors, dive state
or a common cue. Uniform exchange can break such dependence. Fixing
T can also remove genuine coordination, and a short pause moved
past a different coda could be implausible. The screens cannot
rule out unmarked calls, split codas, shared clicks, echoes or
wrong assignments. Recorded time includes propagation and timing
errors. Exact decimal arithmetic reproduces the table, with no
guarantee that a start was measured to the last decimal.

This test leaves both the comparative vote of T-2627 and the
simulated answering model of T-2357 as they were. It describes
which timing contrasts survive a different comparison. We have
no behavioral label, evidence of hearing, held-out encounter or
new information about a particular recipient.

## Replay and credit

Python 3.12, standard library. Use the repository root and the raw
versions linked below outside this tree. Set `retag` and `calendar`
to their local paths. No manual judgments. Compare stdout to
[results.txt](results.txt).

```sh
python3 -I -B experiments/pause-exchange "$retag" "$calendar"
```

* Shane Gero and the Dominica Sperm Whale Project collected and
  annotated the original records. [S19A](../../SOURCES.md#s19a-retagged-deployment)
  by Assayag, Gero, Paradise and Diamant supplies the [retagged
  table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  [S01](../../SOURCES.md#s01-dominica-dialogues) by Sharma, Gero,
  Payne, Gruber, Rus, Torralba and Andreas with Project CETI supplies
  [DominicaCodas.csv](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv)
  for calendar votes alone. Its length cap prevents full matching.
  Separate data terms unclear, link only.
* @ormeilu's [encounter register](../../tools/encounter-register.md)
  verifies the votes. @lemonleks's [pair list](../../tools/coda-pairs.md)
  and the [known faults](../../tools/known-faults.md) inform the
  disputed-row check. [roster.py](roster.py) enforces five SHA-256
  pins, reconstructs the screen and integrates historical shifts.
* [exchange.py](exchange.py) enumerates legal orders and counts
  schedules exactly. [independent.py](independent.py) uses a second
  parser, register dates directly, right-to-left placement, a
  periodic integral and separate polynomial multiplication. The
  historical count, all primary batch multiplicities, shift means
  and date histograms agree. [check.py](check.py) includes 1,728
  small exhaustive cases and exact boundary tests. [weights.py](weights.py)
  inverts the tails. All implementations here are by Codex.
* **Timing, 28 December 2026 UTC.** The first local commit was at
  03:05:37. The first conditional run was at about 03:08.
  The follow-up plan was committed locally at 03:09:00 after the
  initial scores and before calculating its diagnostics. The
  [draft](https://github.com/DenisSergeevitch/whales2human/pull/4315)
  opened at 03:09:39, after the first run. The follow-up appeared
  on the branch at about 03:13, also after its calculations.
  The preserved local plans document the order. The comparisons
  are exploratory and make no claim of prospective public registration.

## Does the order of the two roles explain the contrast?

[Post hoc plan](order-plan.md) · [Code](role_order.py) · [Counts](role_order.txt)

The original exchange preserves the order within each role. Of the
590 movable W, 250 could pass an O in at least one permitted order.
We now hold the number of W–O changes fixed by date, motivated by
[T-3974](https://github.com/DenisSergeevitch/whales2human/pull/3974).
Separately, we preserve every W–O onset comparison in its cluster.
The table scores **the same 590 W throughout**. Each cell gives
the expected number below 150 ms and the inclusive upper fraction.
Every restriction uses the original eligible schedules.

| Additional restriction | All, observed 73 | Without largest date, observed 39 |
| --- | ---: | ---: |
| None | 57.82 / 0.00422 | 31.59 / 0.0407 |
| Change count by date | 58.21 / 0.00470 | 32.20 / 0.0523 |
| Full order | 69.58 / 0.214 | 38.13 / 0.442 |
| T by date | 70.92 / 0.359 | 37.79 / 0.403 |
| Change count and T by date | 70.32 / 0.309 | 37.38 / 0.350 |
| Full order and T by date | 73.56 / 0.637 | 39.73 / 0.715 |

Each batch begins and ends at a fixed W. Let V count consecutive
W gaps in that batch containing at least one O. The batch contains
exactly 2V changes, checked by merging the onset lists directly.
The screens prevent W–O ties. Batches share no gaps, and all
outside changes stay fixed. Fixing the sum of V within a date
therefore fixes its total changes over clusters. The fixed-count
permutation expectation stays constant too, since the counts of
both roles stay fixed within each cluster.

The contrast before fixing T survives almost intact at fixed change
count on the full panel. Holding the whole order fixed has a much
larger effect. It also removes some timing freedom by construction.
Under that restriction 481 W still move. The other 109 contribute
35 fixed inner pairs. With the original unrestricted orders those
109 supplied 35 against 22.35 expected. Their difference of 12.65
accounts for **83.3%** of the original excess of 15.18. Without
the largest date the corresponding share is 95.6%.

### Comparing the same 481 starts

For these 481 W the observed N is 38. Without the order restriction
their mean is 35.47, compared with 34.58 when order is fixed.
Conditioning on their own T by date gives 41.11 and 38.56,
respectively. The shift expectation is 20.62. The small excess
on these rows already exists under the original local exchange.
Which rows remain movable depends on the observed order. The
unrestricted comparisons on this frozen subset and its complement
are descriptive, with no adjustment for selecting the rows.
In the fixed-order runs only, dropping the constant rows leaves
the tails unchanged after accounting for their contributions to T.

From the repository root run

```sh
python -BI experiments/pause-exchange/role_order.py "$retag" "$calendar"
```

The program enumerates schedules and accumulates their exact
multiplicities by V and T when requested. It packs the polynomial
in N in an integer base larger than the total number of schedules,
so no coefficient can carry into the next. It checks small examples
by direct enumeration. The [full output](role_order.txt) calls the
original rows A, the 481 rows B and their complement rest. The
planned conditional result still fails. None of these comparisons
isolates the timing of a genuine reply.

## Conditioning on which starts could move

The 109 W are selected by their observed order. In this
[later check](membership-plan.md) we repeat that selection under
each possible schedule. Within a batch, group the eligible schedules
by their complete W–O order. For each group separately, find the W
positions whose onset varies within the group. Keep every schedule
whose group has **exactly the same set of movable positions** as the
observed group. An order represented by several schedules keeps its
full multiplicity. The membership restriction factors by batch, since
shared endpoints never move.

Summed across batches, 2,532 of 3,692 schedules remain. In 79 batches
there is more than one allowed W–O order. Of the 109 W that were
fixed under the original order, 58 can now move. Each retains the
property that it would be fixed if its new order were held constant.

| Panel outside B | N | Mean N given membership | Upper tail | Mean N also fixing T | Upper tail |
| --- | ---: | ---: | ---: | ---: | ---: |
| 109 W, all dates | 35 | 28.161 | 0.000971 | 30.121 | 0.00513 |
| 57 W, omit largest date | 21 | 17.417 | 0.01389 | 18.533 | 0.03556 |

Before fixing T, the excess exceeds 20% on both panels, with
six and five dates allowing N to vary. Without the largest date
the upper tail is exactly 1/72. Only 22, the maximum feasible N
on that panel, would meet both numeric criteria. The diagnostic
therefore falls short. Conditioning also on T within this subset
reduces both ratios below 1.20. The broader original test still
fails. Conditioning addresses this membership rule only. The
question was chosen after seeing the earlier contrasts.

Run `python -BI experiments/pause-exchange/membership.py "$retag" "$calendar"`.
The [output](membership.txt) includes A, B and their complement.
The probability of the exact membership pattern is reported to
describe the restriction on the schedule space. With so many
batches, an individual pattern can have extremely small mass.
That mass is not a tail probability.

## Timing of the two follow-ups

The order plan was committed locally on 28 December 2026 at 03:51:28
UTC after the first fixed-order run with changed support and before
the same-row and change-count comparisons at about 03:52:46 UTC.

The membership plan was recorded locally at 03:55:28 UTC on
28 December 2026 after the same-row comparisons. Its first
calculation followed at about 03:56 UTC. The public record came
later. The parent experiment's original decision is unchanged.
