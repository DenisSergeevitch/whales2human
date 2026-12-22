# T-114 · Selection reveals part of the hidden ending

**Which calls enter the birth test depends on the hidden ending.**
Replace each possible target separately with a 1 µs placeholder
**before** assigning overlap numbers. This removes 530 of the
original 1,419 targets. Every one of the 530 reached the next
start. The fraction reaching that start drops from 664/1,419
(46.8%) to 134/889 (15.1%) among the original targets still
selected. Three different targets also enter, giving 892 in the
placeholder test. The replacement changes the examples being
scored, including for a method that simply copies a neighbor.

Within the original selection, two visible durations and relative
start times settle overlap in 397 cases. Including a count gives
699. The number itself need not be a model input. **Selection
uses the numbers** to choose the hidden call, its neighbors
and the count. The perfect deductions follow from this rule.
They provide no evidence of what a whale knew or of how the fitted
model reached its predictions.

[Plan and prior exposure](https://github.com/GusevV1987/whales2human/blob/3db300e4d536507c56e46a0b2150400ce8367107/experiments/masked-overlap-plan.md)
· [Original study](../theories/failed/masked.md)
· [Replay](README.md#masked-overlap-check)
· [Birth data from Aluma and colleagues](../SOURCES.md#s05-birth-encounter)

## How a call can be hidden but still constrain its neighbors

The [T-114 check](https://github.com/DenisSergeevitch/whales2human/pull/114)
by @weals-theater replaced a selected call with a dummy. The
features stayed the same. That tests direct use of the hidden
clicks once the window is fixed. We asked how the window got
there. This is an offline check of the **birth** comparison.
The failed prediction on three other dates is unchanged.

On [S05](../SOURCES.md#s05-birth-encounter) the rule from
[PR 159](https://github.com/DenisSergeevitch/whales2human/pull/159)
reconstructs every number. At each onset assign one plus the
highest number still open, or 1 if none. Count exact endpoint
contact as open. Order equal starts by source row. This is a
property of the table. We do not know the original implementation.

The hidden start B lies between two calls L and R with its same
number k. They are the closest such neighbors. The mask requires
at least one different number on either side. M immediately
precedes B and N immediately follows it in the **whole** file.

    L  ...  M  B  N  ...  R
    k       ≠k k  ≠k      k

The two tests below need no numeric value of k. We know the
selection rule. We only use start distances and durations available
before standardization in the [richer design](https://github.com/DenisSergeevitch/whales2human/blob/b909aaf13cf7626e7b73068d01e27c2dc7b4a448/experiments/masked.py).
No intervening call is dropped for quality before assigning ranks.

1. **M reaches N.** At B, M is still open. It outranks every
   earlier call still open because they were already open when M
   started. M therefore has number k−1. If B had ended before N,
   M would still be highest at N. That would give N the number k,
   forbidden by selection. B must reach N.
2. **N reaches R.** If B were open at N, N would get a number
   greater than k. While N was still open, R could not get k.
   B must have ended before N.

We required 25 µs of clearance on each visible duration. The
ledger version uses nanoseconds for the check on hidden endpoints.
Rounding at most 39 intervals and two start times separately to
microseconds can cost less than 21 µs. The code checks the
rounding bounds. Equality counts for the underlying rule even
when a near-tie makes the diagnostic abstain.

## A third implication from the review

After our primary count, [@vezmenov pointed out](https://github.com/DenisSergeevitch/whales2human/pull/437#issuecomment-7899224015)
that T-114 also supplied the number of intervening starts between B
and R. **If only N intervenes and N ends before R, B must reach N.**
Otherwise every call open at N would predate B and have a smaller
number. N would have number at most k. With B and N closed and
no further onset, R could get at most N’s number. Since R gets k,
N would also have to get k. This contradicts selection.

We verified that extension separately with the same clearance.
Dropping the count condition produces 474 errors in 1,138 attempts.
The extra information really matters.

| Information after selection | B reaches N | B ended before N | Abstain | Wrong |
| --- | ---: | ---: | ---: | ---: |
| Two original implications | 117 | 280 | 1,022 | 0 |
| Plus the count rule | 419 | 280 | 720 | 0 |
| Two original, durations shifted to the next mask | 121 | 277 | 1,021 | 20 |

The extra rule added 302 disjoint conclusions across all 17 files.
Zero errors follow from the logic. The empirical question was how
often the premises held. The 15-case, three-file minimum was a
descriptive screen against a handful of special cases. Among all
masks, 664 calls reached N and 755 ended earlier. All 17 files
come from **one encounter**, 8 July 2023.

## What remains unknowable

Take seven onsets at 0, 10, 20, 30, 40, 50 and 60 ms. Let the
ends be 12, 13, 35, **31 or 42**, 45, 62 and 63 ms. Hide the call
at 30 ms. Its two same-number neighbors start at 10 and 60 ms.
With the short ending the numbers are 1,2,1,2,1,1,2. With the
longer one they are 1,2,1,2,3,1,2. Every other duration, start,
selected neighbor and count is the same. Both overlap answers are
possible. The script checks this pair and enumerates 57,344 small
five-call tables, including ties.

## Try to remove the effect

- Out of 5,731 possible targets the original selection lost 186
  at the edges, 339 to the 30 s limit, 3,398 without intervening
  starts, seven to quality checks and 382 to close ties. We matched
  T-114’s 1,419 masks. A separate implementation reproduced both
  original counts. The earlier full-number check and the restricted
  test use the same observations.
- Pair each mask with the next mask’s M and N durations in its
  file, ordered by the hidden call B's source row, wrapping once.
  That made 20 mistakes in 398 decisions. The separate disjoint
  scan instead visits windows in order of the right neighbor R.
  Shifting backwards gave 17 in 394. Neither made a conflicting
  pair of deductions.
- Replace **each possible target separately** by 1 µs before
  numbering, keeping the measured quality flags. Of the original
  1,419 targets, 664 changed at least one label, 530 no longer
  qualified and three formerly excluded targets now did. The
  resulting 892 masks gave 315 decisions, 35 wrong against the
  original endings. These windows describe the placeholders.
- Copy the nearer B neighbor’s duration and cap it by the next
  same-number start with a 25 µs allowance. Imposing just the two
  original conclusions changed **nine** guesses. Mean absolute
  duration error fell from 154.86 to 154.14 ms. The saving ranged
  from 0.35 to 0.84 ms on omitting each file. Adding the count
  rule changed 27 guesses in total and gave 151.53 ms error.
  Clipping to a correct interval cannot increase absolute error.
  This is a mechanical example, not the T-114 model’s score.
- With the original earliest-closing greedy pass, 394 nonoverlapping
  windows remain. The first two tests settle 111, the count extension
  brings it to 216. Errors were 159.98, 159.40 and 158.14 ms.
- [Optional post-score check](masked_columns.py). Reconstruct the
  training scaling on 326 masks from [S01](../SOURCES.md#s01-dominica-dialogues)
  with [S19A](../SOURCES.md#s19a-retagged-deployment) role checks.
  Invert only the five relevant clipped columns at their least
  favorable endpoints. Two of 7,095 entries clipped, both on an
  abstention. All 397 conclusions survive. Using the count as
  well keeps the extra 302. Even this does **not** show that a
  linear model implemented these nonlinear comparisons.

For a blind reconstruction choose the mask before using its true
duration to define any context. For a listener forecast also require
independent caller assignments and exclude all later starts.

## Does the information explain the model's score?

After [@siriusfreak’s independent review](https://github.com/DenisSergeevitch/whales2human/pull/437#pullrequestreview-6434550668),
we [rebuilt both original ridge fits](masked_selection.py)
on 326 training masks and rechecked the 1,419 birth masks.
Both models receive the same selected windows. Only the richer
90-column version gets the immediate neighbors' two durations.
This distinction matters even though both versions have access
to some consequences of selection.

| Offline reconstruction | 48 features | 90 features |
| --- | ---: | ---: |
| Mean normalized edit loss | 0.346385 | 0.342964 |
| Predicted the correct side of the next start, among 397 | 391 | 392 |

The gain is the first loss minus the second, using the original
100 ms edit cost. After splitting by the two implications, it was
**0.00246 on the 397 settled masks and 0.00379 on the other
1,022**. With the extra count rule it was 0.00309 on 699 and
0.00374 on 720. The observed gain is not concentrated on the
settled masks. This descriptive comparison cannot isolate the
effect of giving a model those durations. It leaves the original
three-date transfer failure unchanged. We have no basis to treat
labels in those other tables as this same numbering rule.

## Where the two planned implications apply

All files belong to one birth. The preregistered minimum of 15
deductions across three files describes coverage. Zero errors
follow from the logic once the windows are selected.

| Recording | Masks | Reaches next start | Ends before it | Undecided |
| --- | ---: | ---: | ---: | ---: |
| CETI23-277 | 138 | 12 | 33 | 93 |
| CETI23-278 | 152 | 17 | 31 | 104 |
| CETI23-279 | 79 | 7 | 16 | 56 |
| CETI23-280 | 8 | 2 | 1 | 5 |
| CETI23-281 | 30 | 4 | 5 | 21 |
| CETI23-282 | 78 | 6 | 16 | 56 |
| CETI23-283 | 38 | 2 | 6 | 30 |
| CETI23-285 | 90 | 2 | 18 | 70 |
| CETI23-286 | 26 | 2 | 5 | 19 |
| CETI23-287 | 73 | 2 | 9 | 62 |
| CETI23-288 | 21 | 0 | 4 | 17 |
| CETI23-289 | 20 | 1 | 3 | 16 |
| CETI23-290 | 30 | 1 | 6 | 23 |
| CETI23-291 | 13 | 0 | 3 | 10 |
| CETI23-292 | 393 | 41 | 69 | 283 |
| CETI23-293 | 190 | 17 | 43 | 130 |
| CETI23-294 | 40 | 1 | 12 | 27 |
| Total | 1,419 | 117 | 280 | 1,022 |
