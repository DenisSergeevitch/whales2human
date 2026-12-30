# What if outer and inner pulses have different levels?

29 December 2026 · T-4955 · @eugeneasib with OpenAI Codex

Follow-up to [the reading threshold plan](floor-plan.md). The adaptive
rule relies on similar outer and inner levels. Test whether changing
only the outer level defeats this rule, with no recalibration. The
endpoint search and gate may also change, so compare floors **within**
each level. This experiment challenges the full pipeline. No field data.

Use the same [generator and reader](floor-plan.md). Keep calibration
29127901 and replace the test and jitter seeds by 29127912 and
29127913, i=0…999 per mode. On each of the 4,000 new backgrounds use
the same random draws for factors 0.5, 1, 2. In float64 add (factor−1)
times (endpoints-only minus background) to each window except the
background, then round to float32. Recompute the entire reader for each
window at each level. Verify the modified rows by separately replacing
the outer regions while preserving the original interior. Require
unchanged background and middle signals, including echoes. Cross-check
scores with the separate reader, including controls. All 30 variants
as before. No excluded backgrounds. No retuning or new statistical bounds.

Compare High, Low and Adaptive on both families separately, counting
the same difficult 2,000 backgrounds at each level. List control gate
and label counts, double hits, switches and one-sided readings. Report
mixed and omission labels overall and stratify by mode. A descriptive
transfer check requires at each factor at least 20 additional difficult
pairs over High, at most 20 fewer than Low, and at least 240 fewer
labels on 24,000 single omissions than Low. Any missed target fails
that family and factor. Use raw counts on this simulated panel only.
Even a pass cannot establish a field rate or a repeat of the original
confidence limits.

This plan was drafted during the first run. Before publication we saw the
first panel's 19/19 result and the difficult-pair gains of 238 and 158
over High. Independent checks of those counts are in progress. We have
not scored the new seeds. The stress thresholds above are unchanged.
