# T-252 · Does the caller's coda type help predict the type of the reply?

**Retire this cue.** Corrected after review: equal-date gain **−0.00066** on seven development dates (positive on 4/7), p = 0.1419 for a shuffled cue and 0.3167 for a rotated one, against the series threshold 0.0024. Six later dates: +0.00654 (3/6).

[@yesetsissenov](https://github.com/yesetsissenov) · [PR #252](https://github.com/DenisSergeevitch/whales2human/pull/252) · [Frozen plan](../../experiments/cross-transition-plan.md) · [Replay](../../experiments/README.md#t-252) · Series of 21 tests after [T-240](https://github.com/DenisSergeevitch/whales2human/pull/240)

## The idea

If coda types work as an exchange, the caller's type should help predict which type comes back. **Rival:** Each whale's next type follows its own last type. The caller's type matters only through what both already share.

- **Cue.** Click-count class of the cue coda (≤3, 4, 5, 6–9, ≥10).
- **Outcome.** Click-count class of the reply. Score: multiclass Brier.
- Full definitions, baseline and decision rule are in the [frozen plan](../../experiments/cross-transition-plan.md). The plan and code were committed before any outcome was computed. The code was corrected afterwards, as listed below.

## Corrected after review

The frozen score came first. Review then found errors, and the corrections below were made on 2026-12-22 **after the outcomes were known**. They can withdraw a claim but cannot confirm one. The [frozen report](https://github.com/DenisSergeevitch/whales2human/blob/30304d52328695a6857016591c9c1f41ba9ce914/theories/failed/cross-transition.md) and [frozen code](https://github.com/DenisSergeevitch/whales2human/blob/30304d52328695a6857016591c9c1f41ba9ce914/experiments/cross_transition.py) stay available.

- **Overlapping codas.** The plan excludes cues with another role calling during them. The code missed codas that began before the cue and ended inside it. All overlaps are now excluded, in this script and in the recount, which had repeated the error.
- **Cohort.** The plan asks for valid gaps on the cue only. The code also dropped replies and histories shorter than three clicks, although only their click counts are used. They are now kept.
- **Shuffle.** The cue is now permuted within date and the recipient's last click-count class, which keeps its link to the recipient's history.
- **Second control.** Each caller's cue sequence is also rotated within its own recording. This keeps recording, role and serial dependence, which the shuffle breaks. Support now needs both.
- **Power claim withdrawn.** The planted-effect check treated outcomes that share the same later onset as independent and reused one cutoff for every simulated data set. It cannot support a detection rate, so `--power` and its numbers are removed. A failure here does not exclude a modest effect.
- **Missing link.** The frozen plan points to a report on the first test of this series that is not in this tree. That test is [PR #240](https://github.com/DenisSergeevitch/whales2human/pull/240). Together with the twenty plans it makes the 21 tests behind the threshold of 0.05/21. The plan itself is unchanged.

| Score | Cases | Gain | Dates better | Coefficient | Shuffle p | Rotation p | Later dates | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen, 2026-12-20 | 1,018 | −0.00488 | 2/7 | none (table) | 0.2677 | not run | −0.00503 (2/6) | fail |
| **Corrected, 2026-12-22** | 561 | −0.00066 | 4/7 | none (table) | 0.1419 | 0.3167 | +0.00654 (3/6) | fail |

## Result

Data: [Sharma et al. dialogue table](../../SOURCES.md#s01-dominica-dialogues). Development counts: `{'calls': 2491, 'eligible': 561, 'no recipient history': 132, 'no reply within 10 s': 569, 'other voice already calling': 1222, 'short or invalid gaps': 7}`. Later counts: `{'calls': 592, 'eligible': 163, 'no recipient history': 32, 'no reply within 10 s': 168, 'other voice already calling': 228, 'short or invalid gaps': 1}`.

| Tag | Date | Cases | Mean class | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw106a | 2014-04-16 | 26 | 2.462 | 0.83365 | 0.83345 | +0.00020 |
| sw114b | 2014-04-24 | 9 | 2.000 | 0.03357 | 0.02738 | +0.00619 |
| sw119a | 2014-04-29 | 8 | 1.750 | 0.30182 | 0.30981 | −0.00799 |
| sw061b | 2015-03-02 | 336 | 1.914 | 0.49191 | 0.50966 | −0.01775 |
| sw078a | 2015-03-19 | 46 | 2.283 | 0.26720 | 0.25056 | +0.01664 |
| sw085a | 2015-03-26 | 89 | 2.303 | 0.30635 | 0.31723 | −0.01089 |
| sw090a | 2015-03-31 | 47 | 2.043 | 0.14500 | 0.13599 | +0.00901 |
| sw091b | later | 41 | 2.024 | 0.07947 | 0.07617 | +0.00330 |
| sw097a | later | 10 | 2.000 | 0.07067 | 0.07295 | −0.00228 |
| sw100b | later | 53 | 2.321 | 0.38466 | 0.37562 | +0.00904 |
| sw115b | later | 15 | 1.533 | 0.42010 | 0.42104 | −0.00093 |
| sw133b | later | 32 | 2.344 | 0.25339 | 0.26857 | −0.01518 |
| sw134a | later | 12 | 2.500 | 0.39842 | 0.35312 | +0.04530 |

- **Equal-date gain** −0.00066, positive on 4/7 development dates. Dropping each date gives −0.00354 to +0.00219.
- **Shuffled cue** (1,000 permutations within date and stratum): median −0.00609, 95th percentile +0.00222. p = 0.1419.
- **Rotated cue** (1,000 rotations within recording and caller): median −0.00325, 95th percentile +0.00563. p = 0.3167.
- **Later dates** (reuse check): +0.00654, positive on 3/6. *Post hoc sensitivity checks, added 2026-12-22 in [#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654):* +0.00719, 2/5 without 1 April 2015, and +0.00254, 2/3 with those dates also joined when at most three days apart. Both use calendar gaps only and do not show that 31 March and 1 April are one encounter: the first has codas of units F and U, the second of unit S, with no identified whale in common. Six dates joined by recorded unit (S, J, A): +0.00227, 2/3. Joined by an identified whale in common: +0.00046, 2/4. All three units were also recorded on development dates ([units and whales by date](../../experiments/README.md#1654-s01-later-dates)). The verdict comes from the development dates and stays.

**Reading.** A table that also knew the caller's type did not forecast the reply type better than the recipient's own transitions on the development dates. The loss is small once short replies are kept and overlaps removed, and the later-date gain comes from a failed rule.

## Individual cases

Held-out cases where adding the cue changed the loss most, at most one per date. Rows count the header as 1. Negative means a better forecast. Every role is a local label, so which animal called, and whether it heard the cue, is unresolved in all of them.

| Cue | Row | Reply row | Tag, role, clicks | Cue value | Outcome | Baseline loss | With cue | Change |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| hurt | 1840 | 1841 | sw085a, role 1, 9 | +3.000 | 2 | 0.4336 | 0.9222 | +0.4886 |
| hurt | 3222 | 3223 | sw106a, role 2, 23 | +4.000 | 2 | 1.1355 | 1.5970 | +0.4615 |
| hurt | 171 | 172 | sw061b, role 2, 5 | +2.000 | 2 | 0.8395 | 1.2687 | +0.4292 |
| helped | 3132 | 3133 | sw106a, role 2, 9 | +3.000 | 3 | 0.8455 | 0.3980 | −0.4475 |
| helped | 416 | 417 | sw061b, role 4, 4 | +1.000 | 3 | 1.1235 | 0.7802 | −0.3433 |
| helped | 1288 | 1289 | sw078a, role 3, 9 | +3.000 | 3 | 0.8222 | 0.5052 | −0.3170 |

## Independent check

[cross_transition_check.py](../../experiments/cross_transition_check.py) is a standard-library recount. A separate agent wrote it from the plan text alone, without seeing this code. After the corrections it reproduces the case and outcome totals on the development and later dates. It repeats the arithmetic on the same recordings and is not a replication. Both versions once shared the overlap error, so their agreement had not exposed it.

## What this cannot settle

Roles are local labels, not identified animals. The partial annotation cannot prove silence, so a missing start may be an unmarked one. Click count stands in for rhythm type. The seven development dates have been reused by many studies, and the six later dates are spent. The outcome is conditional on a reply within 10 s, so it describes replies that happened, not whether one happens. This is one of 21 tests by one owner on the same data. Treat any nominal success as a lead for new recordings, not as a finding.

## Next decisive test

Freeze the corrected rule and score it once on independent encounters with localized, fully marked voices. For reply tests, include the shared tempo or activity of the preceding minute in the baseline.
