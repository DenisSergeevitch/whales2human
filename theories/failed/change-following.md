# T-250 · When a whale lengthens its coda, does the reply lengthen too?

**Retire this cue.** Corrected after review: equal-date gain **−0.00001** on seven development dates (positive on 5/7), p = 0.2268 for a shuffled cue and 0.3746 for a rotated one, against the series threshold 0.0024. Six later dates: −0.00006 (2/6).

[@yesetsissenov](https://github.com/yesetsissenov) · [PR #250](https://github.com/DenisSergeevitch/whales2human/pull/250) · [Frozen plan](../../experiments/change-following-plan.md) · [Replay](../../experiments/README.md#t-250) · Series of 21 tests after [T-240](https://github.com/DenisSergeevitch/whales2human/pull/240)

## The idea

Rather than matching a level, the recipient might follow the direction of change. **Rival:** Changes regress to each whale's own mean, and shared drift comes from the exchange as a whole.

- **Cue.** ln(cue duration / caller's previous coda duration within 60 s).
- **Outcome.** ln(reply duration / recipient's last coda duration). Score: mean squared error.
- Full definitions, baseline and decision rule are in the [frozen plan](../../experiments/change-following-plan.md). The plan and code were committed before any outcome was computed. The code was corrected afterwards, as listed below.

## Corrected after review

The frozen score came first. Review then found errors, and the corrections below were made on 2026-12-22 **after the outcomes were known**. They can withdraw a claim but cannot confirm one. The [frozen report](https://github.com/DenisSergeevitch/whales2human/blob/ed5c531fd6b6d2515b4ba85145e6f109db240896/theories/failed/change-following.md) and [frozen code](https://github.com/DenisSergeevitch/whales2human/blob/ed5c531fd6b6d2515b4ba85145e6f109db240896/experiments/change_following.py) stay available.

- **Overlapping codas.** The plan excludes cues with another role calling during them. The code missed codas that began before the cue and ended inside it. All overlaps are now excluded, in this script and in the recount, which had repeated the error.
- **Second control.** Each caller's cue sequence is also rotated within its own recording. This keeps recording, role and serial dependence, which the shuffle breaks. Support now needs both.
- **Power claim withdrawn.** The planted-effect check treated outcomes that share the same later onset as independent and reused one cutoff for every simulated data set. It cannot support a detection rate, so `--power` and its numbers are removed. A failure here does not exclude a modest effect.
- **Missing link.** The frozen plan points to a report on the first test of this series that is not in this tree. That test is [PR #240](https://github.com/DenisSergeevitch/whales2human/pull/240). Together with the twenty plans it makes the 21 tests behind the threshold of 0.05/21. The plan itself is unchanged.

| Score | Cases | Gain | Dates better | Coefficient | Shuffle p | Rotation p | Later dates | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen, 2026-12-20 | 939 | −0.00005 | 5/7 | +0.0122 | 0.4036 | not run | −0.00004 (2/6) | fail |
| **Corrected, 2026-12-22** | 515 | −0.00001 | 5/7 | +0.0168 | 0.2268 | 0.3746 | −0.00006 (2/6) | fail |
| Corrected, baseline knows when the recording's marks began | 515 | +0.00001 | 5/7 | +0.0139 | 0.2258 | not run | not run | sensitivity |

## Result

Data: [Sharma et al. dialogue table](../../SOURCES.md#s01-dominica-dialogues). Development counts: `{'calls': 2491, 'eligible': 515, 'no caller history': 44, 'no reply within 10 s': 569, 'no valid recipient history or reply': 134, 'other voice already calling': 1222, 'short or invalid gaps': 7}`. Later counts: `{'calls': 592, 'eligible': 149, 'no caller history': 14, 'no reply within 10 s': 168, 'no valid recipient history or reply': 32, 'other voice already calling': 228, 'short or invalid gaps': 1}`.

| Tag | Date | Cases | Mean outcome | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw106a | 2014-04-16 | 23 | 0.084 | 0.11704 | 0.11805 | −0.00101 |
| sw114b | 2014-04-24 | 9 | −0.018 | 0.00463 | 0.00455 | +0.00007 |
| sw119a | 2014-04-29 | 6 | 0.670 | 1.53202 | 1.53128 | +0.00073 |
| sw061b | 2015-03-02 | 312 | 0.021 | 0.09517 | 0.09518 | −0.00001 |
| sw078a | 2015-03-19 | 44 | 0.097 | 0.04827 | 0.04826 | +0.00001 |
| sw085a | 2015-03-26 | 81 | 0.042 | 0.02939 | 0.02935 | +0.00004 |
| sw090a | 2015-03-31 | 40 | 0.051 | 0.06939 | 0.06933 | +0.00006 |
| sw091b | later | 38 | 0.003 | 0.01443 | 0.01453 | −0.00011 |
| sw097a | later | 8 | −0.021 | 0.01339 | 0.01342 | −0.00004 |
| sw100b | later | 48 | −0.085 | 0.10323 | 0.10280 | +0.00044 |
| sw115b | later | 12 | −0.008 | 0.00825 | 0.00827 | −0.00002 |
| sw133b | later | 32 | −0.005 | 0.11833 | 0.11914 | −0.00082 |
| sw134a | later | 11 | 0.027 | 0.01235 | 0.01218 | +0.00017 |

- **Equal-date gain** −0.00001, positive on 5/7 development dates. Dropping each date gives −0.00014 to +0.00015.
- **Shuffled cue** (1,000 permutations within date and stratum): median −0.00056, 95th percentile +0.00560. p = 0.2268.
- **Rotated cue** (1,000 rotations within recording and caller): median −0.00012, 95th percentile +0.00095. p = 0.3746.
- **Pooled coefficient** +0.0168 (expected positive).
- **Later dates** (reuse check): −0.00006, positive on 2/6. *Post hoc sensitivity checks, added 2026-12-22 in [#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654):* −0.00005, 2/5 without 1 April 2015, and −0.00007, 1/3 with those dates also joined when at most three days apart. Both use calendar gaps only and do not show that 31 March and 1 April are one encounter: the first has codas of units F and U, the second of unit S, with no identified whale in common. Six dates joined by recorded unit (S, J, A): −0.00005, 0/3. Joined by an identified whale in common: −0.00014, 1/4. All three units were also recorded on development dates ([units and whales by date](../../experiments/README.md#1654-s01-later-dates)). The verdict comes from the development dates and stays.

**Reading.** The caller's change in length did not improve the forecast of the recipient's change. This is a failed forecast, not evidence that lengthening or shortening is never passed on.

## Individual cases

Held-out cases where adding the cue changed the loss most, at most one per date. Rows count the header as 1. Negative means a better forecast. Every role is a local label, so which animal called, and whether it heard the cue, is unresolved in all of them.

| Cue | Row | Reply row | Tag, role, clicks | Cue value | Outcome | Baseline loss | With cue | Change |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| hurt | 1097 | 1098 | sw061b, role 2, 5 | +0.662 | −0.784 | 0.7495 | 0.7842 | +0.0347 |
| hurt | 3145 | 3147 | sw106a, role 2, 5 | −0.319 | 1.038 | 0.8401 | 0.8570 | +0.0169 |
| hurt | 2204 | 2205 | sw090a, role 2, 12 | −0.668 | 0.507 | 0.2705 | 0.2729 | +0.0024 |
| helped | 923 | 924 | sw061b, role 2, 5 | −0.620 | −0.678 | 0.6821 | 0.6492 | −0.0329 |
| helped | 3142 | 3143 | sw106a, role 2, 4 | −0.328 | −0.261 | 0.0721 | 0.0669 | −0.0051 |
| helped | 1801 | 1803 | sw085a, role 2, 5 | +0.453 | 0.411 | 0.1563 | 0.1517 | −0.0046 |

## Independent check

[change_following_check.py](../../experiments/change_following_check.py) is a standard-library recount. A separate agent wrote it from the plan text alone, without seeing this code. After the corrections it counts 517 development cues, 515 of them with a defined outcome, which are the 515 scored here. Later dates match (149). It repeats the arithmetic on the same recordings and is not a replication. Both versions once shared the overlap error, so their agreement had not exposed it.

## What this cannot settle

Roles are local labels, not identified animals. The partial annotation cannot prove silence, so a missing start may be an unmarked one. Click count stands in for rhythm type. The seven development dates have been reused by many studies, and the six later dates are spent. The outcome is conditional on a reply within 10 s, so it describes replies that happened, not whether one happens. This is one of 21 tests by one owner on the same data. Treat any nominal success as a lead for new recordings, not as a finding.

## Next decisive test

Freeze the corrected rule and score it once on independent encounters with localized, fully marked voices. For reply tests, include the shared tempo or activity of the preceding minute in the baseline.
