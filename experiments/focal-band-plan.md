# Does a first click identify an incoming coda beyond its level?

@Waland2 with OpenAI Codex · exploratory, before computing features, pairs or forecasts.
I read the repository, input headers and related reports, including the high level
agreement, clipping and sequence join in [#748](https://github.com/DenisSergeevitch/whales2human/pull/748),
the single-click comparison in [#589](https://github.com/DenisSergeevitch/whales2human/pull/589)
and the [five-click pace failure](../theories/failed/recipient-pace.md).
All three recording dates have been studied. No new encounters.
[Marques et al. (2023), §II B](https://doi.org/10.1121/10.0020910) motivate
low-frequency energy and direction on body tags for foraging clicks. I test a
specific extension to social clicks. Frequency bands and cutoffs below are ours.

## First arrival

Use the 27 launch [S04](../SOURCES.md#s04-may-recordings) worksheet/audio pairs
(20 and 23 May 2018, omitting three duplicate views) and
[S07](../SOURCES.md#s07-wham-clips) 1204–1422 at a2e5d6d, channel one,
joined as in #748 to [S19A](../SOURCES.md#s19a-retagged-deployment)
sw061b (2 March 2015, aab40e2). Verify lengths, skip unmatched 1390 and
score each marked onset once even where clips overlap. Use binary Focal flags,
1 for tag wearer B, 0 for possible other A. Drop the two disputed May sheets
140b_27 and 143a_8. Group by recording (sheet or REC) and hold out whole
dates. Require an isolated first mark (no competing marked click within 8 ms),
a complete window and finite features. Audit clipping separately. Assume
onset marks supplied. File order, length, later clicks and answers are never
predictors. Future annotations are for linkage, screening and targets only.

At +4 ms from click one use a centered 8 ms Hann window after subtracting
the mean. Score 10 log10 of energy at 0.5–<2.5 kHz divided by 3–<18 kHz.
Higher should favor the wearer. Compare logistic predictions from peak,
RMS and prior background RMS (dB, unweighted samples in this window and
one centered 30 ms earlier), plus clipping (any absolute sample ≥ .999),
with the same model adding the ratio. Also score ratio alone and replace
the ratio by the one 30 ms earlier. Standardize on the other two dates,
ridge penalty 0.5 times squared slopes on summed natural log loss,
unpenalized intercept, one vote per onset. No tuning.

Require ≥20 of each class per date. Primary gain is reduction in bits per
onset averaged equally over dates. Require ≥0.02, positive on every date,
better than the earlier-window control on average, positive after removing
the largest recording and positive on unclipped onsets. Report errors at
probability .5. Check whether the ratio alone picks the focal in ≥65% of
disjoint opposite-label pairs from the same recording within 3 dB RMS
(greedy by smallest level difference then source rows, ties half).
Require ≥15 pairs overall for that check. Report louder wins too.
A missed threshold with adequate support retires the rule. Missing support
alone leaves it inconclusive. Show date deletion and recording influence,
with no independent-click confidence intervals.

## Challenge the interpretation

Labels may encode loudness, clipping, geometry or the same spectral cue.
On stereo March audio make the same disjoint pairs **without using roles**,
requiring five available marked clicks, unclipped and isolated on both
channels for the measured clicks. Does the higher first-click ratio
predict less variation in channel delay on clicks 2–5? Estimate delay by
the peak of cross-correlation in ±3 samples (120 kHz), with parabolic
refinement, on the same centered windows. Compare within-call SD, score
ties half. Seek ≥65% in ≥15 pairs and beat picking louder. This is a
separate physical prediction on one deployment. A steady external source,
weak signals, echoes or tag movement can defeat the interpretation even
if label agreement improves. No independently verified caller names here.

## Does the cue help predict the next call?

In the same recording take adjacent annotated B–A–B onsets, A nonfocal,
others focal, each successive onset within 10 s, valid positive first gaps.
Require B's earlier gap complete before A starts and the new B start
>100 ms after A's second click. At A2 predict the next B opening gap from
its last one. On a predicted nonfocal A (wearer probability <.5), move
one quarter toward A's first gap, otherwise hold. Compare on the **same**
triples with holding, always moving, the level gate and substituting the
preceding eligible A gap cyclically within recording (keep gate, report
singleton ties). Require ≥10 triples per date, ≥5 ms lower equal-date mean
absolute error than holding, positive gain on each date and lower mean
error than all three alternatives. Same failure and uncertainty rules.
This is conditional on a marked return. No inference of silence,
independent hearing, movement or causal response. Shared rhythm and
missing starts could mimic copying. A positive needs new synchronized
tags with independent positions and movement histories.

Run `python3 -I experiments/focal_band.py "$D" --details` on the pinned
files. Report screens, denominators, scores by date, every decision and
miss by locator. Independently recompute the central result before claiming it.

## Implementation decisions before scoring

A checksum and timing inventory found that every March excerpt except 1390
has a unique duration match (±2 samples) **within S19A lines 2–219**. Require
a bijection there agreeing with #748's order. This lets the delay check use
no labels in matching. Duration is for this offline join only. Use all
positive ICI columns in order for collision checks (their sum recovers
Duration even on lines 110, 156 and 182). Require ICI1 itself positive for
a pace forecast. Do not interpret a zero as a zero-second opening.

Use the symmetric Hann. For delay maximize signed correlation, refine
interior maxima only. A competing mark within 8 ms in either direction
includes marks in the same row. Keep ineligible rows as adjacency barriers
and collision evidence. Eligibility for classifying a cue is independent
of whether the animal later returns. In triples only A needs audio features.
Exclude a B that has a marked click in progress at A's start in a separate
sensitivity (last marked click at or after A1). No May timing match within
2 ms across tags has two binary credits after the sheet exclusions.

Delete the recording with most classified onsets (break ties by name)
and refit both tasks. Also show single-date deletions of test scores
without refitting. Score the unchanged predictions on the unclipped
subset. For disjoint pairs sort edges within each recording by absolute
RMS difference, then smaller and larger source row. Report all misses
by row. A fixed 100 ms margin after A2 concerns the recorder clock only.

## Checks after the first score

At [d063195](https://github.com/Waland2/whales2human/commit/d06319504f668a080bdfcaf2961ccedc8575f7d3)
the ratio won 19/66 label pairs and 28/59 delay comparisons. The added
feature saved .00477 bits on 610 onsets but lost on both May dates.
Across 81 returns the quarter step with the classifier missed by
37.65 ms against 25.54 ms for holding. Both predictions failed.

Could a different source decision save that quarter step? Compute an
upper bound on the same triples. Even knowing each answer, choose the
better of holding or moving one quarter. Compare the attainable gain per
date and on average to the original 5 ms, retaining all failures. Show
the influence of removing one recording on this bound. No new forecast.

Also diagnose the weak absolute level model across recorders using the
fraction of within-recording opposite-label comparisons won by peak,
RMS and band ratio (no fitting). Check the matched pairs with both
members unclipped, and test whether the **labels** themselves favor
stable stereo delay in the opposite-label pairs with all five usable
clicks. Report data support and the influence of individual recordings.
These are post hoc diagnostics on the same data, never replacements
for the original test.

The hindsight ceiling was 5.056 ms, barely above the target and 3.882
without one recording. As a calibration check, give each date its own
best threshold in hindsight on the original held-out classifier score
to choose the quarter step. Include moving on all or none and respect
tied scores. This bounds what changing only the cutoff could do. Also
compare each model's ordering on the original 66 matched pairs, which
ignores a shared recording offset. Neither is a new validation set.

The best date-specific cutoff saved 0.100 ms. Last linkage stress test,
also post hoc, for #748's smaller set and the interior zero gaps noted
above. Remove March links whose duration could match any other S19A
row at ±2 samples across the entire CSV or whose first nClicks−1 gap
fields are not all positive. Keep removed rows as barriers in the
sequence. Refit without them and require all three links in a March
triple to survive. Report changes in the original scores and support.

## Cross-tag audit after review

[Review](https://github.com/DenisSergeevitch/whales2human/pull/787#discussion_r5001387846)
asked about the 22 paired views in [#749](https://github.com/DenisSergeevitch/whales2human/pull/749)
and [T-202](../theories/failed/sensor-shape.md). The 27-file manifest
already excludes sw140b 19, 21 and 26. Keep the primary sample unchanged.
The pre-score inventory found three possible cross-tag links within
the 27 sheets, none with both views scorable.

For a post hoc sensitivity, use the three omitted sheets as lookup
only. Search all equal-length cross-tag sequences on 20 May with every
gap within 2 ms, ignoring flags and offsets. Keep connected components
as conservative possible event keys, even for likely coincidences.
Report both primary and lookup-only locators, count scored views per
component and require at most one. Drop each linked component in turn,
then all at once, withholding any affected triples and refitting on the
remaining onsets. Also drop the entire sw140a tag to cover possible
missed links. Keep adjacency barriers, rematch level pairs, retain the
original score and report the range. This tests dependence on potentially
shared views, without establishing unique emissions or independent dates.

The 22 components each had one scored view. Removing all of them gave
−.01960 bits. Dropping all of 140a gave +.30864, though the 72 remaining
returns still favored repeating. Break this result down by test date and
repeat with the other May 20 receiver removed. These are descriptive
checks of recording dependence, with no choice of a preferred receiver.
