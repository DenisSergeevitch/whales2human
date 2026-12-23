# T-258 · Does the first coda after a silence draw a reply?

**Retire this rule on S01. It met too few openers to judge the idea.** Corrected after review: equal-date gain **−0.00011** on seven development dates (positive on 1/7), p = 0.4785 for a shuffled cue and 0.4186 for a rotated one, against the series threshold 0.0024. Six later dates: +0.00012 (4/6).

**The test rests on 50 openers (cue = 1) among 1,429 development cases, 40 of them on one date, 2015-03-02.** Five of the 50 were followed by an annotated start within 2 s. The later dates have 2 openers among 307 cases. A date without an opener cannot test the cue.

[@yesetsissenov](https://github.com/yesetsissenov) · [PR #258](https://github.com/DenisSergeevitch/whales2human/pull/258) · [Frozen plan](../../experiments/opener-invites-plan.md) · [Replay](../../experiments/README.md#t-258) · Series of 21 tests after [T-240](https://github.com/DenisSergeevitch/whales2human/pull/240)

## The idea

A coda that breaks a silence could open an exchange and draw a reply. **Rival:** After a silence, others reply less often simply because the group is less active, and the history features already capture that.

- **Cue.** 1 if no coda by anyone started in the 10 s before the cue and none was in progress at its start, else 0. Only cues at least 10 s after the file's first annotated onset qualify.
- **Outcome.** Another local role has an annotated coda start within 2.0 s after the cue ends.
- Full definitions, baseline and decision rule are in the [frozen plan](../../experiments/opener-invites-plan.md). The plan and code were committed before any outcome was computed. The code was corrected afterwards, as listed below.

## Corrected after review

The frozen score came first. Review then found errors, and the corrections below were made on 2026-12-22 **after the outcomes were known**. They can withdraw a claim but cannot confirm one. The [frozen report](https://github.com/DenisSergeevitch/whales2human/blob/8840fdc26e342a970779ad87ca40be300faeffc8/theories/failed/opener-invites.md) and [frozen code](https://github.com/DenisSergeevitch/whales2human/blob/8840fdc26e342a970779ad87ca40be300faeffc8/experiments/opener_invites.py) stay available.

- **What the outcome means.** S01 is a partial annotation, so an empty window is *no annotated start*, not silence. The outcome and conclusions now say so. The title keeps the original question. The score is a retrospective comparison at annotated coda endings, because a live listener could not know that a coda was complete.
- **Baseline clock.** History (time since the other roles' latest start, recent counts) was measured at the cue's first click. It is now measured at the last click, the stated prediction time.
- **Shuffle.** Recent history can force this cue to 0 or 1. The shuffle now stays within strata of click-count class, any other-role coda in the previous 10 s and any own coda in the previous 30 s.
- **Second control.** Each caller's cue sequence is also rotated within its own recording. This keeps recording, role and serial dependence, which the shuffle breaks. Support now needs both.
- **Power claim withdrawn.** The planted-effect check treated outcomes that share the same later onset as independent and reused one cutoff for every simulated data set. It cannot support a detection rate, so `--power` and its numbers are removed. A failure here does not exclude a modest effect.
- **Missing link.** The frozen plan points to a report on the first test of this series that is not in this tree. That test is [PR #240](https://github.com/DenisSergeevitch/whales2human/pull/240). Together with the twenty plans it makes the 21 tests behind the threshold of 0.05/21. The plan itself is unchanged.

| Score | Cases | Gain | Dates better | Coefficient | Shuffle p | Rotation p | Later dates | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen, 2026-12-20 | 1,429 | −0.00015 | 2/7 | −0.3614 | 0.5205 | not run | +0.00012 (4/6) | fail |
| **Corrected, 2026-12-22** | 1,429 | −0.00011 | 1/7 | −0.2794 | 0.4785 | 0.4186 | +0.00012 (4/6) | fail |
| Corrected, only windows with another mark in the following 10 s | 1,396 | −0.00010 | 2/7 | −0.2053 | 0.2398 | not run | not run | sensitivity |
| Corrected, baseline knows when the recording's marks began | 1,429 | −0.00016 | 0/7 | −0.2582 | 0.6094 | not run | not run | sensitivity |

The line for windows followed by another mark keeps only cases where annotation demonstrably resumes within 10 s after the window. It is selected on later marks and still does not document coverage of the window itself.

## Result

Data: [Sharma et al. dialogue table](../../SOURCES.md#s01-dominica-dialogues). Development counts: `{'annotation ends too early': 113, 'calls': 2491, 'cue undefined': 241, 'eligible': 1429, 'other voice already calling': 701, 'short or invalid gaps': 7}`. Later counts: `{'annotation ends too early': 43, 'calls': 592, 'cue undefined': 105, 'eligible': 307, 'other voice already calling': 136, 'short or invalid gaps': 1}`.

| Tag | Date | Cases | Outcome = 1 | Openers (cue = 1) | Openers followed | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| sw106a | 2014-04-16 | 59 | 8 | 1 | 0 | 0.13199 | 0.13201 | −0.00002 |
| sw114b | 2014-04-24 | 23 | 10 | 0 | 0 | 0.29951 | 0.29927 | +0.00024 |
| sw119a | 2014-04-29 | 55 | 2 | 0 | 0 | 0.04554 | 0.04632 | −0.00078 |
| sw061b | 2015-03-02 | 817 | 243 | 40 | 4 | 0.20791 | 0.20792 | −0.00000 |
| sw078a | 2015-03-19 | 101 | 26 | 4 | 1 | 0.16832 | 0.16847 | −0.00014 |
| sw085a | 2015-03-26 | 207 | 31 | 2 | 0 | 0.14522 | 0.14524 | −0.00002 |
| sw090a | 2015-03-31 | 167 | 13 | 3 | 0 | 0.09417 | 0.09426 | −0.00008 |
| sw091b | later | 68 | 16 | 0 | 0 | 0.18314 | 0.18290 | +0.00024 |
| sw097a | later | 22 | 1 | 0 | 0 | 0.06601 | 0.06625 | −0.00024 |
| sw100b | later | 98 | 16 | 1 | 0 | 0.14764 | 0.14724 | +0.00040 |
| sw115b | later | 34 | 6 | 0 | 0 | 0.15729 | 0.15717 | +0.00012 |
| sw133b | later | 73 | 17 | 1 | 1 | 0.18025 | 0.18076 | −0.00051 |
| sw134a | later | 12 | 3 | 0 | 0 | 0.18121 | 0.18051 | +0.00070 |

Openers and followed openers were counted on 2026-12-22, after the outcomes were known. They can be recounted from the rows that `--cases` prints. Development total: 50 openers, 5 followed. Later total: 2 openers, 1 followed.

- **Equal-date gain** −0.00011, positive on 1/7 development dates. Dropping each date gives −0.00017 to −0.00000.
- **Shuffled cue** (1,000 permutations within date and stratum): median −0.00012, 95th percentile −0.00001. p = 0.4785.
- **Rotated cue** (1,000 rotations within recording and caller): median −0.00015, 95th percentile +0.00016. p = 0.4186.
- **Pooled coefficient** −0.2794 (expected positive).
- **Dates without an opener.** sw114b, the only positive development date, and sw119a, the largest loss, have none. Their gains only reflect a baseline refitted beside the cue on the other dates. The five development dates with an opener average −0.00005.
- **Later dates** (reuse check): +0.00012, positive on 4/6. *Post hoc sensitivity checks, added 2026-12-22 in [#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654):* +0.00009, 3/5 without 1 April 2015, and +0.00002, 2/3 with those dates also joined when at most three days apart. Both use calendar gaps only and do not show that 31 March and 1 April are one encounter: the first has codas of units F and U, the second of unit S, with no identified whale in common. Six dates joined by recorded unit (S, J, A): +0.00010, 3/3. Joined by an identified whale in common: +0.00004, 3/4. All three units were also recorded on development dates ([units and whales by date](../../experiments/README.md#1654-s01-later-dates)). The verdict comes from the development dates and stays. Only sw100b and sw133b have an opener, one each. Three of the four positive dates have none, so 4/6 says nothing about the cue.

**Reading.** Knowing that a coda broke 10 s without annotated codas did not improve the forecast of an annotated start within 2 s. The fitted association is negative, opposite to the prediction. The test rests on 50 openers, 40 of them on one date, and dates without an opener cannot test the cue. This retires the 10 s rule on S01. It does not settle whether a coda that breaks a silence draws a reply.

## Individual cases

Held-out cases where adding the cue changed the loss most, at most one per date. Rows count the header as 1. Negative means a better forecast. Every role is a local label, so which animal called, and whether it heard the cue, is unresolved in all of them.

| Cue | Row | Tag, role, clicks | Cue value | Outcome | Baseline loss | With cue | Change |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| hurt | 1328 | sw078a, role 2, 5 | +1.000 | 1 | 0.7498 | 0.8200 | +0.0701 |
| hurt | 3161 | sw106a, role 3, 7 | +0.000 | 0 | 0.2149 | 0.2216 | +0.0067 |
| hurt | 1643 | sw085a, role 4, 5 | +0.000 | 1 | 0.4149 | 0.4205 | +0.0055 |
| helped | 1450 | sw078a, role 1, 5 | +1.000 | 0 | 0.0257 | 0.0134 | −0.0123 |
| helped | 2150 | sw090a, role 5, 6 | +1.000 | 0 | 0.0348 | 0.0229 | −0.0119 |
| helped | 3202 | sw106a, role 2, 9 | +1.000 | 0 | 0.0261 | 0.0174 | −0.0087 |

## Independent check

[opener_invites_check.py](../../experiments/opener_invites_check.py) is a standard-library recount. A separate agent wrote it from the plan text alone, without seeing this code. After the corrections it reproduces the case and outcome totals on the development and later dates. It repeats the arithmetic on the same recordings and is not a replication.

## What this cannot settle

Roles are local labels, not identified animals. The partial annotation cannot prove silence, so a missing start may be an unmarked one. Click count stands in for rhythm type. The seven development dates have been reused by many studies, and the six later dates are spent. This is one of 21 tests by one owner on the same data. Treat any nominal success as a lead for new recordings, not as a finding.

## Next decisive test

Freeze the corrected rule and score it once on independent encounters with localized, fully marked voices. Count the openers per date before scoring, and require enough of them on several dates. For reply tests, include the shared tempo or activity of the preceding minute in the baseline.
