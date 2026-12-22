# T-262 · Does an uncommon coda type draw a quicker reply?

**Retire this cue.** Corrected after review: equal-date gain **−0.00069** on seven development dates (positive on 2/7), p = 0.8691 for a shuffled cue and 0.9640 for a rotated one, against the series threshold 0.0024. Six later dates: −0.00023 (1/6).

[@yesetsissenov](https://github.com/yesetsissenov) · [PR #262](https://github.com/DenisSergeevitch/whales2human/pull/262) · [Frozen plan](../../experiments/rare-invites-plan.md) · [Replay](../../experiments/README.md#t-262) · Series of 21 tests after [T-240](https://github.com/DenisSergeevitch/whales2human/pull/240)

## The idea

A rare call could be more informative and attract an answer. **Rival:** Rare types occur at quiet moments or at the edges of exchanges, and the reply rate follows the activity.

- **Cue.** Rarity −ln(share of codas with this click count on the other development dates). Click-count class is left out of the baseline, and the shuffle is within date only.
- **Outcome.** Another local role has an annotated coda start within 2.0 s after the cue ends.
- Full definitions, baseline and decision rule are in the [frozen plan](../../experiments/rare-invites-plan.md). The plan and code were committed before any outcome was computed. The code was corrected afterwards, as listed below.

## Corrected after review

The frozen score came first. Review then found errors, and the corrections below were made on 2026-12-22 **after the outcomes were known**. They can withdraw a claim but cannot confirm one. The [frozen report](https://github.com/DenisSergeevitch/whales2human/blob/e76f59ac56ce7a1f8d55f97fa6e53057631c62a9/theories/failed/rare-invites.md) and [frozen code](https://github.com/DenisSergeevitch/whales2human/blob/e76f59ac56ce7a1f8d55f97fa6e53057631c62a9/experiments/rare_invites.py) stay available.

- **What the outcome means.** S01 is a partial annotation, so an empty window is *no annotated start*, not silence. The outcome and conclusions now say so. The title keeps the original question. The score is a retrospective comparison at annotated coda endings, because a live listener could not know that a coda was complete.
- **Baseline clock.** History (time since the other roles' latest start, recent counts) was measured at the cue's first click. It is now measured at the last click, the stated prediction time.
- **Leak between folds.** Click-count shares for training cases included the held-out date. They are now relearned in every fold without it.
- **Second control.** Each caller's cue sequence is also rotated within its own recording. This keeps recording, role and serial dependence, which the shuffle breaks. Support now needs both.
- **Power claim withdrawn.** The planted-effect check treated outcomes that share the same later onset as independent and reused one cutoff for every simulated data set. It cannot support a detection rate, so `--power` and its numbers are removed. A failure here does not exclude a modest effect.
- **Missing link.** The frozen plan points to a report on the first test of this series that is not in this tree. That test is [PR #240](https://github.com/DenisSergeevitch/whales2human/pull/240). Together with the twenty plans it makes the 21 tests behind the threshold of 0.05/21. The plan itself is unchanged.

| Score | Cases | Gain | Dates better | Coefficient | Shuffle p | Rotation p | Later dates | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen, 2026-12-20 | 1,670 | −0.00061 | 1/7 | −0.0104 | 0.8452 | not run | −0.00024 (1/6) | fail |
| **Corrected, 2026-12-22** | 1,670 | −0.00069 | 2/7 | −0.0096 | 0.8691 | 0.9640 | −0.00023 (1/6) | fail |
| Corrected, only windows with another mark in the following 10 s | 1,637 | −0.00070 | 2/7 | −0.0099 | 0.8571 | not run | not run | sensitivity |
| Corrected, baseline knows when the recording's marks began | 1,670 | −0.00125 | 2/7 | −0.0100 | 0.9860 | not run | not run | sensitivity |

The line for windows followed by another mark keeps only cases where annotation demonstrably resumes within 10 s after the window. It is selected on later marks and still does not document coverage of the window itself.

## Result

Data: [Sharma et al. dialogue table](../../SOURCES.md#s01-dominica-dialogues). Development counts: `{'annotation ends too early': 113, 'calls': 2491, 'eligible': 1670, 'other voice already calling': 701, 'short or invalid gaps': 7}`. Later counts: `{'annotation ends too early': 43, 'calls': 592, 'eligible': 412, 'other voice already calling': 136, 'short or invalid gaps': 1}`.

| Tag | Date | Cases | Outcome = 1 | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw106a | 2014-04-16 | 76 | 11 | 0.13062 | 0.13062 | +0.00000 |
| sw114b | 2014-04-24 | 34 | 11 | 0.22864 | 0.22845 | +0.00019 |
| sw119a | 2014-04-29 | 79 | 5 | 0.06378 | 0.06419 | −0.00041 |
| sw061b | 2015-03-02 | 867 | 255 | 0.20566 | 0.20799 | −0.00233 |
| sw078a | 2015-03-19 | 120 | 28 | 0.15579 | 0.15677 | −0.00097 |
| sw085a | 2015-03-26 | 268 | 37 | 0.13193 | 0.13220 | −0.00027 |
| sw090a | 2015-03-31 | 226 | 17 | 0.08821 | 0.08924 | −0.00103 |
| sw091b | later | 97 | 21 | 0.16986 | 0.16980 | +0.00006 |
| sw097a | later | 35 | 6 | 0.15260 | 0.15267 | −0.00007 |
| sw100b | later | 115 | 20 | 0.15555 | 0.15565 | −0.00010 |
| sw115b | later | 38 | 6 | 0.13866 | 0.13893 | −0.00027 |
| sw133b | later | 104 | 19 | 0.14361 | 0.14379 | −0.00018 |
| sw134a | later | 23 | 5 | 0.16549 | 0.16629 | −0.00079 |

- **Equal-date gain** −0.00069, positive on 2/7 development dates. Dropping each date gives −0.00084 to −0.00042.
- **Shuffled cue** (1,000 permutations within date and stratum): median −0.00027, 95th percentile +0.00019. p = 0.8691.
- **Rotated cue** (1,000 rotations within recording and caller): median −0.00024, 95th percentile +0.00016. p = 0.9640.
- **Pooled coefficient** −0.0096 (expected positive).
- **Later dates** (reuse check): −0.00023, positive on 1/6. *Post hoc sensitivity checks, added 2026-12-22 in [#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654):* −0.00028, 0/5 without 1 April 2015, and −0.00022, 0/3 with those dates also joined when at most three days apart. Both use calendar gaps only and do not show that 31 March and 1 April are one encounter: the first has codas of units F and U, the second of unit S, with no identified whale in common. Six dates joined by recorded unit (S, J, A): −0.00015, 1/3. Joined by an identified whale in common: −0.00016, 1/4. All three units were also recorded on development dates ([units and whales by date](../../experiments/README.md#1654-s01-later-dates)). The verdict comes from the development dates and stays.

**Reading.** The rarity of the cue's click count did not improve the forecast of an annotated start within 2 s.

## Individual cases

Held-out cases where adding the cue changed the loss most, at most one per date. Rows count the header as 1. Negative means a better forecast. Every role is a local label, so which animal called, and whether it heard the cue, is unresolved in all of them.

| Cue | Row | Tag, role, clicks | Cue value | Outcome | Baseline loss | With cue | Change |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| hurt | 400 | sw061b, role 1, 17 | +7.097 | 0 | 0.1392 | 0.3013 | +0.1621 |
| hurt | 1362 | sw078a, role 2, 21 | +5.441 | 1 | 0.4043 | 0.4357 | +0.0315 |
| hurt | 1685 | sw085a, role 2, 20 | +5.231 | 1 | 0.3791 | 0.4075 | +0.0283 |
| helped | 404 | sw061b, role 1, 18 | +5.998 | 1 | 0.4598 | 0.2784 | −0.1814 |
| helped | 1408 | sw078a, role 7, 13 | +6.645 | 0 | 0.1753 | 0.1484 | −0.0269 |
| helped | 1690 | sw085a, role 2, 20 | +5.231 | 0 | 0.1723 | 0.1536 | −0.0187 |

## Independent check

[rare_invites_check.py](../../experiments/rare_invites_check.py) is a standard-library recount. A separate agent wrote it from the plan text alone, without seeing this code. After the corrections it reproduces the case and outcome totals on the development and later dates. It repeats the arithmetic on the same recordings and is not a replication.

## What this cannot settle

Roles are local labels, not identified animals. The partial annotation cannot prove silence, so a missing start may be an unmarked one. Click count stands in for rhythm type. The seven development dates have been reused by many studies, and the six later dates are spent. This is one of 21 tests by one owner on the same data. Treat any nominal success as a lead for new recordings, not as a finding.

## Next decisive test

Freeze the corrected rule and score it once on independent encounters with localized, fully marked voices. For reply tests, include the shared tempo or activity of the preceding minute in the baseline.
