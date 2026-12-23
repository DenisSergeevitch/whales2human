# T-264 · Is a regular coda answered with a regular coda?

**Retire this cue.** Corrected after review: equal-date gain **−0.00010** on seven development dates (positive on 5/7), p = 0.3067 for a shuffled cue and 0.7802 for a rotated one, against the series threshold 0.0024. Six later dates: +0.00053 (5/6).

[@yesetsissenov](https://github.com/yesetsissenov) · [PR #264](https://github.com/DenisSergeevitch/whales2human/pull/264) · [Frozen plan](../../experiments/regularity-following-plan.md) · [Replay](../../experiments/README.md#t-264) · Series of 21 tests after [T-240](https://github.com/DenisSergeevitch/whales2human/pull/240)

## The idea

Regular versus patterned rhythm could be matched between whales, apart from click count. **Rival:** Regularity is a fixed property of the recipient's own repertoire.

- **Cue.** CV of the cue coda's gaps, at least 4 clicks.
- **Outcome.** CV of the reply's gaps. Score: mean squared error.
- Full definitions, baseline and decision rule are in the [frozen plan](../../experiments/regularity-following-plan.md). The plan and code were committed before any outcome was computed. The code was corrected afterwards, as listed below.

## Corrected after review

The frozen score came first. Review then found errors, and the corrections below were made on 2026-12-22 **after the outcomes were known**. They can withdraw a claim but cannot confirm one. The [frozen report](https://github.com/DenisSergeevitch/whales2human/blob/7ae6effae30b57815fca0ff55e18b39c01e12192/theories/failed/regularity-following.md) and [frozen code](https://github.com/DenisSergeevitch/whales2human/blob/7ae6effae30b57815fca0ff55e18b39c01e12192/experiments/regularity_following.py) stay available.

- **Overlapping codas.** The plan excludes cues with another role calling during them. The code missed codas that began before the cue and ended inside it. All overlaps are now excluded, in this script and in the recount, which had repeated the error.
- **Second control.** Each caller's cue sequence is also rotated within its own recording. This keeps recording, role and serial dependence, which the shuffle breaks. Support now needs both.
- **Power claim withdrawn.** The planted-effect check treated outcomes that share the same later onset as independent and reused one cutoff for every simulated data set. It cannot support a detection rate, so `--power` and its numbers are removed. A failure here does not exclude a modest effect.
- **Missing link.** The frozen plan points to a report on the first test of this series that is not in this tree. That test is [PR #240](https://github.com/DenisSergeevitch/whales2human/pull/240). Together with the twenty plans it makes the 21 tests behind the threshold of 0.05/21. The plan itself is unchanged.

| Score | Cases | Gain | Dates better | Coefficient | Shuffle p | Rotation p | Later dates | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen, 2026-12-20 | 980 | −0.00001 | 5/7 | +0.0435 | 0.1379 | not run | +0.00047 (5/6) | fail |
| **Corrected, 2026-12-22** | 531 | −0.00010 | 5/7 | +0.0686 | 0.3067 | 0.7802 | +0.00053 (5/6) | fail |
| Corrected, baseline knows when the recording's marks began | 531 | −0.00010 | 5/7 | +0.0683 | 0.2857 | not run | not run | sensitivity |

## Result

Data: [Sharma et al. dialogue table](../../SOURCES.md#s01-dominica-dialogues). Development counts: `{'calls': 2491, 'eligible': 531, 'no reply within 10 s': 564, 'no valid recipient history or reply': 147, 'other voice already calling': 1208, 'short or invalid gaps': 41}`. Later counts: `{'calls': 592, 'eligible': 155, 'no reply within 10 s': 168, 'no valid recipient history or reply': 35, 'other voice already calling': 226, 'short or invalid gaps': 8}`.

| Tag | Date | Cases | Mean outcome | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw106a | 2014-04-16 | 26 | 0.186 | 0.04345 | 0.04332 | +0.00013 |
| sw114b | 2014-04-24 | 9 | 0.393 | 0.00164 | 0.00112 | +0.00052 |
| sw119a | 2014-04-29 | 5 | 0.235 | 0.00551 | 0.00562 | −0.00011 |
| sw061b | 2015-03-02 | 311 | 0.291 | 0.02597 | 0.02835 | −0.00238 |
| sw078a | 2015-03-19 | 46 | 0.390 | 0.01207 | 0.01162 | +0.00046 |
| sw085a | 2015-03-26 | 88 | 0.373 | 0.01518 | 0.01481 | +0.00037 |
| sw090a | 2015-03-31 | 46 | 0.330 | 0.00909 | 0.00880 | +0.00029 |
| sw091b | later | 41 | 0.142 | 0.00878 | 0.00770 | +0.00108 |
| sw097a | later | 10 | 0.134 | 0.00460 | 0.00377 | +0.00083 |
| sw100b | later | 53 | 0.258 | 0.00880 | 0.00847 | +0.00033 |
| sw115b | later | 7 | 0.169 | 0.00431 | 0.00352 | +0.00079 |
| sw133b | later | 32 | 0.316 | 0.00955 | 0.00929 | +0.00026 |
| sw134a | later | 12 | 0.278 | 0.01282 | 0.01296 | −0.00013 |

- **Equal-date gain** −0.00010, positive on 5/7 development dates. Dropping each date gives −0.00021 to +0.00027.
- **Shuffled cue** (1,000 permutations within date and stratum): median −0.00015, 95th percentile −0.00000. p = 0.3067.
- **Rotated cue** (1,000 rotations within recording and caller): median −0.00001, 95th percentile +0.00019. p = 0.7802.
- **Pooled coefficient** +0.0686 (expected positive).
- **Later dates** (reuse check): +0.00053, positive on 5/6. *Post hoc sensitivity checks, added 2026-12-22 in [#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654):* +0.00042, 4/5 without 1 April 2015, and +0.00045, 3/3 with those dates also joined when at most three days apart. Both use calendar gaps only and do not show that 31 March and 1 April are one encounter: the first has codas of units F and U, the second of unit S, with no identified whale in common. Six dates joined by recorded unit (S, J, A): +0.00069, 3/3. Joined by an identified whale in common: +0.00058, 4/4. All three units were also recorded on development dates ([units and whales by date](../../experiments/README.md#1654-s01-later-dates)). The verdict comes from the development dates and stays.

**Reading.** The cue's regularity did not improve the forecast of the reply's regularity beyond the recipient's own last coda.

## Individual cases

Held-out cases where adding the cue changed the loss most, at most one per date. Rows count the header as 1. Negative means a better forecast. Every role is a local label, so which animal called, and whether it heard the cue, is unresolved in all of them.

| Cue | Row | Reply row | Tag, role, clicks | Cue value | Outcome | Baseline loss | With cue | Change |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| hurt | 403 | 404 | sw061b, role 4, 4 | +0.021 | 0.585 | 0.1659 | 0.2387 | +0.0728 |
| hurt | 3210 | 3213 | sw106a, role 1, 4 | +0.013 | 0.707 | 0.2938 | 0.3156 | +0.0217 |
| hurt | 1992 | 1994 | sw090a, role 1, 5 | +0.040 | 0.349 | 0.0337 | 0.0390 | +0.0054 |
| helped | 50 | 52 | sw061b, role 1, 18 | +0.635 | 0.665 | 0.2089 | 0.1232 | −0.0856 |
| helped | 1408 | 1409 | sw078a, role 7, 13 | +0.786 | 0.567 | 0.0396 | 0.0296 | −0.0100 |
| helped | 1988 | 1989 | sw090a, role 2, 5 | +0.049 | 0.020 | 0.1127 | 0.1048 | −0.0080 |

## Independent check

[regularity_following_check.py](../../experiments/regularity_following_check.py) is a standard-library recount. A separate agent wrote it from the plan text alone, without seeing this code. After the corrections it finds 536 development replies with a defined outcome. This analysis scores 531, because the recipient's own last coda also needs four clicks with valid gaps. Later dates match (155). It repeats the arithmetic on the same recordings and is not a replication. Both versions once shared the overlap error, so their agreement had not exposed it.

## What this cannot settle

Roles are local labels, not identified animals. The partial annotation cannot prove silence, so a missing start may be an unmarked one. Click count stands in for rhythm type. The seven development dates have been reused by many studies, and the six later dates are spent. The outcome is conditional on a reply within 10 s, so it describes replies that happened, not whether one happens. This is one of 21 tests by one owner on the same data. Treat any nominal success as a lead for new recordings, not as a finding.

## Next decisive test

Freeze the corrected rule and score it once on independent encounters with localized, fully marked voices. For reply tests, include the shared tempo or activity of the preceding minute in the baseline.
