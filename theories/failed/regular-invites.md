# T-263 · Does a more regular coda invite a quicker reply?

**Retire this cue.** Corrected after review: equal-date gain **−0.00047** on seven development dates (positive on 1/7), p = 0.9101 for a shuffled cue and 0.9221 for a rotated one, against the series threshold 0.0024. Six later dates: +0.00089 (4/6).

[@yesetsissenov](https://github.com/yesetsissenov) · [PR #263](https://github.com/DenisSergeevitch/whales2human/pull/263) · [Frozen plan](../../experiments/regular-invites-plan.md) · [Replay](../../experiments/README.md#t-263) · Series of 21 tests after [T-240](https://github.com/DenisSergeevitch/whales2human/pull/240)

## The idea

Evenly spaced codas could be easier to track and invite an answer. If so, regularity raises the chance that another voice starts within 2 s. **Rival:** Reply timing follows the other voice's own pace and the activity level. Regularity is just a property of coda type.

- **Cue.** Regularity −CV of the cue coda's gaps (at least 4 clicks). Higher means more evenly spaced.
- **Outcome.** Another local role has an annotated coda start within 2.0 s after the cue ends.
- Full definitions, baseline and decision rule are in the [frozen plan](../../experiments/regular-invites-plan.md). The plan and code were committed before any outcome was computed. The code was corrected afterwards, as listed below.

## Corrected after review

The frozen score came first. Review then found errors, and the corrections below were made on 2026-12-22 **after the outcomes were known**. They can withdraw a claim but cannot confirm one. The [frozen report](https://github.com/DenisSergeevitch/whales2human/blob/3711e54ab525862fa257d231edd7c3389b158f82/theories/failed/regular-invites.md) and [frozen code](https://github.com/DenisSergeevitch/whales2human/blob/3711e54ab525862fa257d231edd7c3389b158f82/experiments/regular_invites.py) stay available.

- **What the outcome means.** S01 is a partial annotation, so an empty window is *no annotated start*, not silence. The outcome and conclusions now say so. The title keeps the original question. The score is a retrospective comparison at annotated coda endings, because a live listener could not know that a coda was complete.
- **Baseline clock.** History (time since the other roles' latest start, recent counts) was measured at the cue's first click. It is now measured at the last click, the stated prediction time.
- **Second control.** Each caller's cue sequence is also rotated within its own recording. This keeps recording, role and serial dependence, which the shuffle breaks. Support now needs both.
- **Power claim withdrawn.** The planted-effect check treated outcomes that share the same later onset as independent and reused one cutoff for every simulated data set. It cannot support a detection rate, so `--power` and its numbers are removed. A failure here does not exclude a modest effect.
- **Missing link.** The frozen plan points to a report on the first test of this series that is not in this tree. That test is [PR #240](https://github.com/DenisSergeevitch/whales2human/pull/240). Together with the twenty plans it makes the 21 tests behind the threshold of 0.05/21. The plan itself is unchanged.

| Score | Cases | Gain | Dates better | Coefficient | Shuffle p | Rotation p | Later dates | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen, 2026-12-20 | 1,646 | −0.00045 | 1/7 | +1.6979 | 0.9111 | not run | +0.00095 (4/6) | fail |
| **Corrected, 2026-12-22** | 1,646 | −0.00047 | 1/7 | +1.6792 | 0.9101 | 0.9221 | +0.00089 (4/6) | fail |
| Corrected, only windows with another mark in the following 10 s | 1,613 | −0.00054 | 1/7 | +1.8305 | 0.9321 | not run | not run | sensitivity |
| Corrected, baseline knows when the recording's marks began | 1,646 | −0.00075 | 1/7 | +1.6433 | 0.9720 | not run | not run | sensitivity |

The line for windows followed by another mark keeps only cases where annotation demonstrably resumes within 10 s after the window. It is selected on later marks and still does not document coverage of the window itself.

## Result

Data: [Sharma et al. dialogue table](../../SOURCES.md#s01-dominica-dialogues). Development counts: `{'annotation ends too early': 112, 'calls': 2491, 'eligible': 1646, 'other voice already calling': 692, 'short or invalid gaps': 41}`. Later counts: `{'annotation ends too early': 43, 'calls': 592, 'eligible': 406, 'other voice already calling': 135, 'short or invalid gaps': 8}`.

| Tag | Date | Cases | Outcome = 1 | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw106a | 2014-04-16 | 76 | 11 | 0.13198 | 0.13201 | −0.00003 |
| sw114b | 2014-04-24 | 34 | 11 | 0.22933 | 0.22839 | +0.00094 |
| sw119a | 2014-04-29 | 78 | 4 | 0.05461 | 0.05492 | −0.00031 |
| sw061b | 2015-03-02 | 844 | 251 | 0.21067 | 0.21076 | −0.00009 |
| sw078a | 2015-03-19 | 120 | 28 | 0.15840 | 0.15935 | −0.00095 |
| sw085a | 2015-03-26 | 268 | 37 | 0.13289 | 0.13291 | −0.00003 |
| sw090a | 2015-03-31 | 226 | 17 | 0.08850 | 0.09131 | −0.00280 |
| sw091b | later | 97 | 21 | 0.17034 | 0.17097 | −0.00062 |
| sw097a | later | 35 | 6 | 0.15335 | 0.15225 | +0.00110 |
| sw100b | later | 115 | 20 | 0.15539 | 0.15821 | −0.00282 |
| sw115b | later | 32 | 4 | 0.12224 | 0.11649 | +0.00576 |
| sw133b | later | 104 | 19 | 0.14449 | 0.14260 | +0.00189 |
| sw134a | later | 23 | 5 | 0.16097 | 0.16093 | +0.00004 |

- **Equal-date gain** −0.00047, positive on 1/7 development dates. Dropping each date gives −0.00070 to −0.00008.
- **Shuffled cue** (1,000 permutations within date and stratum): median −0.00010, 95th percentile +0.00058. p = 0.9101.
- **Rotated cue** (1,000 rotations within recording and caller): median −0.00014, 95th percentile +0.00030. p = 0.9221.
- **Pooled coefficient** +1.6792 (expected positive).
- **Later dates** (reuse check): +0.00089, positive on 4/6. *Post hoc sensitivity checks, added 2026-12-22 in [#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654):* +0.00119, 4/5 without 1 April 2015, and +0.00180, 2/3 with those dates also joined when at most three days apart. Both use calendar gaps only and do not show that 31 March and 1 April are one encounter: the first has codas of units F and U, the second of unit S, with no identified whale in common. Six dates joined by recorded unit (S, J, A): +0.00169, 1/3. Joined by an identified whale in common: +0.00128, 2/4. All three units were also recorded on development dates ([units and whales by date](../../experiments/README.md#1654-s01-later-dates)). The verdict comes from the development dates and stays.

**Reading.** The regularity of the cue coda did not improve the forecast on held-out dates, despite a large in-sample coefficient.

## Individual cases

Held-out cases where adding the cue changed the loss most, at most one per date. Rows count the header as 1. Negative means a better forecast. Every role is a local label, so which animal called, and whether it heard the cue, is unresolved in all of them.

| Cue | Row | Tag, role, clicks | Cue value | Outcome | Baseline loss | With cue | Change |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| hurt | 1685 | sw085a, role 2, 20 | −0.764 | 1 | 0.5058 | 0.6160 | +0.1102 |
| hurt | 2113 | sw090a, role 1, 5 | −0.217 | 1 | 0.5433 | 0.6133 | +0.0700 |
| hurt | 1363 | sw078a, role 2, 18 | −0.664 | 1 | 0.5723 | 0.6323 | +0.0601 |
| helped | 3142 | sw106a, role 2, 4 | −0.079 | 0 | 0.1870 | 0.0900 | −0.0970 |
| helped | 1911 | sw085a, role 1, 5 | −0.020 | 1 | 0.5591 | 0.4702 | −0.0889 |
| helped | 1988 | sw090a, role 2, 5 | −0.049 | 1 | 0.6252 | 0.5387 | −0.0865 |

## Independent check

[regular_invites_check.py](../../experiments/regular_invites_check.py) is a standard-library recount. A separate agent wrote it from the plan text alone, without seeing this code. After the corrections it reproduces the case and outcome totals on the development and later dates. It repeats the arithmetic on the same recordings and is not a replication.

## What this cannot settle

Roles are local labels, not identified animals. The partial annotation cannot prove silence, so a missing start may be an unmarked one. Click count stands in for rhythm type. The seven development dates have been reused by many studies, and the six later dates are spent. This is one of 21 tests by one owner on the same data. Treat any nominal success as a lead for new recordings, not as a finding.

## Next decisive test

Freeze the corrected rule and score it once on independent encounters with localized, fully marked voices. For reply tests, include the shared tempo or activity of the preceding minute in the baseline.
