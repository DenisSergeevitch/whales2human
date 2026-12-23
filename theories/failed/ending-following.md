# T-253 · Does the reply copy the caller's final slowdown?

**Retire this lead. The formal verdict stays inconclusive.** Corrected after review: equal-date gain **+0.00091** on seven development dates (positive on 5/7), p = 0.8262 for a shuffled cue and 0.9481 for a rotated one, against the series threshold 0.0024. Six later dates: −0.00730 (3/6).

[@yesetsissenov](https://github.com/yesetsissenov) · [PR #253](https://github.com/DenisSergeevitch/whales2human/pull/253) · [Frozen plan](../../experiments/ending-following-plan.md) · [Replay](../../experiments/README.md#t-253) · Series of 21 tests after [T-240](https://github.com/DenisSergeevitch/whales2human/pull/240)

## The idea

T-240 found that a final slowdown does not bring a reply sooner. It might still shape the reply, if the ending style is matched. **Rival:** Ending shape belongs to the coda types each whale uses, and its own last coda predicts it.

- **Cue.** ln(last gap / median of the earlier gaps) of the cue coda, at least 4 clicks.
- **Outcome.** The same quantity for the reply. Score: mean squared error.
- Full definitions, baseline and decision rule are in the [frozen plan](../../experiments/ending-following-plan.md). The plan and code were committed before any outcome was computed. The code was corrected afterwards, as listed below.

## Corrected after review

The frozen score came first. Review then found errors, and the corrections below were made on 2026-12-22 **after the outcomes were known**. They can withdraw a claim but cannot confirm one. The [frozen report](https://github.com/DenisSergeevitch/whales2human/blob/1ff5684cb4db9f95a20639af0f1b09f7603b4dcb/theories/current/ending-following.md) and [frozen code](https://github.com/DenisSergeevitch/whales2human/blob/1ff5684cb4db9f95a20639af0f1b09f7603b4dcb/experiments/ending_following.py) stay available.

- **Overlapping codas.** The plan excludes cues with another role calling during them. The code missed codas that began before the cue and ended inside it. All overlaps are now excluded, in this script and in the recount, which had repeated the error.
- **Second control.** Each caller's cue sequence is also rotated within its own recording. This keeps recording, role and serial dependence, which the shuffle breaks. Support now needs both.
- **Power claim withdrawn.** The planted-effect check treated outcomes that share the same later onset as independent and reused one cutoff for every simulated data set. It cannot support a detection rate, so `--power` and its numbers are removed. A failure here does not exclude a modest effect.
- **Missing link.** The frozen plan points to a report on the first test of this series that is not in this tree. That test is [PR #240](https://github.com/DenisSergeevitch/whales2human/pull/240). Together with the twenty plans it makes the 21 tests behind the threshold of 0.05/21. The plan itself is unchanged.

| Score | Cases | Gain | Dates better | Coefficient | Shuffle p | Rotation p | Later dates | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen, 2026-12-20 | 980 | +0.00114 | 5/7 | +0.1240 | 0.6314 | not run | −0.00345 (4/6) | inconclusive |
| **Corrected, 2026-12-22** | 531 | +0.00091 | 5/7 | +0.1582 | 0.8262 | 0.9481 | −0.00730 (3/6) | inconclusive |
| Corrected, baseline knows when the recording's marks began | 531 | +0.00112 | 5/7 | +0.1583 | 0.8162 | not run | not run | sensitivity |

## Result

Data: [Sharma et al. dialogue table](../../SOURCES.md#s01-dominica-dialogues). Development counts: `{'calls': 2491, 'eligible': 531, 'no reply within 10 s': 564, 'no valid recipient history or reply': 147, 'other voice already calling': 1208, 'short or invalid gaps': 41}`. Later counts: `{'calls': 592, 'eligible': 155, 'no reply within 10 s': 168, 'no valid recipient history or reply': 35, 'other voice already calling': 226, 'short or invalid gaps': 8}`.

| Tag | Date | Cases | Mean outcome | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw106a | 2014-04-16 | 26 | 0.177 | 0.35090 | 0.36427 | −0.01337 |
| sw114b | 2014-04-24 | 9 | −0.787 | 0.04401 | 0.02967 | +0.01434 |
| sw119a | 2014-04-29 | 5 | −0.445 | 0.05571 | 0.07098 | −0.01527 |
| sw061b | 2015-03-02 | 311 | −0.351 | 0.25444 | 0.24635 | +0.00809 |
| sw078a | 2015-03-19 | 46 | −0.469 | 0.19812 | 0.19585 | +0.00227 |
| sw085a | 2015-03-26 | 88 | −0.289 | 0.47771 | 0.47174 | +0.00597 |
| sw090a | 2015-03-31 | 46 | −0.581 | 0.14630 | 0.14194 | +0.00436 |
| sw091b | later | 41 | −0.219 | 0.04839 | 0.04420 | +0.00419 |
| sw097a | later | 10 | −0.211 | 0.02630 | 0.02135 | +0.00495 |
| sw100b | later | 53 | −0.280 | 0.19471 | 0.19605 | −0.00133 |
| sw115b | later | 7 | 0.004 | 0.20636 | 0.18366 | +0.02269 |
| sw133b | later | 32 | −0.339 | 0.26470 | 0.31185 | −0.04715 |
| sw134a | later | 12 | −0.061 | 0.37827 | 0.40542 | −0.02715 |

- **Equal-date gain** +0.00091, positive on 5/7 development dates. Dropping each date gives −0.00132 to +0.00361.
- **Shuffled cue** (1,000 permutations within date and stratum): median +0.00306, 95th percentile +0.00783. p = 0.8262.
- **Rotated cue** (1,000 rotations within recording and caller): median +0.00308, 95th percentile +0.00532. p = 0.9481.
- **Pooled coefficient** +0.1582 (expected positive).
- **Later dates** (reuse check): −0.00730, positive on 3/6. *Post hoc sensitivity checks, added 2026-12-22 in [#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654):* −0.00960, 2/5 without 1 April 2015, and −0.00645, 1/3 with those dates also joined when at most three days apart. Both use calendar gaps only and do not show that 31 March and 1 April are one encounter: the first has codas of units F and U, the second of unit S, with no identified whale in common. Six dates joined by recorded unit (S, J, A): +0.00246, 2/3. Joined by an identified whale in common: −0.00656, 2/4. All three units were also recorded on development dates ([units and whales by date](../../experiments/README.md#1654-s01-later-dates)). The sign depends on the grouping. The verdict comes from the development dates and stays.

**Reading.** The gain is smaller than the median gain from a shuffled cue (+0.00306) or a rotated one (+0.00308). Whatever the model picks up belongs to the date or recording, not to the paired coda. Later dates lost.

## Individual cases

Held-out cases where adding the cue changed the loss most, at most one per date. Rows count the header as 1. Negative means a better forecast. Every role is a local label, so which animal called, and whether it heard the cue, is unresolved in all of them.

| Cue | Row | Reply row | Tag, role, clicks | Cue value | Outcome | Baseline loss | With cue | Change |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| hurt | 3222 | 3223 | sw106a, role 2, 23 | +1.278 | −0.967 | 0.7461 | 1.3334 | +0.5872 |
| hurt | 1761 | 1762 | sw085a, role 1, 5 | −0.716 | 1.594 | 0.8287 | 1.1472 | +0.3185 |
| hurt | 2204 | 2205 | sw090a, role 2, 12 | +0.582 | −0.756 | 0.9466 | 1.1503 | +0.2037 |
| helped | 1758 | 1760 | sw085a, role 1, 7 | +0.316 | 1.522 | 4.2509 | 3.6315 | −0.6194 |
| helped | 51 | 52 | sw061b, role 1, 19 | +1.511 | 1.241 | 1.8005 | 1.3397 | −0.4608 |
| helped | 1408 | 1409 | sw078a, role 7, 13 | +0.820 | 0.397 | 1.0352 | 0.6605 | −0.3747 |

## Independent check

[ending_following_check.py](../../experiments/ending_following_check.py) is a standard-library recount. A separate agent wrote it from the plan text alone, without seeing this code. After the corrections it finds 536 development replies with a defined outcome. This analysis scores 531, because the recipient's own last coda also needs four clicks with valid gaps. Later dates match (155). It repeats the arithmetic on the same recordings and is not a replication. Both versions once shared the overlap error, so their agreement had not exposed it.

## What this cannot settle

Roles are local labels, not identified animals. The partial annotation cannot prove silence, so a missing start may be an unmarked one. Click count stands in for rhythm type. The seven development dates have been reused by many studies, and the six later dates are spent. The outcome is conditional on a reply within 10 s, so it describes replies that happened, not whether one happens. This is one of 21 tests by one owner on the same data. Treat any nominal success as a lead for new recordings, not as a finding.

## What would reopen it

Independent encounters with localized, continuously marked voices, scored once with the corrected rule. The baseline must know when the marks begin.
