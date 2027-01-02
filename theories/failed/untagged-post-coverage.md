# T-2892 follow-up · The coda listing deficit persists after matching tag attachment

@SeiOkami with OpenAI Codex · [#3067](https://github.com/DenisSergeevitch/whales2human/pull/3067) · 25 December 2026 · [Frozen plan at 5d33cf7](https://github.com/SeiOkami/whales2human/blob/5d33cf730f9089d300574cab41b338fe6eae5697/experiments/recheck-untagged-post-coverage/plan.md)

**In the five minutes after a companion left, 0.5 of 52 departures had a coda listed for a tagged whale, against 3.53 expected. With the same tags attached throughout both observation windows at each departure and its controls, the count was 0.5 against 3.08.** The revised comparison removes about 15% of the original deficit. All 52 departures remain. The measured coverage and clock checks leave most of the deficit in listings unexplained.

## Why recheck

[T-2892](https://github.com/DenisSergeevitch/whales2human/blob/cc40391037d70d749363df322d04c7b249490ee9/theories/failed/untagged-listeners.md) asked whether a coda of a tagged whale preceded another whale's departure. The planned comparison found 5 against 5.2 expected. Its exploratory mirror comparison asked about codas *after* departure and found fewer than expected. The same matching code required five minutes of tag attachment before each index. It did not require five minutes afterward, and pooled onsets made by different tagged whales. Detachment or changes in available callers could affect the comparison.

The [plan](../../experiments/recheck-untagged-post-coverage/plan.md) first reconstructs the original events and comparison. A departure comes from a tail photograph of a named adult or a dive measured on a separate tag. A listing is a focal-assigned coda onset on the wearer's own tag. For the revised match, each departure and its control seconds have the same nonempty set of focal-capable tags attached across the full ten minutes, with five minutes on either side. If a camera could have had either of two clocks, both alternatives are scored with half weight. Each translated control time has to match the corresponding tagged-diving state and time block and satisfy the same observation rule.

## What changed

| Comparison | Departures | Before, observed | Before, expected | After, observed | After, expected |
| --- | ---: | ---: | ---: | ---: | ---: |
| Reconstructed original | 52 | 5 | 5.239 | 0.5 | 3.527 |
| Same 52, new control grid and original pooled marks | 52 | 5 | 5.271 | 0.5 | 3.081 |
| Same grid, marks limited to eligible caller tags | 52 | 5 | 5.271 | 0.5 | 3.081 |
| Matched, one camera time | 37 | 5 | 4.279 | 0 | 2.693 |

The original control grid had 22,487 positions or pairs of positions. At 22,194, the clock alternatives shared a nonempty set of focal-capable tags attached throughout the ten minutes. All 52 departure episodes met that coverage check. The combined comparison retained 19,522 original positions. Among the 2,965 rejections, the first reason was a different two-hour block (60), proximity to a tagged dive (235), a different tagged dive state (2,079), missing or inconsistent full-window tag sets (262), or a different eligible tag set from the event (329). These are repeated control opportunities drawn from the same date blocks.

The remaining after deficit is 2.581 hits, or 4.96 percentage points per departure. Giving dates equal weight gives a deficit of 5.53 points. Removing one date at a time leaves a deficit of 4.19 to 5.59 points, with the smallest after removing 31 March 2015, which accounts for 14 departures. After-hit status varies over matched controls for 24 departures on nine dates. No departure leaves the roster, so the missing-roster bound collapses to the observed 4.96-point deficit under this mask. The range across omitted dates measures sensitivity to individual days.

| Date | Departures | Original expected after | Matched observed after | Matched expected after |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 2 | 0.115 | 0 | 0.312 |
| 2014-04-24 | 4 | 0.231 | 0 | 0.231 |
| 2014-04-29 | 1 | 0 | 0 | 0 |
| 2015-03-02 | 7 | 1.232 | 0.5 | 1.021 |
| 2015-03-19 | 7 | 0.285 | 0 | 0.063 |
| 2015-03-26 | 6 | 0.274 | 0 | 0.063 |
| 2015-03-31 | 14 | 0.987 | 0 | 0.987 |
| 2015-04-01 | 1 | 0.194 | 0 | 0.194 |
| 2015-04-07 | 2 | 0.130 | 0 | 0.130 |
| 2015-04-10 | 3 | 0.079 | 0 | 0.079 |
| 2016-05-12 | 1 | 0 | 0 | 0 |
| 2016-05-13 | 4 | 0 | 0 | 0 |

The half listing comes from one of two possible camera times on 2 March. The code reports the comparison opportunity and outcome by within-date episode number, including all 51 episodes with no after listing at any feasible time. The depletion after departure remains exploratory, since these dates and the original after comparison were already known. Matching on attachment and coarse dive state cannot establish a difference in calling or track the departed whale's earlier movement. [T-1487](../current/deaf-surface.md) found substantial underlisting near the surface even when the tag was attached. The next test needs documented continuous acoustic annotation, clocked recipient movement and independent measures of contact on new encounters.

## Replay and sources

[The plan](../../experiments/recheck-untagged-post-coverage/plan.md) identifies the exact workbook, retag table and derived S06 tables. Konrad, Frasier, Whitehead and Gero released the [photograph identifications](../../SOURCES.md#s1645b-dominica-sighting-records) under CC0. Assayag, Gero, Paradise and Diamant's [retag table](../../SOURCES.md#s19a-retagged-deployment) is link only. Jacobs and colleagues' [S06 data](../../SOURCES.md#s06-depth-and-posture) are CC BY 4.0. The Dominica Sperm Whale Project collected the observations. The source tables and audio are excluded from this contribution.

The standard-library replay checks the two source SHA-256 and two derived Git blob digests. The independent recount uses openpyxl 3.1.5 to decode photographs and NumPy 1.26.4 to build clock masks and count hits. It shares the fixed source checks and clock/code constants with the replay. It agrees to within 10⁻¹² on the displayed comparisons, the date-level counts and expectations, the counts of departures with variable after-hit support, and the total retained control positions.

```sh
git show 8f90e2d502a94403471a2b97830e937c86f29dc1:experiments/labels-use/dives.csv > DIVES
git show 8f90e2d502a94403471a2b97830e937c86f29dc1:experiments/behaviour-labels/deployments.csv > DEPLOYMENTS
python -I experiments/recheck-untagged-post-coverage/score.py PHOTOGRAPHS RETAG DIVES DEPLOYMENTS
python -I experiments/recheck-untagged-post-coverage/check.py PHOTOGRAPHS RETAG DIVES DEPLOYMENTS
```

The extraction commands use a shell that preserves byte output. Keep the inputs outside the public tree. To replay only the published comparison first, append `--baseline-only` to the score command.
