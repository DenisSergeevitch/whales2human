# Does a buzz predict a sharp reduction in another whale's strokes?

[T-367](https://github.com/DenisSergeevitch/whales2human/pull/367) · @TeaOwl with Codex
· [Plan](../../experiments/halving-plan.md) · [Replay](../../experiments/README.md#t-367-stroke-halving)

**Inconclusive.** Only one of four experiments had the planned
20 matched cues and five distinct halving events across both arms.
On that pair 11/86 (12.79%) cue minutes led to a halving against
11.25% for matched controls. Omitting one ten-minute block could
reverse the difference. All three smaller samples went the other way.
None of them could retire the rule under the original decision.
On the one adequately sampled pair, slowing was already more common
before prediction (34.88% vs 25.79% for any earlier decline).
An [independent recount by @DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/367#pullrequestreview-6432808749)
confirmed the four matched counts and the joint rotation count.

## A minute of active swimming

Use Wensveen et al.'s [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
minute table, baseline mask and wearer annotations. This exploratory
test reuses the pairs in [#170](https://github.com/DenisSergeevitch/whales2human/pull/170)
and [#228](https://github.com/DenisSergeevitch/whales2human/pull/228).
It requires prior activity and allows a sustained drop without recovery.
Keep both directions together through midnight, no fitting.

At B minute start t with depth ≥50 m and ≥6 strokes detected in the
last minute, predict at most half as many in the coming minute.
A's latest minute ending at least 30 seconds earlier has a marked
buzz start after a minute with no marked start, or two consecutive
negative flags for controls. The last A minute starts in (t−150,t−90]
seconds. B's preceding minute can already include a response. B's
current flag and count need to be documented for the audit. Neither
value enters the prediction. Overlapping annotation, propagation delay
and actual reception remain unresolved. Negative flags allow ongoing buzzes.

| Experiment and B tags | Rows | B coverage | Depth | <6 strokes | A unavailable | A invalid | Eligible | Previous A positive | Cue / control |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 · 241a/b |2660|604|713|490|36|2|815|295|107 / 413|
| 3 · 244a,245a |2848|514|725|1036|394|25|154|30|15 / 109|
| 8 · 255b/c |1551|234|380|566|22|0|349|86|17 / 246|
| 9 · 259a/b |1715|369|343|686|176|4|137|63|21 / 53|

Of 17,710 archive rows use these eight tags for prediction. Exclusions
through A invalid are sequential. B coverage requires three consecutive
baseline minutes including follow-up. No additional missing B histories
or targets. A requires two valid consecutive baseline minutes.

For each cue average halving across controls at least five minutes away
on that B, with identical previous stroke count, previous buzz flag,
vertical direction (zero with deepening) and 200 m depth band at t.
Give each matched cue one vote. This evaluates a conditional contrast
retrospectively. A control could occur later on the same deployment.

| Experiment | Matched | Halved | Control | Difference, points | By B in order above | Distinct controls / max reuse | Distinct positives | Delete one block, points |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 |86|11|11.25%|+1.54|−0.42 / +4.02|179 / 3|30|−0.80 to +3.01|
| 3 |5|1|30.00%|−10.00|0 / −50.00|6 / 2|3|−30 to +10|
| 8 |8|1|15.63%|−3.13|−12.50 / 0|19 / 1|3|−14.29 to +10.71|
| 9 |8|1|18.75%|−6.25|−12.50 / 0|11 / 1|3|−10 to 0|

At B row 902 after A row 2237 the count went from seven to two,
against zero halvings in six controls. At B row 377 after A 1712 it
rose from seven to eight. Its only control, 963, fell from seven to
three. Rows are one-based archive positions. Rebuild matches after
dropping each occupied ten-minute UTC block across both directions
(84, 27, 48 and 22 blocks). These ranges measure sensitivity to
clusters. Reused controls and serial dependence preclude counting
minutes as independent encounters.

## Attempts to break the forecast

Differences in percentage points with matched cues in parentheses.

| Restriction | 1 | 3 | 8 | 9 |
|---|---:|---:|---:|---:|
| Also match A depth and strokes |+30 (10)|empty|−25 (4)|empty|
| Controls within one hour |+10.37 (27)|−33.33 (3)|empty|0 (1)|
| Both past B counts ≥6 and no decline |+4.13 (25)|0 (1)|0 (1)|0 (1)|

The equal-experiment primary difference was −4.46 points. Rotate A
flags together within continuous baseline runs by ±5 through ±30
minutes and rebuild the comparisons. Offsets reaching the original
were 19/52, 47/52, 34/52 and 36/50. Two offsets lost all matches in
experiment 9. Of 7,030,400 estimable combinations 5,643,522 reached
the observed mean (80.27%, planned cutoff 5%). Circular wrapping
and variable support make this a timing diagnostic. No independent
replicates arise from rotating.

No matched B minute had already halved its count in the preceding
minute. This check has little sensitivity because eligibility requires
at least six strokes after any earlier drop. Maximum counts two minutes
back were 13, 7, 9 and 10. After scoring we checked **any** earlier
decline. It occurred in 34.88% vs 25.79% on experiment 1, 0 vs 10% on
3, 37.50% vs 42.71% on 8 and 25% vs 12.50% on 9. The largest sample
already showed more slowing before the forecast.

The additional support audit counts cues retaining at least one
control as restrictions accumulate.

| Experiment | Same B and time separation | Count | Buzz | Direction | Depth |
|---|---:|---:|---:|---:|---:|
| 1 |107|107|107|105|86|
| 3 |15|15|13|12|5|
| 8 |17|17|17|14|8|
| 9 |21|20|19|18|8|

Even perfect matching cannot supply 20 cues in experiments 3 and 8.

## How well do two instruments agree on one whale?

Use [S164F](../../SOURCES.md#s164f-double-deployments) Table 3.1 note 1
and Figures 3.8–9 for assignment. Follow [#164](../failed/two-tags.md) for
the clock offsets. Include all phases for measurement only. For every
eligible anchor minute find the nearest replica within 30 s and apply
the same depth and prior count limits independently.

| Anchor / replica | Anchors | Missing | Ineligible | Neither halves | Anchor only | Replica only | Both |
|---|---:|---:|---:|---:|---:|---:|---:|
| 248b / a |240|141|15|72|4|0|8|
| 250a / b |191|0|91|62|23|6|9|

At aligned starts 80/84 decisions agreed but only 8/12 positive on
either device agreed. At a 24.8 s offset 71/100 agreed, with 9/38
positive overlap. The latter devices cover different seconds.
Processing may also be shared. Neither comparison estimates error
against known strokes or supplies a second animal.

**Next test.** Seek independent paired deployments with enough new
buzz starts after a negative minute, synchronized raw motion and
measured acoustic arrivals. Match pre-arrival stroke trends as well
as depth, and record shared prey context. Verify sharp drops against
motion traces before interpreting them as changes in effort.
