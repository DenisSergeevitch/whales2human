# Replay the Gulf timing check

[T-996](../../theories/failed/gulf-tag-depth-clock.md) - [#4388](https://github.com/DenisSergeevitch/whales2human/pull/4388)
- [Frozen plan](https://github.com/ivanbaluta/whales2human/blob/851bafcd5b739581e849f28916eb2c420ec291a8/experiments/gulf-triangle/plan.md)

Use Python 3.12 and NumPy 2.2.6. Follow the
[clall.txt download](../click-imprint/README.md#inputs-and-commands)
through the first download of clall.txt. Keep D outside the checkout.
Only that file is needed. No manual matching.

```sh
python -I experiments/gulf-triangle/test_method.py &&
python -I experiments/gulf-triangle/run.py --control &&
python -I experiments/gulf-triangle/run.py "$D/S429C/clall.txt" &&
python -I experiments/gulf-triangle/review.py "$D/S429C/clall.txt"
```

Expect twelve tests, four matching planted and recovered labels,
then 425, 481, 560 eligible blocks early and 180, 180, 33 late.
The real run prints `Decision shift won` and `Sensitivity shift won`.
These are the original selection labels. A shift ranked first in
at least one comparison. The labels cannot rule out a schedule.
An absent prediction is printed as `(None, None)`. Empty hit rows
for shifted comparisons are suppressed. Block indices start at
zero on each first list. Divide by 30 and round down for the
ten-minute bin. The last count after dropping one occupied bin
is descriptive. It does not rerank the competitors.

The [post-review script](review.py) prints the alternative block
counts, delay clusters, frequency of each interval count and exact
group comparisons. Expect 236, 220 and 110 early centres at step
6 s. See the [tables](../../theories/failed/gulf-triangle.md#how-often-would-arbitrary-offsets-do-as-well).

## Coverage check added after scoring, 28 December 2026

When we [wrote this check](https://github.com/ivanbaluta/whales2human/blob/381f52c0f112fd7ef3b343077ae1d8f8734d3d1f/experiments/gulf-triangle/README.md#coverage-check-added-after-scoring-28-december-2026)
we already knew the 33 late BC blocks occupied just two bins.
The [subsequent count](https://github.com/ivanbaluta/whales2human/blob/d7a0427380770b2352cc37d78fd02a5170deaef3/experiments/gulf-triangle/run.py#L88-L93)
also checks the supply of marks on Y. For each centre d, bound
the possible support using exactly the original eligible X
blocks. For a block starting at s, require at least ten retained
Y marks in [s-d-3, s+20-d+3) seconds. Count distinct ten-minute
bins of X with at least one such block. Each actual hit must
pass that screen. It need not work the other way round.
Report all four schedule values and the range over shifted
centres. Keep every score, prediction and decision unchanged.

## Clarifications after review, 28 December 2026

The [original plan](plan.md#count-repeated-coincidences) used
"retained extent" without specifying whether to reset it at the
split. The code used the **first and last retained marks on each
full list**, clipped to the portion. For the alternative reading
keep the original thinning, then restrict each list to its portion
before finding its endpoints. Repeat the 10 ms comparison. Keep
the full-list scores for the original decision.

These diagnostics follow [the independent recount](https://github.com/DenisSergeevitch/whales2human/pull/4388#pullrequestreview-6527114163).
We knew the results and the reviewer's estimates. No new test set.

1. Freeze the eligible X blocks and the original matching rule at
   10 ms. Around each distinct proposed offset take integer multiples
   of 6 s within 300 s either way, including zero. Six seconds is
   the width of one search band. Repeat at steps of 5 and 7 s.
   Remove duplicate centres. Keep a centre only if **every** retained
   block's padded Y window fits in Y's portion and full-list extent.
   The distant subset is at least 100 s from every proposed offset.
2. Score each surviving centre. From this finite set draw disjoint
   groups of the original sizes uniformly without replacement. Count
   both a higher group maximum (ties within the group allowed) and
   a unique highest centre with at least three intervals (step 4).
   Compute exact proportions over all draws. The original shifts
   had fixed spacings, so these are reference rates for group size.
   The pairs share data. Do not multiply the rates across pairs.
3. For the early proposed centres and the original leading shifts,
   take the median hit delay in each occupied ten-minute interval.
   Count how many such medians fit in any one closed window of
   total width 50 ms. This checks repeatability at one delay
   separately from the within-block match.

For the exact count let m and n be the two group sizes and N the
number of available centres. For each possible top score let L be
the number of centres below it and F the number at it. Choose the
n rivals from L. Choose the m contenders from the remaining L+F-n
centres, excluding choices entirely below the top score. For a
unique leader, require a score of at least three and choose one
of F and m-1 of the remaining L-n. Sum over scores and divide by
`C(N,n) C(N-n,m)`, where C counts combinations. Swap m and n for
the other group. The tests also enumerate a small tied example.
