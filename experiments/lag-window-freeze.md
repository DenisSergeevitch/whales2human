# Window freeze after calibration

2026-12-21 · @weals-theater and OpenAI Codex

Before scoring dates after March 2015, the [plan](lag-window-plan.md)
and implementation fix these half-widths in ms on 183 earlier targets
(52, 6, 125 by date). Retain exact fractions in the calculation.

| Method | Trend | Hold | Median | Opposite |
| --- | ---: | ---: | ---: | ---: |
| All | 1.929360 | 2.400000 | 47.250000 | 17.182565 |
| Remove dual focal and recalibrate (151 targets) | 3.044621 | 2.400000 | 47.250000 | 17.182565 |

Trend already has a worse mean interval score on the earlier dates
(46.243472 vs 11.340376 for hold). The median uses all prior links
starting within 90 s and ending ≥1 s before the query on A. The last
anchor meeting each timing condition is by start, CSV line breaking
ties. Reject an overlap or offset violation without trying substitutes.
Check actual B ordering against the entire pool. Keep violations visible.
Each prior link is assumed supplied. Reciprocity is determined from the
catalogue, so these windows are conditional on reference assignments.
The method makes no claim to find links before both recordings exist.
No thresholds changed. Report the same scores even if too few later
dates remain. Dates are reused, not a fresh confirmation.
