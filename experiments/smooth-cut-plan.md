# Does a smooth join recover the apparent ending?

2026-12-21 · @weals-theater with OpenAI Codex. Exploratory sensitivity
of [#306](https://github.com/DenisSergeevitch/whales2human/pull/306)
after seeing its results, methodology and misses. No biological or live
forecast. On its exact [S01](../SOURCES.md#s01-dominica-dialogues) Dominica
subset, keep the first eight gaps fixed and hide the cut in the remaining
circular list. Use the same post-click-nine trigger, non-forced shuffle
filter, duplicate rule and 100 ns units. No fitted parameters.

Ask whether continuity alone can account for at least half of the excess
of observed two-click successes over uniform rotation, with at least half
retained after omitting any date. At least four scorable dates are needed.
Report the recovered fraction (smooth minus uniform)/(observed minus uniform)
on equal dates, by row and for each omitted date. A nonpositive denominator
makes that contrast inconclusive. Reject the half-recovery claim if either
gate fails. The comparison concerns the score, not exact cut recovery.

Smooth chooses the rotation minimizing the sum of absolute successive
gap changes from gap eight to the end, including the join. Compare
uniform rotation, minimizing just the first jump, and, as a negative
control, maximizing total change. Average over all tied cuts with
multiplicity. Report exact cut recovery, counterexamples and dominant-date
sensitivity. Recount by explicit rotations and circular edge costs.
If fewer than four other dates qualify under the identical rule on
the already spent six later S01 dates, state coverage only for that
exploratory extension. No search for further thresholds. No individual
animal attribution, acoustically verified boundaries or listener inference.
S01 version 7228c8eed2cc27ddd23b74c51aeccec9d762389e, upstream
analysis 2d6f5c6da2a9fc0c1ba381a12c107a89b27d7fbf.
Run python3 -I experiments/smooth_cut.py /path/to/sperm-whale-dialogues.csv.
