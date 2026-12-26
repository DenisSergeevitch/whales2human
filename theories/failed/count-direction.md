# T-251 · When the recipient changes its coda length, does it move toward the caller's?

**Retire this cue.** Corrected after review: equal-date gain **−0.00532** on seven development dates (positive on 2/6), p = 0.7562 for a shuffled cue and 0.0340 for a rotated one, against the series threshold 0.0024. Six later dates: +0.00840 (4/6).

[@yesetsissenov](https://github.com/yesetsissenov) · [PR #251](https://github.com/DenisSergeevitch/whales2human/pull/251) · [Frozen plan](../../experiments/count-direction-plan.md) · [Replay](../../experiments/README.md#t-251) · Series of 21 tests after [T-240](https://github.com/DenisSergeevitch/whales2human/pull/240)

## The idea

If whales converge, a recipient that changes length should move toward the caller's length. **Rival:** Changes regress toward each whale's usual length. A long last coda tends to be followed by a shorter one, whatever the caller did.

- **Cue.** ln(cue clicks / recipient's last coda clicks).
- **Outcome.** 1 if the reply has more clicks than the recipient's last coda. Only replies that change click count are scored.
- Full definitions, baseline and decision rule are in the [frozen plan](../../experiments/count-direction-plan.md). The plan and code were committed before any outcome was computed. The code was corrected afterwards, as listed below.

## Corrected after review

The frozen score came first. Review then found errors, and the corrections below were made on 2026-12-22 **after the outcomes were known**. They can withdraw a claim but cannot confirm one. The [frozen report](https://github.com/DenisSergeevitch/whales2human/blob/ca6c225858153188564320c5fefdac31f1cf0159/theories/failed/count-direction.md) and [frozen code](https://github.com/DenisSergeevitch/whales2human/blob/ca6c225858153188564320c5fefdac31f1cf0159/experiments/count_direction.py) stay available.

- **Overlapping codas.** The plan excludes cues with another role calling during them. The code missed codas that began before the cue and ended inside it. All overlaps are now excluded, in this script and in the recount, which had repeated the error.
- **Cohort.** The plan asks for valid gaps on the cue only. The code also dropped replies and histories shorter than three clicks, although only their click counts are used. They are now kept.
- **Shuffle.** The cue is a ratio whose lower half is the recipient's own last count. The shuffle now moves only the caller's count, within the recipient's click-count class, and leaves the recipient's history in place.
- **Second control.** Each caller's cue sequence is also rotated within its own recording. This keeps recording, role and serial dependence, which the shuffle breaks. Support now needs both.
- **Power claim withdrawn.** The planted-effect check treated outcomes that share the same later onset as independent and reused one cutoff for every simulated data set. It cannot support a detection rate, so `--power` and its numbers are removed. A failure here does not exclude a modest effect.
- **Missing link.** The frozen plan points to a report on the first test of this series that is not in this tree. That test is [PR #240](https://github.com/DenisSergeevitch/whales2human/pull/240). Together with the twenty plans it makes the 21 tests behind the threshold of 0.05/21. The plan itself is unchanged.

| Score | Cases | Gain | Dates better | Coefficient | Shuffle p | Rotation p | Later dates | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen, 2026-12-20 | 216 | −0.00703 | 1/6 | +0.4694 | 0.9710 | not run | +0.00341 (5/6) | fail |
| **Corrected, 2026-12-22** | 149 | −0.00532 | 2/6 | +0.8125 | 0.7562 | 0.0340 | +0.00840 (4/6) | fail |
| Corrected, baseline knows when the recording's marks began | 149 | −0.00408 | 2/6 | +0.7584 | 0.6464 | not run | not run | sensitivity |

## Result

Data: [Sharma et al. dialogue table](../../SOURCES.md#s01-dominica-dialogues). Development counts: `{'calls': 2491, 'eligible': 149, 'no recipient history': 132, 'no reply within 10 s': 569, 'other voice already calling': 1222, 'recipient kept its click count': 412, 'short or invalid gaps': 7}`. Later counts: `{'calls': 592, 'eligible': 33, 'no recipient history': 32, 'no reply within 10 s': 168, 'other voice already calling': 228, 'recipient kept its click count': 130, 'short or invalid gaps': 1}`.

| Tag | Date | Cases | Outcome = 1 | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw106a | 2014-04-16 | 19 | 9 | 0.21706 | 0.23221 | −0.01514 |
| sw119a | 2014-04-29 | 2 | 2 | 0.00521 | 0.00510 | +0.00012 |
| sw061b | 2015-03-02 | 95 | 49 | 0.23505 | 0.23913 | −0.00408 |
| sw078a | 2015-03-19 | 7 | 6 | 0.22422 | 0.22131 | +0.00291 |
| sw085a | 2015-03-26 | 21 | 13 | 0.11890 | 0.11929 | −0.00038 |
| sw090a | 2015-03-31 | 5 | 1 | 0.09777 | 0.11312 | −0.01535 |
| sw091b | later | 2 | 1 | 0.09799 | 0.09396 | +0.00402 |
| sw097a | later | 1 | 0 | 0.24727 | 0.19208 | +0.05519 |
| sw100b | later | 16 | 8 | 0.19276 | 0.19346 | −0.00070 |
| sw115b | later | 3 | 2 | 0.31818 | 0.30397 | +0.01422 |
| sw133b | later | 8 | 4 | 0.29371 | 0.31734 | −0.02363 |
| sw134a | later | 3 | 2 | 0.03995 | 0.03863 | +0.00132 |

- **Equal-date gain** −0.00532, positive on 2/6 development dates. Dropping each date gives −0.00697 to −0.00332.
- **Shuffled cue** (1,000 permutations within date and stratum): median −0.00209, 95th percentile +0.00611. p = 0.7562.
- **Rotated cue** (1,000 rotations within recording and caller): median −0.01354, 95th percentile −0.00620. p = 0.0340.
- **Pooled coefficient** +0.8125 (expected positive).
- **Later dates** (reuse check): +0.00840, positive on 4/6. *Post hoc sensitivity checks, added 2026-12-22 in [#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654):* +0.00928, 3/5 without 1 April 2015, and −0.00001, 2/3 with those dates also joined when at most three days apart. Both use calendar gaps only and do not show that 31 March and 1 April are one encounter: the first has codas of units F and U, the second of unit S, with no identified whale in common. Six dates joined by recorded unit (S, J, A): +0.00934, 2/3. Joined by an identified whale in common: +0.00282, 2/4. All three units were also recorded on development dates ([units and whales by date](../../experiments/README.md#1654-s01-later-dates)). The sign depends on the grouping. The verdict comes from the development dates and stays.

**Reading.** The caller's length did not improve the forecast of which way the recipient's click count would move. Rotated cues did even worse (median gain −0.01354), so the comparison is unstable with only 149 cases. The later-date gain came from a rule that had already failed and is not counted as support.

## Individual cases

Held-out cases where adding the cue changed the loss most, at most one per date. Rows count the header as 1. Negative means a better forecast. Every role is a local label, so which animal called, and whether it heard the cue, is unresolved in all of them.

| Cue | Row | Reply row | Tag, role, clicks | Cue value | Outcome | Baseline loss | With cue | Change |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| hurt | 3136 | 3138 | sw106a, role 1, 10 | +0.357 | 0 | 0.2551 | 0.4452 | +0.1901 |
| hurt | 1840 | 1841 | sw085a, role 1, 9 | +0.405 | 0 | 0.2532 | 0.4096 | +0.1564 |
| hurt | 2204 | 2205 | sw090a, role 2, 12 | +0.288 | 0 | 0.1025 | 0.2173 | +0.1147 |
| helped | 3132 | 3133 | sw106a, role 2, 9 | +0.118 | 1 | 0.5908 | 0.4600 | −0.1308 |
| helped | 1408 | 1409 | sw078a, role 7, 13 | +0.956 | 1 | 0.1055 | 0.0302 | −0.0753 |
| helped | 1758 | 1760 | sw085a, role 1, 7 | +0.336 | 1 | 0.1605 | 0.0932 | −0.0673 |

## Independent check

[count_direction_check.py](../../experiments/count_direction_check.py) is a standard-library recount. A separate agent wrote it from the plan text alone, without seeing this code. After the corrections it reproduces the case and outcome totals on the development and later dates. It repeats the arithmetic on the same recordings and is not a replication. Both versions once shared the overlap error, so their agreement had not exposed it.

## What this cannot settle

Roles are local labels, not identified animals. The partial annotation cannot prove silence, so a missing start may be an unmarked one. Click count stands in for rhythm type. The seven development dates have been reused by many studies, and the six later dates are spent. The outcome is conditional on a reply within 10 s, so it describes replies that happened, not whether one happens. This is one of 21 tests by one owner on the same data. Treat any nominal success as a lead for new recordings, not as a finding.

## Next decisive test

Freeze the corrected rule and score it once on independent encounters with localized, fully marked voices. For reply tests, include the shared tempo or activity of the preceding minute in the baseline.
