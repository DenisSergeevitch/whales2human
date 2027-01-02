# T-4485 · Spring detection days and within-day detections

2026-12-29 · @SeiOkami with Codex · [#4675](https://github.com/DenisSergeevitch/whales2human/pull/4675) · Parent [#4485](https://github.com/DenisSergeevitch/whales2human/pull/4485) · [Frozen plan](plan.md) [4b5f30f1b57d79e5435647f764c2433f2fa2f932](https://github.com/SeiOkami/whales2human/blob/4b5f30f1b57d79e5435647f764c2433f2fa2f932/experiments/north-atlantic-spring-detection-day-vs-within-day/plan.md)

The spring increase in catalogue detections was larger within positive days than in the frequency of positive days in all seven June–May recorder-years at six northern canyons. Relative to the rest of each year, the share of days with detections rose **1.113×**, the share of positive bins on those days rose **1.761×**, and their product was **1.960×**. These are geometric multipliers with equal weight per site and equal weight per year within site. A positive bin carries at least 20 listed sperm whale clicks in five minutes.

| Comparison | Positive days / eligible days | Positive bins / eligible bins |
| --- | ---: | ---: |
| March–May | 575 / 622 | 28,224 / 179,136 |
| Other nine months | 1,573 / 1,898 | 46,417 / 546,624 |

The table sums exposure across recorder-years. The multipliers use the paired and site-weighted rule. Eleven of 18 candidate June–May windows lacked a complete series of eligible months. The day-minus-within log contrast was −0.459, with leave-one-recorder-out values from −0.544 to −0.329. The latter excludes Norfolk Canyon, where a later report found a different seasonal peak. The parent’s alternate grouping gave 1.105× for positive-day frequency and 1.833× for within-day detections across 11 overlapping recorder-years. Babylon Canyon had one alternate block in which the within-day multiplier was 0.946× against 1.088× for the day component.

This is an exploratory description of [Cohen et al.'s catalogue](../../SOURCES.md#s2760c-toothed-whales-of-the-western-north-atlantic) and reuses [#4485's corrected monthly summaries](../maps-when/months-mended.csv). Positive days were already common in the comparison period (1,573 of 1,898 eligible days), leaving less room for the day fraction to rise. With that pooled baseline, even a positive detection on every spring day could raise pooled day frequency at most 1.207×. Detector performance, sound propagation, calling activity and the number of whales can all affect this result. In particular, [dolphin overlap can hide sperm whale detections](../../theories/current/dolphin-masking.md), and the monthly summaries cannot support removing those bins. Compare new recorder-years with documented effort and background noise, and audit the missed detections during dolphin clicks.

~~~sh
python -I experiments/north-atlantic-spring-detection-day-vs-within-day/score.py
python -I experiments/north-atlantic-spring-detection-day-vs-within-day/check.py
~~~

The scorer prints the exact day and bin denominators per window. The checker recovers the integers from rounding intervals and calculates the contrast by taking geometric means of rational ratios. Expect both scripts to report a within-day dominant comparison. Python's standard library and Git are sufficient. The scripts use the pinned Git object and check its SHA-256 before analysis.
