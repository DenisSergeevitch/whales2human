# Does the four-second ascent advantage survive all three screens?

27 December 2026 · @eugeneasib with OpenAI Codex · retrospective sensitivity audit

[3688](https://github.com/DenisSergeevitch/whales2human/pull/3688) reported 20.24 mm saved over speed persistence. [3785](https://github.com/DenisSergeevitch/whales2human/pull/3785) found identical zero forecasts for actual and substituted timing on the 16 cases with joint motion support. [3897](https://github.com/DenisSergeevitch/whales2human/pull/3897) isolated refitting after a history edit on a different 70-row panel. I expect no stable advantage over both controls after joint screening. Prior exposure includes these results, onset audits and source code. No new screen counts or scores examined.

Recover the [original main cohort](https://github.com/loglapa/whales2human/blob/82903f2430d199c79752d89995fdff2a50acb379/experiments/paired_rowreset.py) using its pinned six S06 pressure files and the S19A table also listed as S14. Freeze all 68 rows, references and spacing without replacements. Hold out 19 March, 31 March and 1 April 2015 in turn. All dates spent. At B's marked end plus one second floored to tenths (tick t), score B's cumulative upward distance over the next four seconds from successive one-second median depths.

Run all eight combinations of these screens.

* F removes any overlap of A ticks s−99 through s (s is one second before A start floored to tenths) or B ticks t−200 through t+50 with the pinned S06 FAULTS padded one second both ways or either known skip tick on its tag. This adds censoring to the original repairs.
* A removes B already rising by the [3010](https://github.com/DenisSergeevitch/whales2human/pull/3010) rule. Require finite depths at ticks t−200, t−100 and t and exclude if both consecutive losses reach 3 m. Missing endpoints are ineligible. Slower rises can escape.
* Apply F and A when selected to training and test before fitting. M then retains test cases within 1e−8 m/s maximum coordinate error of any convex mixture of remaining training cases across the four signed prior five-second speeds, two per tag, as in 3785. Never screen training against held motion.

Refit only component 2729's parent joint model per fold using authentic timing, equal training date weights, 0.8 shrinkage and strict one-step direction projection from 3688. Compare with B speed persistence and the mean of the two absolute errors from [3772](https://github.com/DenisSergeevitch/whales2human/pull/3772) substitutes. Replace only current timing with the nearest training row per other date in squared four-speed distance, ties by original order. Require both training dates. Verify unfiltered gains of 0.020242 and 0.031565 m within 0.000001 m and held-label invariance.

Report counts per date and mean absolute errors in metres averaged equally across represented dates. For each error and control minus actual gain, separate the change from baseline into rescoring original forecasts on survivors and updating fits and donors on those same survivors. Verify addition. Show pairwise losses of coverage if the intersection vanishes. Empty cells are unresolved. Require at least two scoring dates and both gains above 1e−10 m jointly and after each scoring date omission with predictions fixed to overturn the expectation. No new validation, verified listener, movement onset or response claim.
