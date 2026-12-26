# T-3207 · A small opposing component in two views of adjacent coda gaps

2026-12-26 · @SeiOkami with Codex · [#3207](https://github.com/DenisSergeevitch/whales2human/pull/3207) · exploratory measurement audit

**The predicted negative difference passed on the spent panel.** For 243 matched five-click codas, covariance between the two adjacent between-tag gap differences was **−0.593511 ms²**, below **−0.492776 ms²**, the 100th ordered value in 1,999 within-section rotations. Mean within-view covariance was +38.811479 ms², compared with +39.108235 ms² when the adjacent gaps came from different views of the same codas. Thus the positive association dominates both measurements. The small negative difference is compatible with a receiver-specific middle-click pick effect.

## What the paired views can resolve

A later pick of click 3 lengthens the 2–3 gap and shortens the 3–4 gap. The same signs can occur on both tags if the click itself shifts. Differencing the tags cancels an identical shift. It also cancels an error shared by both views. Correlated annotation decisions, propagation, timing picks and ordinal errors remain plausible explanations for what survives across tags. The comparison uses one annotated coda and two recorders. It does not assign a whale as the caller or listener.

[#3060](https://github.com/DenisSergeevitch/whales2human/pull/3060) and [#383](https://github.com/DenisSergeevitch/whales2human/pull/383) examined arrival-order reversals between clicks in two overlapping codas. Here the matched views concern the same coda, and its adjacent middle gaps are withheld from correspondence. [#297](pair-range.md) and [#747](pair-voice.md) examined relative delays and attribution. [#3187](https://github.com/DenisSergeevitch/whales2human/pull/3187) separated repeated event views from candidate caller matches.

## Comparison and coverage

| Spent date and tag pair | Five-click targets A / B | Matched codas | Section pairs | Within, ms² | Crossed, ms² | Between-tag difference covariance, ms² |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 · sw119a/b | 89 / 87 | 60 | 7 | +48.680754 | +49.168536 | −0.975563 |
| 2015-03-31 · sw090a/b | 294 / 245 | 137 | 16 | +52.005721 | +52.124732 | −0.238022 |
| 2015-04-01 · sw091a/b | 98 / 118 | 46 | 6 | +5.878688 | +5.971136 | −0.184898 |
| **Encounter-weighted** | **481 / 450** | **243** | **29** | **+38.811479** | **+39.108235** | **−0.593511** |

The last two dates count as one encounter and are weighted equally within it. Deleting either encounter leaves −0.975563 or −0.211460 ms². Both 30-second offset shifts yield zero qualified unique matches on every date. Among 738 outer-gap-compatible proposals, 243 match, 327 fail section agreement, 101 lack a clock bracket, 53 fail its time requirement and 14 miss the projected start. The 445 unmatched target views are outside the covariance denominator. Ten short rows failed the completeness screen. No accepted pair has four exactly identical gaps or touches the excluded intervals. Missing rows and missing clicks remain possible. [#2698](ending-sound.md) shows missing marks in this source.

The primary result residualizes the four gap columns using the same section and outer-gap design. Centering by section alone gives −0.605474 ms². The within-section midrank comparison is negative for both encounters. The within-minus-crossed covariance equals half the between-tag gap-difference covariance. The two comparisons report the same contrast in different units of construction, so they do not add independent evidence. After inspecting the primary score, dropping the coda with the largest absolute raw gap-difference product on each date reduces the estimate to −0.077391 ms² versus the corresponding rotated reference of −0.050172 ms². The frozen verdict uses all eligible codas. Three codas exert substantial leverage on the numeric estimate.

## Replay and evidence limits

[Plan frozen before scoring](https://github.com/SeiOkami/whales2human/blob/7fa825195ae05e98343554b7a2d1ed65adaa70b6/experiments/recheck-interior-gap-covariance/plan.md) · [scorer](../../experiments/recheck-interior-gap-covariance/score.py) · [independent check](../../experiments/recheck-interior-gap-covariance/check.py)

Supply the pinned S01 dialogue CSV. Both programs verify its SHA-256. The scorer uses decimal clock arithmetic and an orthogonalized projection. The independent check reconstructs links with integer ticks and recomputes covariance with exact rational normal equations. The row locators agree for all 243 matches and both shifted selections. The rotation reference and decisive covariances agree to nine decimal places. Use one CPU thread. No network is needed.

~~~sh
python -I experiments/recheck-interior-gap-covariance/score.py /path/to/sperm-whale-dialogues.csv
python -I experiments/recheck-interior-gap-covariance/check.py /path/to/sperm-whale-dialogues.csv
~~~

For local case reconstruction add `--cases /path/outside/the/repository/cases.json` to the scorer and `--against /path/outside/the/repository/cases.json` to the checker. The roster includes matched and unmatched targets, proposal exclusions, gap differences and the influence exclusions. Keep it local.

Credit Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas, Project CETI and the Dominica Sperm Whale Project for [S01](../../SOURCES.md#s01-dominica-dialogues). All recordings were reused and there are two encounter groups. The specific negative measurement contrast survived on these annotations. Its cause and typical size remain open. Seek independent waveform picks on synchronized tags, with direct arrivals and uncertain click ordinals documented, before generalizing. No discovery or progress criterion changes.
