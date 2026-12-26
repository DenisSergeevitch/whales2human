# T-259 · Does a long first gap in a coda invite a reply?

**Retire this cue.** Corrected after review: equal-date gain **−0.00058** on seven development dates (positive on 4/7), p = 0.9201 for a shuffled cue and 0.6364 for a rotated one, against the series threshold 0.0024. Six later dates: −0.00012 (2/6).

[@yesetsissenov](https://github.com/yesetsissenov) · [PR #259](https://github.com/DenisSergeevitch/whales2human/pull/259) · [Frozen plan](../../experiments/opening-pause-invites-plan.md) · [Replay](../../experiments/README.md#t-259) · Series of 21 tests after [T-240](https://github.com/DenisSergeevitch/whales2human/pull/240)

## The idea

Codas such as 1+1+3 start with long gaps. A stretched opening could work as an attention call. **Rival:** The opening gap only identifies the coda type, and the reply timing follows the other voice's own pace.

- **Cue.** ln(first gap / median of the later gaps), at least 4 clicks.
- **Outcome.** Another local role has an annotated coda start within 2.0 s after the cue ends.
- Full definitions, baseline and decision rule are in the [frozen plan](../../experiments/opening-pause-invites-plan.md). The plan and code were committed before any outcome was computed. The code was corrected afterwards, as listed below.

## Corrected after review

The frozen score came first. Review then found errors, and the corrections below were made on 2026-12-22 **after the outcomes were known**. They can withdraw a claim but cannot confirm one. The [frozen report](https://github.com/DenisSergeevitch/whales2human/blob/8560efc1df1509be92862fbf42dc91a94accba50/theories/failed/opening-pause-invites.md) and [frozen code](https://github.com/DenisSergeevitch/whales2human/blob/8560efc1df1509be92862fbf42dc91a94accba50/experiments/opening_pause_invites.py) stay available.

- **What the outcome means.** S01 is a partial annotation, so an empty window is *no annotated start*, not silence. The outcome and conclusions now say so. The title keeps the original question. The score is a retrospective comparison at annotated coda endings, because a live listener could not know that a coda was complete.
- **Baseline clock.** History (time since the other roles' latest start, recent counts) was measured at the cue's first click. It is now measured at the last click, the stated prediction time.
- **Second control.** Each caller's cue sequence is also rotated within its own recording. This keeps recording, role and serial dependence, which the shuffle breaks. Support now needs both.
- **Power claim withdrawn.** The planted-effect check treated outcomes that share the same later onset as independent and reused one cutoff for every simulated data set. It cannot support a detection rate, so `--power` and its numbers are removed. A failure here does not exclude a modest effect.
- **Missing link.** The frozen plan points to a report on the first test of this series that is not in this tree. That test is [PR #240](https://github.com/DenisSergeevitch/whales2human/pull/240). Together with the twenty plans it makes the 21 tests behind the threshold of 0.05/21. The plan itself is unchanged.

| Score | Cases | Gain | Dates better | Coefficient | Shuffle p | Rotation p | Later dates | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen, 2026-12-20 | 1,646 | −0.00062 | 4/7 | −0.3579 | 0.9431 | not run | −0.00014 (2/6) | fail |
| **Corrected, 2026-12-22** | 1,646 | −0.00058 | 4/7 | −0.3473 | 0.9201 | 0.6364 | −0.00012 (2/6) | fail |
| Corrected, only windows with another mark in the following 10 s | 1,613 | −0.00065 | 4/7 | −0.3592 | 0.9530 | not run | not run | sensitivity |
| Corrected, baseline knows when the recording's marks began | 1,646 | −0.00076 | 3/7 | −0.3603 | 0.9690 | not run | not run | sensitivity |

The line for windows followed by another mark keeps only cases where annotation demonstrably resumes within 10 s after the window. It is selected on later marks and still does not document coverage of the window itself.

## Result

Data: [Sharma et al. dialogue table](../../SOURCES.md#s01-dominica-dialogues). Development counts: `{'annotation ends too early': 112, 'calls': 2491, 'eligible': 1646, 'other voice already calling': 692, 'short or invalid gaps': 41}`. Later counts: `{'annotation ends too early': 43, 'calls': 592, 'eligible': 406, 'other voice already calling': 135, 'short or invalid gaps': 8}`.

| Tag | Date | Cases | Outcome = 1 | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw106a | 2014-04-16 | 76 | 11 | 0.13198 | 0.13237 | −0.00039 |
| sw114b | 2014-04-24 | 34 | 11 | 0.22933 | 0.22916 | +0.00018 |
| sw119a | 2014-04-29 | 78 | 4 | 0.05461 | 0.05957 | −0.00495 |
| sw061b | 2015-03-02 | 844 | 251 | 0.21067 | 0.21013 | +0.00055 |
| sw078a | 2015-03-19 | 120 | 28 | 0.15840 | 0.15798 | +0.00043 |
| sw085a | 2015-03-26 | 268 | 37 | 0.13289 | 0.13207 | +0.00082 |
| sw090a | 2015-03-31 | 226 | 17 | 0.08850 | 0.08918 | −0.00068 |
| sw091b | later | 97 | 21 | 0.17034 | 0.17109 | −0.00074 |
| sw097a | later | 35 | 6 | 0.15335 | 0.15392 | −0.00057 |
| sw100b | later | 115 | 20 | 0.15539 | 0.15613 | −0.00074 |
| sw115b | later | 32 | 4 | 0.12224 | 0.12058 | +0.00166 |
| sw133b | later | 104 | 19 | 0.14449 | 0.14503 | −0.00053 |
| sw134a | later | 23 | 5 | 0.16097 | 0.16077 | +0.00019 |

- **Equal-date gain** −0.00058, positive on 4/7 development dates. Dropping each date gives −0.00081 to +0.00015.
- **Shuffled cue** (1,000 permutations within date and stratum): median −0.00013, 95th percentile +0.00059. p = 0.9201.
- **Rotated cue** (1,000 rotations within recording and caller): median −0.00044, 95th percentile −0.00007. p = 0.6364.
- **Pooled coefficient** −0.3473 (expected positive).
- **Later dates** (reuse check): −0.00012, positive on 2/6. *Post hoc sensitivity checks, added 2026-12-22 in [#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654):* +0.00000, 2/5 without 1 April 2015, and +0.00019, 1/3 with those dates also joined when at most three days apart. Both use calendar gaps only and do not show that 31 March and 1 April are one encounter: the first has codas of units F and U, the second of unit S, with no identified whale in common. Six dates joined by recorded unit (S, J, A): +0.00013, 1/3. Joined by an identified whale in common: −0.00004, 1/4. All three units were also recorded on development dates ([units and whales by date](../../experiments/README.md#1654-s01-later-dates)). The sign depends on the grouping. The verdict comes from the development dates and stays.

**Reading.** A stretched opening gap did not improve the forecast of an annotated start within 2 s. The fitted association is negative, opposite to the prediction.

## Individual cases

Held-out cases where adding the cue changed the loss most, at most one per date. Rows count the header as 1. Negative means a better forecast. Every role is a local label, so which animal called, and whether it heard the cue, is unresolved in all of them.

| Cue | Row | Tag, role, clicks | Cue value | Outcome | Baseline loss | With cue | Change |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| hurt | 3460 | sw119a, role 4, 5 | −1.306 | 0 | 0.0610 | 0.1709 | +0.1099 |
| hurt | 1716 | sw085a, role 2, 5 | −1.268 | 0 | 0.0465 | 0.1406 | +0.0941 |
| hurt | 2118 | sw090a, role 4, 6 | −2.327 | 0 | 0.0080 | 0.0723 | +0.0642 |
| helped | 1685 | sw085a, role 2, 20 | −9.264 | 1 | 0.5058 | 0.0012 | −0.5045 |
| helped | 1408 | sw078a, role 7, 13 | +1.623 | 0 | 0.0936 | 0.0382 | −0.0554 |
| helped | 3142 | sw106a, role 2, 4 | −0.114 | 0 | 0.1870 | 0.1348 | −0.0522 |

## Independent check

[opening_pause_invites_check.py](../../experiments/opening_pause_invites_check.py) is a standard-library recount. A separate agent wrote it from the plan text alone, without seeing this code. After the corrections it reproduces the case and outcome totals on the development and later dates. It repeats the arithmetic on the same recordings and is not a replication.

## What this cannot settle

Roles are local labels, not identified animals. The partial annotation cannot prove silence, so a missing start may be an unmarked one. Click count stands in for rhythm type. The seven development dates have been reused by many studies, and the six later dates are spent. This is one of 21 tests by one owner on the same data. Treat any nominal success as a lead for new recordings, not as a finding.

## Next decisive test

Freeze the corrected rule and score it once on independent encounters with localized, fully marked voices. For reply tests, include the shared tempo or activity of the preceding minute in the baseline.
