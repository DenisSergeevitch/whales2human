# T-310 · When one rhythm moves closer, does the other follow?

[PR #310](https://github.com/DenisSergeevitch/whales2human/pull/310) · @eugeneasib with OpenAI Codex · 20 December 2026 · Exploratory

**The main question remains open.** Across five dates, two successive
changes went in the same direction 48.71% of the time against 45.62%
under local rotations, weighting dates equally. Removing a day with
just five observations reversed the difference. Direct copying of
rhythm changes failed its prediction. A time-mirrored change was
inconclusive. A later test of exchanging rhythms also failed.

**One mark for two whales** · note of 29 December 2026 by @egbred with Claude Code, [#5019](https://github.com/DenisSergeevitch/whales2human/pull/5019). S01 gives some marks to two whales at once, mostly for two clicks that came close together ([list and scenarios](../../experiments/shared-click/README.md)). Without those codas direct copying goes from failed to inconclusive and the mirrored change from inconclusive to failed. The main question stays inconclusive, except in 3 of 20 draws with two clicks a little apart.

[Original plan](../../experiments/reciprocity-plan.md) ·
[Analysis](../../experiments/reciprocity.py) ·
[Follow-up plan](../../experiments/exchange-plan.md) ·
[Exchange and reversal checks](../../experiments/rhythm_exchange.py)

## What changes when the count stays the same?

In [#298](https://github.com/DenisSergeevitch/whales2human/pull/298),
repeating the focal voice's last click count beat adding the preceding
voice's count. But four codas with five clicks each can sound quite
different. One such sequence, S01 rows 1716–1719, motivated this test.
We had already seen that example and screened the data for timing
and counts. The first local plan (`a2728d3`) preceded scoring. We
specified the exchange check (`0c40179`) after inspecting all three
original results. The [first public copy](https://github.com/eugeneasib/whales2human/blob/bc9d06dd3506a55d773abbacb1d5997a87e871c8/experiments/reciprocity-plan.md) of the plan follows the local analysis.

Related studies tested [opening adjustment](https://github.com/DenisSergeevitch/whales2human/pull/8),
[a masked coda](https://github.com/DenisSergeevitch/whales2human/pull/114),
[type changes](https://github.com/DenisSergeevitch/whales2human/pull/135),
[who enters next](https://github.com/DenisSergeevitch/whales2human/pull/230)
and [one rhythm coordinate](https://github.com/DenisSergeevitch/whales2human/pull/271).
Here we compare all three interior click positions.

## Four codas, two changes

In onset order **D, P, A, B**, one local role changes from D to A
and the presumed tag wearer changes from P to B. We place each coda's
first click at zero and its fifth at one. Its rhythm is the vector
of the other three positions. Distance `d` is the mean absolute
difference between corresponding positions. This removes overall tempo.

- `u = d(D,P) − d(A,P)` measures how much closer A came to P.
- `v = d(P,A) − d(B,A)` measures how much closer B came to A.

Positive means approach and negative means retreat. The primary score
gives one point for matching signs, zero for opposite signs and half
for a tie within 10⁻¹². A 50% baseline would ignore the shared middle
distance entering with opposite signs.

We also compared the vectors `x = A − D` and `y = B − P`. Direct
copying predicts a positive cosine between x and y. Mirroring predicts
a positive cosine between `−reverse(x)` and y because reflecting one
rhythm in time maps its positions to `1 − reverse(t)`. A zero vector
scores zero. These questions differ from whether distances shrink.

**Two examples show why.** On 26 March 2015, rows 1716–1719, the three
distances fell from 0.1820 to 0.0328 and then rose to 0.0379. The
first role approached and the second retreated. The direct cosine was
−0.890 and the mirrored cosine +0.971. On 2 March, rows 177, 179, 180
and 181, the distances were 0.0622, 0.0096 and 0.0427. Again an approach
preceded a retreat, yet the direct cosine was +0.998 and the mirrored
cosine −0.932. Both changes can point almost exactly the same way while
the second takes the rhythms farther apart. The second example had
no overlap. We chose it after scoring by maximizing the smaller absolute
distance change among discordant turns. CSV headers count as row one.

## Which turns could be compared?

Within each full REC, B had to be role 1. P was its most recent prior
coda. A was the immediately preceding onset, from another role. Both
had to start within ten seconds of B and finish before it. D was the
latest prior coda of A's role, starting within 30 seconds before A and
ending before A. All four starts had to be unique. Earlier codas could
overlap. We never skipped a failed predecessor.

One recorder on each of seven [S01](../../SOURCES.md#s01-dominica-dialogues) development dates yielded 966 focal
marks. The first failed checks excluded 45 disputed B credits, 363
without a preceding other role, 28 without usable P, five tied starts,
261 timing failures, 26 without usable D, 14 out of order and 99 without
four five-click codas. The credit check flags equal counts with all gaps
differing by less than 2 ms on another tag's role 1 that day.

Of **125 qualifying quadruples**, 65 had matching signs. Thirteen were
alone in their recording and A-role group. The comparison used **112
quadruples in 21 groups across 19 segments and five dates**. No eligible
quadruple survived on the separate [S19A](../../SOURCES.md#s19a-retagged-deployment) sw103a recording of 12 April 2016.
We condition retrospectively on B having five clicks and passing the
credit check. We cannot predict whether B will start.

## Comparison with locally shifted pairings

Within each group we rotated intact D→A transitions against intact P→B
transitions in B-onset order. Each group received an independent uniform
cyclic offset, including zero. We recomputed all distances at each offset.
This preserves each role's own changes. Local drift, shared activity,
misassigned callers and annotation gaps can still affect the comparison.

After 59 approaches, 25 approaches and 34 retreats followed. After
53 retreats, 22 approaches and 31 retreats followed. No ties occurred.
The pooled concordance was **50.00% (56/112) against 48.30%** under rotation.
With equal date weights the excess was **+3.09 percentage points**,
below the planned five. Double approaches contributed +2.49 points and
double retreats +0.59 (rounded separately). Excluding zero offsets gave
a 45.32% reference. The mean changes u and v were +0.00129 and +0.00043
of normalized duration. Conditional on the first step, pooled concordance
was 42.37% after approach and 58.49% after retreat.

*Added 1 January 2027 by @sergey-nechaev ([#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)):* with [each conversation of 2 March 2015 a recording of its own](../../experiments/conversation-borders/README.md) double approaches give +3.23 points and double retreats −0.53, together +2.69 in place of +3.09. That is below the planned five as before. An approach follows an approach 44.30% of the time against 43.35% under rotation, so this rate is above its reference too. The main question stays open.

The exact inclusive upper tail over 14,676,708,556,800 combinations
of offsets was 0.2626, or 0.7877 after Bonferroni correction for three
planned comparisons. We combined integer score distributions by
convolution. For the two cosine scores we used the same 99,999 simulated
rotations (seed 20261220). These tails describe the rotation reference.
The number of independently recorded encounters is far smaller.

Direct cosine averaged −0.0161 against +0.0049, failing the positive
prediction. Mirrored cosine averaged +0.0553 against −0.0146. Their
respective upper tails were 0.55911 and 0.21606, adjusted to 1 and
0.64818. The direct-minus-mirrored difference was −0.0714.

Rebuilding groups gave concordance excesses of +5.58 points for strict
nonoverlap (26 turns), +3.52 with both P and A finished at least 100 ms
before B (109), +4.42 without the motivating segment (96) and +3.11
without the largest segment (90). Leaving out 19 March, the smallest
sample at five turns, changed the
excess to −2.14 points and the mirrored excess to −0.0072. With both
absolute distance changes above 0.005, pooled concordance was 17/33
against 46.23% under rotations, counting qualifying turns afresh.

### What drives the contrast?

For each cell we first average its share across dates, then divide by
the share of the corresponding initial direction. In that weighting,
an approach followed an approach 44.21% of the time against 44.27%
under rotation. Retreat followed retreat 54.64% of the time against
47.04%. The latter gap stayed positive on omitting each contributing
date (+4.91 to +11.05 points), but reversed under strict nonoverlap
(21.62% against 24.08%, only 11 initial retreats and four repeats).
This breakdown is descriptive. Shifts also change the proportion of
first steps that approach. Joint and conditional rates are different
quantities and cannot be substituted for the planned overall score.

## Can the roles trade rhythms?

The exploratory exchange rule requires both `d(A,P) < d(A,D)` and
`d(B,D) < d(B,P)`. The first held 21 times, the second 19 times and
both just **five times**. Rows 177, 179, 180 and 181 met only the first.
Daily hits were 0/10 on 24 April 2014, then 2/40, 0/5, 0/40 and 3/17
on 2, 19, 26 and 31 March 2015. The equal-date rate was 4.53% against
5.07% (pooled 4.46% against 5.39%). The exact upper tail was 0.5215,
adjusted to 1 across four comparisons. The exchange excess remained
negative under all four timing or segment checks and turned positive
only on excluding 2 or 19 March in the day deletions.

**An algebraic limit matters for interpretation.** Reorder the same
codas from `(D,P,A,B)` to `(B,A,P,D)`, leaving each coda intact. Then
`(u′,v′) = (−v,−u)` and `(x′,y′) = (−y,−x)`. Concordance and both
cosines are unchanged. We verified this on all 984 individual pairings
across the local offsets. The exchange classification changed on four observed
turns but still gave five hits. Reordering cannot establish which whale
heard or influenced the other. That requires independently identified
sources, verified arrival times and new encounters.

## What evidence could settle the question?

On new dates with independently assigned callers, synchronized recordings
and known coverage, use only completed nonoverlapping turns where A could
have reached the focal whale before B. At B onset compare forecasts of
a decrease in distance to A with and without the first direction, holding
the current distance, the focal history, activity and lag fixed. Keep
the count restriction explicit and test entire unseen encounters.
The comparison needs calibration against rotated controls. The symmetric
scores alone cannot establish influence. This new test remains open.

## Replay

Use [Sharma et al. (2024)](https://doi.org/10.1038/s41467-024-47221-8),
Project CETI and DSWP [S01](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv)
and [Assayag et al. (2026)](https://doi.org/10.1080/09524622.2026.2684665)
and DSWP [S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
Only sw103a enters from S19A. With Python 3.12 and NumPy 2.3.5, follow the
[input instructions](../../experiments/README.md#rhythm-reciprocity)
to set `D` and obtain both tables. Use fresh private outputs.

```sh
python3 -IB experiments/test_reciprocity.py
python3 -IB experiments/test_rhythm_exchange.py
python3 -IB experiments/reciprocity.py "$D/S01/sperm-whale-dialogues.csv" "$D/S19A/retagged.csv" --out "$D/turns-run"
python3 -IB experiments/rhythm_exchange.py "$D/S01/sperm-whale-dialogues.csv" > "$D/exchange.json"
```

Expect eight unit tests. Independent implementations agreed on the
selection, scores and reference ranks. The separate implementation
used exact fractional positions and recomputed every local offset. The primary audit included
6,758 exact checks and 15,264 numerical comparisons. The exchange audit
added 236 numerical comparisons. Keep all outputs private.
