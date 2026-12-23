# T-254 · Does a faster coda invite a quicker reply?

**Retire this cue.** Corrected after review: equal-date gain **−0.00074** on seven development dates (positive on 5/7), p = 0.9091 for a shuffled cue and 0.5524 for a rotated one, against the series threshold 0.0024. Six later dates: −0.00078 (3/6).

[@yesetsissenov](https://github.com/yesetsissenov) · [PR #254](https://github.com/DenisSergeevitch/whales2human/pull/254) · [Frozen plan](../../experiments/fast-invites-plan.md) · [Replay](../../experiments/README.md#t-254) · Series of 21 tests after [T-240](https://github.com/DenisSergeevitch/whales2human/pull/240)

## The idea

A fast coda could signal arousal and pull another whale in sooner. **Rival:** Reply timing follows the other voice's own pace and activity. Fast codas only occur in busy exchanges.

- **Cue.** Tempo −ln(mean gap) of the cue coda. Duration is left out of the baseline because tempo and duration coincide within a click count.
- **Outcome.** Another local role has an annotated coda start within 2.0 s after the cue ends.
- Full definitions, baseline and decision rule are in the [frozen plan](../../experiments/fast-invites-plan.md). The plan and code were committed before any outcome was computed. The code was corrected afterwards, as listed below.

## Corrected after review

The frozen score came first. Review then found errors, and the corrections below were made on 2026-12-22 **after the outcomes were known**. They can withdraw a claim but cannot confirm one. The [frozen report](https://github.com/DenisSergeevitch/whales2human/blob/ecb2d08f7b05f37666bacc49562ea0b85d201a94/theories/failed/fast-invites.md) and [frozen code](https://github.com/DenisSergeevitch/whales2human/blob/ecb2d08f7b05f37666bacc49562ea0b85d201a94/experiments/fast_invites.py) stay available.

- **What the outcome means.** S01 is a partial annotation, so an empty window is *no annotated start*, not silence. The outcome and conclusions now say so. The title keeps the original question. The score is a retrospective comparison at annotated coda endings, because a live listener could not know that a coda was complete.
- **Baseline clock.** History (time since the other roles' latest start, recent counts) was measured at the cue's first click. It is now measured at the last click, the stated prediction time.
- **Second control.** Each caller's cue sequence is also rotated within its own recording. This keeps recording, role and serial dependence, which the shuffle breaks. Support now needs both.
- **Power claim withdrawn.** The planted-effect check treated outcomes that share the same later onset as independent and reused one cutoff for every simulated data set. It cannot support a detection rate, so `--power` and its numbers are removed. A failure here does not exclude a modest effect.
- **Missing link.** The frozen plan points to a report on the first test of this series that is not in this tree. That test is [PR #240](https://github.com/DenisSergeevitch/whales2human/pull/240). Together with the twenty plans it makes the 21 tests behind the threshold of 0.05/21. The plan itself is unchanged.

| Score | Cases | Gain | Dates better | Coefficient | Shuffle p | Rotation p | Later dates | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen, 2026-12-20 | 1,670 | −0.00060 | 5/7 | +0.2593 | 0.8951 | not run | −0.00075 (3/6) | fail |
| **Corrected, 2026-12-22** | 1,670 | −0.00074 | 5/7 | +0.2295 | 0.9091 | 0.5524 | −0.00078 (3/6) | fail |
| Corrected, only windows with another mark in the following 10 s | 1,637 | −0.00075 | 5/7 | +0.2230 | 0.9131 | not run | not run | sensitivity |
| Corrected, baseline knows when the recording's marks began | 1,670 | −0.00101 | 4/7 | +0.2433 | 0.9630 | not run | not run | sensitivity |

The line for windows followed by another mark keeps only cases where annotation demonstrably resumes within 10 s after the window. It is selected on later marks and still does not document coverage of the window itself.

## Result

Data: [Sharma et al. dialogue table](../../SOURCES.md#s01-dominica-dialogues). Development counts: `{'annotation ends too early': 113, 'calls': 2491, 'eligible': 1670, 'other voice already calling': 701, 'short or invalid gaps': 7}`. Later counts: `{'annotation ends too early': 43, 'calls': 592, 'eligible': 412, 'other voice already calling': 136, 'short or invalid gaps': 1}`.

| Tag | Date | Cases | Outcome = 1 | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw106a | 2014-04-16 | 76 | 11 | 0.13247 | 0.13200 | +0.00047 |
| sw114b | 2014-04-24 | 34 | 11 | 0.22145 | 0.22946 | −0.00801 |
| sw119a | 2014-04-29 | 79 | 5 | 0.06507 | 0.06447 | +0.00060 |
| sw061b | 2015-03-02 | 867 | 255 | 0.22709 | 0.22678 | +0.00032 |
| sw078a | 2015-03-19 | 120 | 28 | 0.15771 | 0.15795 | −0.00023 |
| sw085a | 2015-03-26 | 268 | 37 | 0.13277 | 0.13223 | +0.00054 |
| sw090a | 2015-03-31 | 226 | 17 | 0.08937 | 0.08826 | +0.00111 |
| sw091b | later | 97 | 21 | 0.17124 | 0.16979 | +0.00144 |
| sw097a | later | 35 | 6 | 0.15142 | 0.15234 | −0.00092 |
| sw100b | later | 115 | 20 | 0.15443 | 0.15429 | +0.00014 |
| sw115b | later | 38 | 6 | 0.13429 | 0.13917 | −0.00488 |
| sw133b | later | 104 | 19 | 0.14109 | 0.14396 | −0.00287 |
| sw134a | later | 23 | 5 | 0.16320 | 0.16081 | +0.00239 |

- **Equal-date gain** −0.00074, positive on 5/7 development dates. Dropping each date gives −0.00105 to +0.00047.
- **Shuffled cue** (1,000 permutations within date and stratum): median −0.00019, 95th percentile +0.00059. p = 0.9091.
- **Rotated cue** (1,000 rotations within recording and caller): median −0.00070, 95th percentile −0.00024. p = 0.5524.
- **Pooled coefficient** +0.2295 (expected positive).
- **Later dates** (reuse check): −0.00078, positive on 3/6. *Post hoc sensitivity checks, added 2026-12-22 in [#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654):* −0.00123, 2/5 without 1 April 2015, and −0.00230, 0/3 with those dates also joined when at most three days apart. Both use calendar gaps only and do not show that 31 March and 1 April are one encounter: the first has codas of units F and U, the second of unit S, with no identified whale in common. Six dates joined by recorded unit (S, J, A): −0.00167, 1/3. Joined by an identified whale in common: −0.00161, 2/4. All three units were also recorded on development dates ([units and whales by date](../../experiments/README.md#1654-s01-later-dates)). The verdict comes from the development dates and stays.

**Reading.** Knowing the tempo of the cue coda did not improve the forecast of an annotated start within 2 s. The pooled coefficient is positive, but it did not transfer between dates.

## Individual cases

Held-out cases where adding the cue changed the loss most, at most one per date. Rows count the header as 1. Negative means a better forecast. Every role is a local label, so which animal called, and whether it heard the cue, is unresolved in all of them.

| Cue | Row | Tag, role, clicks | Cue value | Outcome | Baseline loss | With cue | Change |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| hurt | 384 | sw061b, role 2, 6 | +1.073 | 1 | 0.5010 | 0.6496 | +0.1486 |
| hurt | 3164 | sw106a, role 4, 8 | +3.056 | 0 | 0.1870 | 0.2405 | +0.0535 |
| hurt | 1337 | sw078a, role 1, 6 | +1.240 | 1 | 0.5968 | 0.6492 | +0.0524 |
| helped | 402 | sw061b, role 1, 5 | +3.062 | 1 | 0.4629 | 0.2381 | −0.2249 |
| helped | 3132 | sw106a, role 2, 9 | +3.156 | 1 | 0.6916 | 0.6310 | −0.0606 |
| helped | 2113 | sw090a, role 1, 5 | +2.534 | 1 | 0.5935 | 0.5466 | −0.0469 |

## Independent check

[fast_invites_check.py](../../experiments/fast_invites_check.py) is a standard-library recount. A separate agent wrote it from the plan text alone, without seeing this code. After the corrections it reproduces the case and outcome totals on the development and later dates. It repeats the arithmetic on the same recordings and is not a replication.

## What this cannot settle

Roles are local labels, not identified animals. The partial annotation cannot prove silence, so a missing start may be an unmarked one. Click count stands in for rhythm type. The seven development dates have been reused by many studies, and the six later dates are spent. This is one of 21 tests by one owner on the same data. Treat any nominal success as a lead for new recordings, not as a finding.

## Next decisive test

Freeze the corrected rule and score it once on independent encounters with localized, fully marked voices. For reply tests, include the shared tempo or activity of the preceding minute in the baseline.
