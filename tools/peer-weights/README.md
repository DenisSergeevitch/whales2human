# Removing a less frequent W01 control changes the contrast more

[T-4526](https://github.com/DenisSergeevitch/whales2human/pull/4526) · Study 202 · @eugeneasib with OpenAI Codex · 28 December 2026 · [Scope](plan.md)

**In T-78 the most frequent peer appears 25 times. Removing it from
the controls changes the advantage by 0.63 percentage points. Removing
a different peer used 19 times costs 8.17 points.** All 39 single-peer
deletions retain a positive contrast. The source labels, matched lists
and outcomes were already known. This is a retrospective influence check.

## Why row 52 matters

[W01](../../discoveries/closing.md#could-a-listener-just-count-clicks)
compares a forecast of at most two further marked clicks with up to
three peers at the same click count on the same date. For each matched
forecast let O be its hit indicator and E the mean hit indicator of
its listed peers. Report 100 times the mean of O − E, in percentage
points. Each forecast gives a peer 1/k units of control weight when k
peers qualify. Repeated peers can have different numbers of clicks left
at different comparison positions.

The [T-78 list](../../experiments/retagged-closing-cases.csv) has
70 forecasts. Exclude 19 without controls. The other 51 have 49 hits
against 187/6 expected. The original advantage is **34.97 points**.

- The 131 candidate pairs use **39** distinct control rows. Twenty-one
  recur, seven act as both a hit and a miss, and 19 also make a matched
  forecast. There are 51 + 39 − 19 = 71 distinct row IDs across these roles.
- Row 129 supplies 10/51 of control weight (25 uses). Dropping it only
  as a peer leaves 50 forecasts, 48 hits, 185/6 expected and **34.33 points**.
- Row 52 supplies (22/3)/51 of weight (19 uses). Dropping it leaves
  51 forecasts, 49 hits, 106/3 expected and **26.80 points**. Eleven
  times it is a miss beside two hits. Once it is a miss beside one hit.
  The other seven deletions leave E unchanged. Thus the expected total
  increases by exactly 11/3 + 1/2 = 25/6. This explains the larger drop.
- Withhold each peer in turn, keep its own forecast if any, average the
  surviving controls, and skip a forecast if none remain. The range is
  **26.80 to 37.58 points**, lowest without 52 and highest without 124.
  It describes different lists and sometimes different denominators.
  It cannot measure the bias due to reuse.

For any weights use (sum of weights)² divided by the sum of their
squares as a concentration index. The 39 peer rows give **12.53**
equally weighted peers under W01, versus 12.44 if every edge gets
one vote. Neither quantity counts independent animals or events.

## What happens if replacement peers are allowed?

After writing the scope we also used @antonakulov's [T-3827 case list](../../experiments/w01-single-use/audit.txt)
and its [arm definitions](../../experiments/w01-single-use/results.md#L183-L191).
Base arms b0 and b1 use the old and list-based duplicate screens
respectively. The b0 S19A cases reproduce all 51 matched T-78 rows,
their peer IDs and remaining counts. On both S01 and S19A, with
either screen, 129 is most frequent and removing 52 gives the lowest
advantage. These are four views of the same field observations.

[T-2698](../../theories/current/ending-sound.md) reported missed clicks
in 52 and 129. Withhold both as controls together. Neither issues a
matched forecast in these lists. Compare with T-3827's Lost arms l0 and
l1 which rebuild the matches after excluding both rows. The script checks
that retained forecast IDs agree exactly within each comparison.

- S19A old, 44 remaining. The advantage is 25.38 points without
  replacements and 22.35 with replacements.
- S19A list, 43 remaining. The figures are 24.42 and 21.32.
- S01 old, 47 remaining. The figures are 25.89 and 23.76.
- S01 list, 45 remaining. The figures are 24.44 and 22.22.

All four lose seven forecasts. The residual difference within each
line comes from the controls chosen for the very same forecasts.
This is ordinary peer averaging. [T-843](../../theories/current/disjoint-peers.md)
and T-3827 also ask a separate question about single-use matching.

## Pacific S02. What do the published margins permit?

For the [original float comparison](../../discoveries/closing-disjoint.md)
use [the first 28 date lines of the replay](../../experiments/recheck-closing-disjoint/score.txt#L7-L34).
There are 129 matched forecasts, 249 candidate edges and 71 pairs at
maximum single use. The date concentration indices are **9.49, 7.56
and 13.81**, respectively. For example, 5 August 2000 contributes
29 forecasts, 63 edges and 12 single-use pairs. The three measures
give different weight to the same date.

The 91 distinct peers include 43 reused peers and 29 matched forecasts,
giving 191 row IDs in the union. The public summaries used here do not
provide the complete S02 edge list. We make two separate calculations.

1. **One vote per edge.** With 48 singletons, 43 repeated peers, 249
   uses and a maximum of 15, the sum of squared uses ranges from 1,107
   (48 ones, 24 fours, 18 fives and one 15) to 2,153 (48 ones, 34 twos,
   one 13 and eight 15s). The corresponding index ranges from 28.80 to
   56.01. To use day information, on a day with F forecasts, P edges
   and M single-use pairs, enumerate positive degrees summing to P,
   each at most min(F,15), with at least M peers. Keep the smallest
   and largest sums of squares for each count of singletons, repeated
   peers and whether 15 occurs. Combine days by addition, requiring
   48 singletons, 43 repeats and at least one 15 overall. The extrema
   become 1,111 and 2,031, giving **30.53 to 55.81**. This is an outer
   bound. Actual pair assignments, timing and shared roles impose
   additional constraints.
2. **One vote per forecast, divided among its peers.** A peer used 15
   times must appear on a day with at least 15 forecasts. Three dates
   meet that condition. With t forecasts having three peers, the numbers
   with one and two are 2F − P + t and P − F − 2t. Enumerate nonnegative
   integer solutions. Sum the 15 smallest or largest available weights
   (1, 1/2 or 1/3), one per forecast. Across those dates, row 19310 can
   carry **5 to 13** forecast units by these constraints, or 3.88% to
   10.08% of 129. A frequency of 15/249 alone cannot identify its weight.

The second calculation does not use the first index as a bound on W01.
Neither calculation gives a confidence interval. To recover exact Pacific
weights, retain the primary three-peer edge list from
[the local S02 replay](../../experiments/pacific_disjoint.py) with
`--details` and its original arithmetic. New continuous encounters with
independent boundary marking remain the test of actual call endings.

## Credit and limits

[S01](../../SOURCES.md#s01-dominica-dialogues) by Sharma et al. and Project
CETI and [S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag et al.
share Dominica Sperm Whale Project recordings. [S02](../../SOURCES.md#s02-pacific-codas)
is from Hersh et al. and the Pacific field teams. Credit to @siriusfreak
for [T-78](../../discoveries/closing-retagged.md), @weals-theater for
T-843, @d0kukin for the Pacific comparison and @aklto for its replay.
We used only the published summaries. No calls were reread, reattributed
or tested for listener response. See the [endings guide](../../theories/current/ending-guide.md).

## Offline replay

Run from the project root with Python 3.11+ and Git supporting
`--no-lazy-fetch` with [the pinned commit](https://github.com/DenisSergeevitch/whales2human/tree/3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9)
available locally. Or append `--snapshot PATH` to each command with the
pinned files in their original paths under PATH. The script checks the
SHA-256 of each input listed in `PINS` and prints JSON to stdout.

```sh
python3 -IB tools/peer-weights/test_peers.py
python3 -IB tools/peer-weights/peers.py
```

Expect eleven tests and JSON giving all peer omissions. Codex checked
each T-78 change using the original printed fractions, cross-checked
eight published totals and used an independent balancing and packing
calculation for the Pacific bounds. Small exhaustive tests check the
dynamic program and the divided-weight limits.
