# T-260 · When a whale answers quickly, does the other answer back quickly?

**Retire this cue.** Corrected after review: equal-date gain **+0.00054** on seven development dates (positive on 4/7), p = 0.2258 for a shuffled cue and 0.1299 for a rotated one, against the series threshold 0.0024. Six later dates: −0.00003 (3/6).

[@yesetsissenov](https://github.com/yesetsissenov) · [PR #260](https://github.com/DenisSergeevitch/whales2human/pull/260) · [Frozen plan](../../experiments/quick-answer-quick-return-plan.md) · [Replay](../../experiments/README.md#t-260) · Series of 21 tests after [T-240](https://github.com/DenisSergeevitch/whales2human/pull/240)

## The idea

A fast answer could mark an engaged exchange, and engagement could be reciprocated. **Rival:** Both latencies follow the shared tempo of the exchange, which the time since the other voice's last start already measures.

- **Cue.** −ln(seconds from the end of the latest other-role coda to the cue's start). It needs such a coda ending within 10 s before the cue and nothing still in progress at the cue's start.
- **Outcome.** Another local role has an annotated coda start within 2.0 s after the cue ends.
- Full definitions, baseline and decision rule are in the [frozen plan](../../experiments/quick-answer-quick-return-plan.md). The plan and code were committed before any outcome was computed. The code was corrected afterwards, as listed below.

## Corrected after review

The frozen score came first. Review then found errors, and the corrections below were made on 2026-12-22 **after the outcomes were known**. They can withdraw a claim but cannot confirm one. The [frozen report](https://github.com/DenisSergeevitch/whales2human/blob/c1895356a4a1b9a4b9be92da02dd2c91c276c1a9/theories/failed/quick-answer-quick-return.md) and [frozen code](https://github.com/DenisSergeevitch/whales2human/blob/c1895356a4a1b9a4b9be92da02dd2c91c276c1a9/experiments/quick_answer_quick_return.py) stay available.

- **What the outcome means.** S01 is a partial annotation, so an empty window is *no annotated start*, not silence. The outcome and conclusions now say so. The title keeps the original question. The score is a retrospective comparison at annotated coda endings, because a live listener could not know that a coda was complete.
- **Baseline clock.** History (time since the other roles' latest start, recent counts) was measured at the cue's first click. It is now measured at the last click, the stated prediction time.
- **Second control.** Each caller's cue sequence is also rotated within its own recording. This keeps recording, role and serial dependence, which the shuffle breaks. Support now needs both.
- **Power claim withdrawn.** The planted-effect check treated outcomes that share the same later onset as independent and reused one cutoff for every simulated data set. It cannot support a detection rate, so `--power` and its numbers are removed. A failure here does not exclude a modest effect.
- **Missing link.** The frozen plan points to the report on the first test of this series, which was missing from this tree until 22 December. That test is [PR #240](https://github.com/DenisSergeevitch/whales2human/pull/240). Together with the twenty plans it makes the 21 tests behind the threshold of 0.05/21. The plan itself is unchanged.

| Score | Cases | Gain | Dates better | Coefficient | Shuffle p | Rotation p | Later dates | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen, 2026-12-20 | 647 | +0.00222 | 4/7 | −0.5214 | 0.0609 | not run | +0.00114 (3/6) | fail |
| **Corrected, 2026-12-22** | 647 | +0.00054 | 4/7 | −0.4116 | 0.2258 | 0.1299 | −0.00003 (3/6) | fail |
| Corrected, only windows with another mark in the following 10 s | 635 | +0.00057 | 4/7 | −0.4428 | 0.2168 | not run | not run | sensitivity |
| Corrected, baseline knows when the recording's marks began | 647 | +0.00014 | 4/7 | −0.4095 | 0.3437 | not run | not run | sensitivity |

The line for windows followed by another mark keeps only cases where annotation demonstrably resumes within 10 s after the window. It is selected on later marks and still does not document coverage of the window itself.

## Result

Data: [Sharma et al. dialogue table](../../SOURCES.md#s01-dominica-dialogues). Development counts: `{'annotation ends too early': 113, 'calls': 2491, 'cue undefined': 1023, 'eligible': 647, 'other voice already calling': 701, 'short or invalid gaps': 7}`. Later counts: `{'annotation ends too early': 43, 'calls': 592, 'cue undefined': 229, 'eligible': 183, 'other voice already calling': 136, 'short or invalid gaps': 1}`.

| Tag | Date | Cases | Outcome = 1 | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw106a | 2014-04-16 | 33 | 9 | 0.25068 | 0.23642 | +0.01427 |
| sw114b | 2014-04-24 | 12 | 8 | 0.34000 | 0.36408 | −0.02408 |
| sw119a | 2014-04-29 | 15 | 3 | 0.17382 | 0.17669 | −0.00287 |
| sw061b | 2015-03-02 | 382 | 166 | 0.27945 | 0.28177 | −0.00233 |
| sw078a | 2015-03-19 | 49 | 19 | 0.20787 | 0.19749 | +0.01038 |
| sw085a | 2015-03-26 | 96 | 21 | 0.19652 | 0.19378 | +0.00274 |
| sw090a | 2015-03-31 | 60 | 10 | 0.18034 | 0.17465 | +0.00569 |
| sw091b | later | 43 | 17 | 0.31475 | 0.32497 | −0.01021 |
| sw097a | later | 14 | 4 | 0.26440 | 0.27029 | −0.00589 |
| sw100b | later | 58 | 15 | 0.21624 | 0.22570 | −0.00946 |
| sw115b | later | 19 | 5 | 0.24245 | 0.22853 | +0.01392 |
| sw133b | later | 36 | 11 | 0.24708 | 0.23957 | +0.00751 |
| sw134a | later | 13 | 5 | 0.23689 | 0.23297 | +0.00392 |

- **Equal-date gain** +0.00054, positive on 4/7 development dates. Dropping each date gives −0.00174 to +0.00465.
- **Shuffled cue** (1,000 permutations within date and stratum): median −0.00030, 95th percentile +0.00243. p = 0.2258.
- **Rotated cue** (1,000 rotations within recording and caller): median −0.00053, 95th percentile +0.00151. p = 0.1299.
- **Pooled coefficient** −0.4116 (expected positive).
- **Later dates** (reuse check): −0.00003, positive on 3/6. *Post hoc sensitivity checks, added 2026-12-22 in [#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654):* +0.00200, 3/5 without 1 April 2015, and +0.00391, 2/3 with those dates also joined when at most three days apart. Both use calendar gaps only and do not show that 31 March and 1 April are one encounter: the first has codas of units F and U, the second of unit S, with no identified whale in common. Six dates joined by recorded unit (S, J, A): +0.00088, 1/3. Joined by an identified whale in common: +0.00132, 2/4. All three units were also recorded on development dates ([units and whales by date](../../experiments/README.md#1654-s01-later-dates)). The sign depends on the grouping. The verdict comes from the development dates and stays.

**Reading.** The prespecified direction fails, because the fitted association is negative. The reversed association that the frozen score hinted at also fades: the gain drops from +0.00222 to +0.00054, with p = 0.23 (shuffle) and 0.13 (rotation). There is no lead left in either direction.

## Individual cases

Held-out cases where adding the cue changed the loss most, at most one per date. Rows count the header as 1. Negative means a better forecast. Every role is a local label, so which animal called, and whether it heard the cue, is unresolved in all of them.

| Cue | Row | Tag, role, clicks | Cue value | Outcome | Baseline loss | With cue | Change |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| hurt | 354 | sw061b, role 3, 5 | +3.719 | 1 | 0.3840 | 0.8066 | +0.4226 |
| hurt | 3316 | sw114b, role 2, 5 | +1.444 | 1 | 0.3598 | 0.4885 | +0.1287 |
| hurt | 1776 | sw085a, role 1, 5 | −0.023 | 0 | 0.1500 | 0.2195 | +0.0694 |
| helped | 3142 | sw106a, role 2, 4 | +4.777 | 0 | 0.4621 | 0.1768 | −0.2852 |
| helped | 1212 | sw061b, role 2, 5 | +4.084 | 0 | 0.2177 | 0.0310 | −0.1867 |
| helped | 1298 | sw078a, role 2, 5 | +4.126 | 0 | 0.2062 | 0.0575 | −0.1487 |

## Transfer to three new dates

**Descriptive only. The p-values, the verdicts and the power of this transfer are withdrawn.** The gain of the reversed direction is +0.00002, which is 0.01% of baseline error, so there is nothing left to test. Neighbouring windows can contain the same later start, as [#1300](https://github.com/DenisSergeevitch/whales2human/pull/1300) shows for T-255 on these recordings. Both nulls and the planned power draw every case independently, which breaks that link. A valid null would have to generate whole sequences of starts and rebuild the windows. The printed lines are kept below as a record of what was run.

### Corrected replay, 2026-12-22

Same dates and same decision rule, with the corrections above. These outcomes had already been seen, so this can only weaken or withdraw the frozen result. Counts: `{'May files set aside (disputed or alternate view)': 6, 'May files without focal labels': 8, 'annotation ends too early': 28, 'calls': 445, 'cue undefined': 181, 'eligible': 137, 'other voice already calling': 99}`.

| Tag | Date | Cases | Outcome | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw103a | 2016-04-12 | 28 | 6 | 0.17865 | 0.17690 | +0.00175 |
| sw140b | 2018-05-20 | 65 | 30 | 0.24730 | 0.24324 | +0.00407 |
| sw143a | 2018-05-23 | 44 | 15 | 0.24305 | 0.24881 | −0.00576 |

- `transfer equal-date gain +0.00002; positive on 2/3 dates; p against no-effect simulations = 0.3047 (threshold 0.0125); verdict: INCONCLUSIVE`
- `post hoc residual permutation: gain +0.00002, p = 0.3457; relative gain 0.01% of baseline error`
- With a baseline that knows when the marks began (`--rec-start`): `transfer equal-date gain +0.00037; positive on 2/3 dates; p against no-effect simulations = 0.2607 (threshold 0.0125); verdict: INCONCLUSIVE`; `post hoc residual permutation: gain +0.00037, p = 0.3117; relative gain 0.17% of baseline error`

### Frozen score, 2026-12-20

[Transfer plan](../../experiments/quick-answer-quick-return-transfer-plan.md), frozen and pushed before scoring. Fitted on the seven development dates and scored once on 12 April 2016 ([S19A](../../SOURCES.md#s19a-retagged-deployment) `sw103a`) and on 20 and 23 May 2018 ([S04](../../SOURCES.md#s04-may-recordings) `sw140b`, `sw143a`, focal against pooled others). Counts: `{'May files set aside (disputed or alternate view)': 6, 'May files without focal labels': 8, 'calls': 445, 'cue undefined': 181, 'eligible': 137, 'no annotation coverage': 28, 'other voice already calling': 99}`. *Added 2026-12-22:* 20 and 23 May are three days apart, so they may not be independent. The [field log](../../SOURCES.md#s120-dominica-pulse-intervals) names units A, F and U on 20 May and unit A on 23 May. The S04 sheets do not say which unit called. We cannot tell whether the two dates are one encounter.

| Tag | Date | Cases | Outcome | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw103a | 2016-04-12 | 28 | 6 | 0.18140 | 0.18037 | +0.00103 |
| sw140b | 2018-05-20 | 65 | 30 | 0.24826 | 0.24284 | +0.00542 |
| sw143a | 2018-05-23 | 44 | 15 | 0.24404 | 0.24910 | −0.00506 |

- `transfer equal-date gain +0.00046; positive on 2/3 dates; p against no-effect simulations = 0.2208 (threshold 0.0125); verdict: INCONCLUSIVE`
- `post hoc residual permutation: gain +0.00046, p = 0.2827; relative gain 0.21% of baseline error`
- Planned power: no effect (baseline fit true): {'FAIL': 73, 'INCONCLUSIVE': 24, 'SUPPORT': 3} of 100 simulated transfers; development effect true: {'SUPPORT': 16, 'FAIL': 23, 'INCONCLUSIVE': 61} of 100 simulated transfers. These simulations draw independent outcomes, so they can overstate sensitivity.

The reversed rule (quick answer → fewer quick counter-replies) gains +0.00046 on 2 of 3 dates, p = 0.221 (post hoc residual permutation: 0.283), 0.21% of baseline error.

**Independent check.** [transfer_check.py](../../experiments/transfer_check.py) is a standard-library and xlrd recount, written by a separate agent from the two plans alone. It reproduces the cases and outcome summaries on all three dates for all four transfer tests. Its first run disagreed on 20 May for two reasons, both errors in the check. It had read three worksheets outside the pinned manifest (`sw140b_Coda_19/21/26`, the overlapping views the README omits). It also had not sorted worksheet rows by time, and the May sheets are not in time order. After both fixes it matches exactly. With the overlap correction it again matches the main script on every case count and outcome summary.

## Independent check

[quick_answer_quick_return_check.py](../../experiments/quick_answer_quick_return_check.py) is a standard-library recount. A separate agent wrote it from the plan text alone, without seeing this code. After the corrections it reproduces the case and outcome totals on the development and later dates. It repeats the arithmetic on the same recordings and is not a replication.

## What this cannot settle

Roles are local labels, not identified animals. The partial annotation cannot prove silence, so a missing start may be an unmarked one. Click count stands in for rhythm type. The seven development dates have been reused by many studies, and the six later dates are spent. This is one of 21 tests by one owner on the same data. Treat any nominal success as a lead for new recordings, not as a finding.

## Next decisive test

Freeze the corrected rule and score it once on independent encounters with localized, fully marked voices. For reply tests, include the shared tempo or activity of the preceding minute in the baseline.
