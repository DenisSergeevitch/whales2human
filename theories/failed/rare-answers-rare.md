# T-261 · Is an uncommon coda answered with an uncommon coda?

**Retire this lead. The formal verdict stays inconclusive.** Corrected after review: equal-date gain **+0.00088** on seven development dates (positive on 6/7), p = 0.2647 for a shuffled cue and 0.2318 for a rotated one, against the series threshold 0.0024. Six later dates: −0.00190 (2/6).

[@yesetsissenov](https://github.com/yesetsissenov) · [PR #261](https://github.com/DenisSergeevitch/whales2human/pull/261) · [Frozen plan](../../experiments/rare-answers-rare-plan.md) · [Replay](../../experiments/README.md#t-261) · Series of 21 tests after [T-240](https://github.com/DenisSergeevitch/whales2human/pull/240)

## The idea

Unusual calls could prompt unusual answers, if types carry meaning between whales. **Rival:** Some recipients and moments use rare types more often, and the recipient's last coda already shows it.

- **Cue.** −ln(share of the cue's click count on the other development dates).
- **Outcome.** The reply's click count has a share below 10% on the other development dates.
- Full definitions, baseline and decision rule are in the [frozen plan](../../experiments/rare-answers-rare-plan.md). The plan and code were committed before any outcome was computed. The code was corrected afterwards, as listed below.

## Corrected after review

The frozen score came first. Review then found errors, and the corrections below were made on 2026-12-22 **after the outcomes were known**. They can withdraw a claim but cannot confirm one. The [frozen report](https://github.com/DenisSergeevitch/whales2human/blob/32490d9ae4efb729b9f57207bdf0f80231d7b4cc/theories/current/rare-answers-rare.md) and [frozen code](https://github.com/DenisSergeevitch/whales2human/blob/32490d9ae4efb729b9f57207bdf0f80231d7b4cc/experiments/rare_answers_rare.py) stay available.

- **Overlapping codas.** The plan excludes cues with another role calling during them. The code missed codas that began before the cue and ended inside it. All overlaps are now excluded, in this script and in the recount, which had repeated the error.
- **Cohort.** The plan asks for valid gaps on the cue only. The code also dropped replies and histories shorter than three clicks, although only their click counts are used. They are now kept.
- **Leak between folds.** Click-count shares for training cases included the held-out date. They are now relearned in every fold without it.
- **Shuffle.** The cue is now permuted within date and the recipient's last click-count class, which keeps its link to the recipient's history.
- **Second control.** Each caller's cue sequence is also rotated within its own recording. This keeps recording, role and serial dependence, which the shuffle breaks. Support now needs both.
- **Power claim withdrawn.** The planted-effect check treated outcomes that share the same later onset as independent and reused one cutoff for every simulated data set. It cannot support a detection rate, so `--power` and its numbers are removed. A failure here does not exclude a modest effect.
- **Missing link.** The frozen plan points to a report on the first test of this series that is not in this tree. That test is [PR #240](https://github.com/DenisSergeevitch/whales2human/pull/240). Together with the twenty plans it makes the 21 tests behind the threshold of 0.05/21. The plan itself is unchanged.

| Score | Cases | Gain | Dates better | Coefficient | Shuffle p | Rotation p | Later dates | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen, 2026-12-20 | 1,018 | +0.00147 | 7/7 | +0.0780 | 0.5984 | not run | −0.00082 (2/6) | inconclusive |
| **Corrected, 2026-12-22** | 561 | +0.00088 | 6/7 | +0.0679 | 0.2647 | 0.2318 | −0.00190 (2/6) | inconclusive |
| Corrected, baseline knows when the recording's marks began | 561 | +0.00084 | 6/7 | +0.0676 | 0.2488 | not run | not run | sensitivity |

## Result

Data: [Sharma et al. dialogue table](../../SOURCES.md#s01-dominica-dialogues). Development counts: `{'calls': 2491, 'eligible': 561, 'no recipient history': 132, 'no reply within 10 s': 569, 'other voice already calling': 1222, 'short or invalid gaps': 7}`. Later counts: `{'calls': 592, 'eligible': 163, 'no recipient history': 32, 'no reply within 10 s': 168, 'other voice already calling': 228, 'short or invalid gaps': 1}`.

| Tag | Date | Cases | Outcome = 1 | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw106a | 2014-04-16 | 26 | 18 | 0.28792 | 0.29163 | −0.00371 |
| sw114b | 2014-04-24 | 9 | 0 | 0.01371 | 0.01255 | +0.00116 |
| sw119a | 2014-04-29 | 8 | 1 | 0.14514 | 0.14046 | +0.00469 |
| sw061b | 2015-03-02 | 336 | 117 | 0.18294 | 0.18091 | +0.00203 |
| sw078a | 2015-03-19 | 46 | 10 | 0.10599 | 0.10525 | +0.00074 |
| sw085a | 2015-03-26 | 89 | 16 | 0.13601 | 0.13532 | +0.00069 |
| sw090a | 2015-03-31 | 47 | 4 | 0.08415 | 0.08363 | +0.00052 |
| sw091b | later | 41 | 1 | 0.04294 | 0.04140 | +0.00154 |
| sw097a | later | 10 | 0 | 0.02853 | 0.02551 | +0.00302 |
| sw100b | later | 53 | 17 | 0.12894 | 0.13005 | −0.00110 |
| sw115b | later | 15 | 6 | 0.11895 | 0.12334 | −0.00439 |
| sw133b | later | 32 | 6 | 0.11588 | 0.12144 | −0.00556 |
| sw134a | later | 12 | 4 | 0.10711 | 0.11203 | −0.00492 |

- **Equal-date gain** +0.00088, positive on 6/7 development dates. Dropping each date gives +0.00024 to +0.00164.
- **Shuffled cue** (1,000 permutations within date and stratum): median −0.00004, 95th percentile +0.00299. p = 0.2647.
- **Rotated cue** (1,000 rotations within recording and caller): median +0.00021, 95th percentile +0.00205. p = 0.2318.
- **Pooled coefficient** +0.0679 (expected positive).
- **Later dates** (reuse check): −0.00190, positive on 2/6. *Post hoc sensitivity checks, added 2026-12-22 in [#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654):* −0.00259, 1/5 without 1 April 2015, and −0.00341, 0/3 with those dates also joined when at most three days apart. Both use calendar gaps only and do not show that 31 March and 1 April are one encounter: the first has codas of units F and U, the second of unit S, with no identified whale in common. Six dates joined by recorded unit (S, J, A): −0.00187, 1/3. Joined by an identified whale in common: −0.00248, 1/4. All three units were also recorded on development dates ([units and whales by date](../../experiments/README.md#1654-s01-later-dates)). The verdict comes from the development dates and stays.

**Reading.** The gain is within the range of shuffled and rotated cues (p = 0.26 and 0.23), and later dates lost. The formal verdict stays inconclusive, but nothing here is worth reserving new recordings for.

## Individual cases

Held-out cases where adding the cue changed the loss most, at most one per date. Rows count the header as 1. Negative means a better forecast. Every role is a local label, so which animal called, and whether it heard the cue, is unresolved in all of them.

| Cue | Row | Reply row | Tag, role, clicks | Cue value | Outcome | Baseline loss | With cue | Change |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| hurt | 256 | 257 | sw061b, role 2, 3 | +5.998 | 0 | 0.2610 | 0.3535 | +0.0925 |
| hurt | 3222 | 3223 | sw106a, role 2, 23 | +7.777 | 0 | 0.3269 | 0.4147 | +0.0878 |
| hurt | 2204 | 2205 | sw090a, role 2, 12 | +5.885 | 0 | 0.3733 | 0.4426 | +0.0693 |
| helped | 252 | 254 | sw061b, role 2, 3 | +5.998 | 1 | 0.7339 | 0.6413 | −0.0926 |
| helped | 1408 | 1409 | sw078a, role 7, 13 | +6.645 | 1 | 0.7124 | 0.6362 | −0.0762 |
| helped | 1758 | 1760 | sw085a, role 1, 7 | +3.867 | 1 | 0.4330 | 0.3844 | −0.0486 |

## Independent check

[rare_answers_rare_check.py](../../experiments/rare_answers_rare_check.py) is a standard-library recount. A separate agent wrote it from the plan text alone, without seeing this code. After the corrections it reproduces the case and outcome totals on the development and later dates. It repeats the arithmetic on the same recordings and is not a replication. Both versions once shared the overlap error, so their agreement had not exposed it.

## What this cannot settle

Roles are local labels, not identified animals. The partial annotation cannot prove silence, so a missing start may be an unmarked one. Click count stands in for rhythm type. The seven development dates have been reused by many studies, and the six later dates are spent. The outcome is conditional on a reply within 10 s, so it describes replies that happened, not whether one happens. This is one of 21 tests by one owner on the same data. Treat any nominal success as a lead for new recordings, not as a finding.

## What would reopen it

Independent encounters with localized, continuously marked voices, scored once with the corrected rule. The baseline must know when the marks begin.
