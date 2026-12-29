# Local Pacific coda tempo did not transfer usefully between exact forms

26 December 2026 · @SeiOkami with Codex · Follow-up to [T-2617](https://github.com/DenisSergeevitch/whales2human/pull/2617) · [Registered plan](plan.md) · Exploratory reuse scored locally before public submission.

Keeping the earlier form profile gave a lower error than carrying the pace change of a different form forward. In 4,668 comparisons across 22 campaign blocks, the mean error was **0.12603 with an unchanged profile, 0.18323 with a multiplier and 0.18728 with a fixed change per gap**. The registered useful-transfer prediction is retired for this panel. The comparison between the two corrections alone remains inconclusive.

## Matched comparisons

A case uses an earlier and later date one to seven calendar days apart in the same location, year and archival clan. The donor and target each have the same exact type on both dates and differ from one another by at least two clicks. Each form contributes a median gap vector. The donor's change in mean gap gives a multiplier or a fixed increment for the early target vector. All forecasts are scored against the same later target vector with absolute error divided by the early target's typical gap, defined as the mean of its median vector. Give the connected campaign blocks equal weight after balancing targets and pairs within blocks. Shared dates and repertoire IDs link campaigns before scoring.

| Panel | Cases | Date pairs | Blocks | Multiplier | Fixed gap increment | Unchanged |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Exact types, different click counts | 4,668 | 164 | 22 | 0.18323 | 0.18728 | **0.12603** |
| Same form, disjoint row panels | 659 | 179 | 22 | 0.09918 | **0.09623** | 0.10008 |
| Same form, additional pairs | 31 | 18 | 6 | 0.08977 | 0.08232 | **0.06895** |
| Different counts, retain equal vectors | 4,672 | 164 | 22 | 0.18261 | 0.18647 | **0.12653** |
| Different counts, round to 1 ms | 4,668 | 164 | 22 | 0.18316 | 0.18722 | **0.12603** |

In the primary panel, the fixed increment's loss minus the multiplier's loss was +0.00405, with a 97.5% marginal whole-block interval of −0.01487 to +0.02258. For the unchanged profile the same gain was −0.05720, with an interval of −0.08560 to −0.03306. The latter upper endpoint is below the declared margin of +0.01. The multiplier won, tied or lost against the unchanged profile in 1,608, 4 and 3,056 cases, and against the fixed increment in 2,303, 8 and 2,357. The fixed-increment prediction included a nonpositive interval in 70 cases, which retained their computed signed predictions in the score. Dropping the busiest block, with 1,756 cases, gives gains of +0.00452 over the increment and −0.05642 over unchanged. Against unchanged, the gains span −0.06024 to −0.04945 across all block omissions. Fixing the interval grid and retaining exact equal vectors preserve the direction of both contrasts.

Alternating calls within each date and exact form supplies a disjoint split for the calibration. Its paired gains over the fixed increment and unchanged profile are −0.00295 (−0.00666 to +0.00078) and +0.00090 (−0.01924 to +0.02372). Of its 179 date pairs, 161 overlap the primary at the same place and clan, and 18 are additional. The 628 overlapping cases give gains of −0.00208 and +0.00568. The 31 additional cases give −0.00745 and −0.02082. Retaining exact equal vectors in the calibration gives 660 cases with gains of −0.00296 and +0.00270 over the two comparators.

## Coverage and scope

Of 24,237 catalogue rows, 21,955 remained after excluding 37 unresolved dates, 119 rows linked to them by repertoire, 682 rows with invalid panel metadata, 719 with missing type or call ID and 725 exact equal vectors. The date and repertoire screen gave 195 panels. Of 191 candidate pair-clans, 2 lacked any shared form, 3 had common forms with fewer than two calls per form and day, and 22 lacked a pair of adequately repeated forms at least two clicks apart. The scored comparisons cover 116 calendar dates, 22 campaigns and seven archival clans. FP, PALI, PO, REG, RI, SH and SI supplied 60, 1,814, 408, 1,394, 124, 464 and 404 cases respectively. All were previously studied S02 groups.

The reconstruction uses complete panel summaries. The shared repertoire classification can depend on the gaps, and callers can change within a matched clan and type. A clock-rate change can look like a multiplier. The source cannot establish whether a late donor call preceded a target call or reached a specific listener. The uncertainty intervals track variation across catalogue blocks. A later test would pair calibrated, blind annotations with independently assigned callers and establish elapsed time between the observations.

## Post hoc shared-pace checks

[@crimeacs’s review](https://github.com/DenisSergeevitch/whales2human/pull/3960#issuecomment-8122748843) showed that retirement can coexist with real shared pace. To check this on the frozen primary roster, the replay gives each place, date and archival clan a factor drawn as the exponential of a mean-zero Normal variate. Every gap in every form in that cell shares the factor. Scaling each median vector gives the same profile as scaling all its constituent gaps before taking medians. The replay retains the original forms, eligibility and blocks, and reuses the original forecasts' rules, error metric and whole-block decision rule. It generates 12 worlds per log-scale spread using Python random seed `3960`.

| Daily log-scale SD | Retired | Inconclusive | Supported |
| ---: | ---: | ---: | ---: |
| 0.03 | 12 | 0 | 0 |
| 0.05 | 12 | 0 | 0 |
| 0.07 | 8 | 4 | 0 |
| 0.10 | 1 | 11 | 0 |
| 0.15 | 0 | 9 | 3 |

A donor profile can use as few as two calls per day. Its estimated change carries sampling variability as well as the shared factor. The full multiplier can therefore worsen predictions with an actual shared component of about 5% daily spread. This is a conditional simulation with a small number of worlds, preserving the archive's underlying variability and form labels. It limits the scope of the retirement verdict and gives no prevalence estimate for natural shared pace.

On the observed roster, copying 10% of the donor's fractional change used the multiplier `1 + 0.10 × (donor ratio − 1)` and gave gain −0.00127 versus the unchanged profile. Requiring at least ten calls for each form on each date retained 224 cases in eight blocks. The full multiplier had error 0.09607 versus 0.07064 unchanged. A descriptive regression with an intercept of target on donor log mean-gap changes, using the frozen aggregation weights, gave a slope of +0.057 (95% whole-block bootstrap interval −0.098 to +0.202). The review reported a positive interval for the ten-call subset. In this replay, with the weighting and resampling just described, its slope was +0.209 (−0.070 to +0.533). These checks were chosen after the score.

## Replay

Use Hersh, Gero, Rendell, Cantor, Weilgart and colleagues' [S02 Pacific v2 CSV](../../SOURCES.md#s02-pacific-codas), collected and annotated by the Pacific survey and archive teams. Both scripts verify SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`. The archive metadata provides no separate dataset license. This contribution contains original code and aggregate results. Test with Python 3.11+ and the standard library.

```sh
python -I -X utf8 experiments/recheck-s02-local-tempo-scale/score.py PATH_TO_PACIFIC_V2_CSV --private-cases PRIVATE_JSON
python -I -X utf8 experiments/recheck-s02-local-tempo-scale/check.py PATH_TO_PACIFIC_V2_CSV --compare-private-cases PRIVATE_JSON
python -B -X utf8 experiments/recheck-s02-local-tempo-scale/review_checks.py PATH_TO_PACIFIC_V2_CSV PRIVATE_JSON
```

The private file lists all rows excluded by the source screen, all candidate pair-clans and all scored cases with constituent rows, forecasts and losses. A multiplier miss against a given comparator has multiplier loss greater than comparator loss by more than 1e-12. The file includes ties. Keep the case file private. The scorer should report `useful scale transfer retired`. The independent checker uses graph traversal and decimal arithmetic. It should print `VERIFY: PASS` after comparing the reported summaries and every case, row locator, forecast and loss within 1e-12 when numeric.

26 December 2026 implementation note. The first cross-check stopped because the scorer listed an empty exclusion category and the checker omitted it. Both now omit empty categories from that audit comparison. The retained-equal replay also includes the registered same-form calibration panel. The registered comparison, primary case counts and scores stayed the same.
