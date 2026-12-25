# T-257 · When a whale copies the other's coda type, does the other repeat it?

**Retire this cue.** Corrected after review: equal-date gain **−0.00080** on seven development dates (positive on 5/7), p = 0.9021 for a shuffled cue and 0.8092 for a rotated one, against the series threshold 0.0024. Six later dates: +0.00019 (4/6).

[@yesetsissenov](https://github.com/yesetsissenov) · [PR #257](https://github.com/DenisSergeevitch/whales2human/pull/257) · [Frozen plan](../../experiments/matched-repeats-plan.md) · [Replay](../../experiments/README.md#t-257) · Series of 21 tests after [T-240](https://github.com/DenisSergeevitch/whales2human/pull/240)

## The idea

Being matched could reinforce the matched type, as with mutual imitation. **Rival:** Recipients repeat their own type at a stable rate (#168, #204). Matching only happens when both are already using a common type.

- **Cue.** 1 if the cue's click count equals the recipient's last coda, else 0.
- **Outcome.** The recipient's reply repeats the click count of its own last coda.
- Full definitions, baseline and decision rule are in the [frozen plan](../../experiments/matched-repeats-plan.md). The plan and code were committed before any outcome was computed. The code was corrected afterwards, as listed below.

## Corrected after review

The frozen score came first. Review then found errors, and the corrections below were made on 2026-12-22 **after the outcomes were known**. They can withdraw a claim but cannot confirm one. The [frozen report](https://github.com/DenisSergeevitch/whales2human/blob/70e4cfde87de8a34b418362d4693513fbe250a1a/theories/failed/matched-repeats.md) and [frozen code](https://github.com/DenisSergeevitch/whales2human/blob/70e4cfde87de8a34b418362d4693513fbe250a1a/experiments/matched_repeats.py) stay available.

- **Overlapping codas.** The plan excludes cues with another role calling during them. The code missed codas that began before the cue and ended inside it. All overlaps are now excluded, in this script and in the recount, which had repeated the error.
- **Cohort.** The plan asks for valid gaps on the cue only. The code also dropped replies and histories shorter than three clicks, although only their click counts are used. They are now kept.
- **Shuffle.** Only the caller's click count is reassigned, and the match is recomputed against each recipient's own history.
- **Second control.** Each caller's cue sequence is also rotated within its own recording. This keeps recording, role and serial dependence, which the shuffle breaks. Support now needs both.
- **Power claim withdrawn.** The planted-effect check treated outcomes that share the same later onset as independent and reused one cutoff for every simulated data set. It cannot support a detection rate, so `--power` and its numbers are removed. A failure here does not exclude a modest effect.
- **Missing link.** The frozen plan points to a report on the first test of this series that is not in this tree. That test is [PR #240](https://github.com/DenisSergeevitch/whales2human/pull/240). Together with the twenty plans it makes the 21 tests behind the threshold of 0.05/21. The plan itself is unchanged.

| Score | Cases | Gain | Dates better | Coefficient | Shuffle p | Rotation p | Later dates | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen, 2026-12-20 | 1,018 | −0.00004 | 5/7 | +0.4644 | 0.6314 | not run | −0.00045 (4/6) | fail |
| **Corrected, 2026-12-22** | 561 | −0.00080 | 5/7 | +0.3669 | 0.9021 | 0.8092 | +0.00019 (4/6) | fail |
| Corrected, baseline knows when the recording's marks began | 561 | −0.00093 | 5/7 | +0.3545 | 0.9091 | not run | not run | sensitivity |

## Result

Data: [Sharma et al. dialogue table](../../SOURCES.md#s01-dominica-dialogues). Development counts: `{'calls': 2491, 'eligible': 561, 'no recipient history': 132, 'no reply within 10 s': 569, 'other voice already calling': 1222, 'short or invalid gaps': 7}`. Later counts: `{'calls': 592, 'eligible': 163, 'no recipient history': 32, 'no reply within 10 s': 168, 'other voice already calling': 228, 'short or invalid gaps': 1}`.

| Tag | Date | Cases | Outcome = 1 | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw106a | 2014-04-16 | 26 | 7 | 0.17720 | 0.18151 | −0.00431 |
| sw114b | 2014-04-24 | 9 | 9 | 0.01194 | 0.01049 | +0.00145 |
| sw119a | 2014-04-29 | 8 | 6 | 0.13919 | 0.13831 | +0.00089 |
| sw061b | 2015-03-02 | 336 | 241 | 0.23133 | 0.23945 | −0.00812 |
| sw078a | 2015-03-19 | 46 | 39 | 0.14004 | 0.13857 | +0.00147 |
| sw085a | 2015-03-26 | 89 | 68 | 0.12209 | 0.12079 | +0.00130 |
| sw090a | 2015-03-31 | 47 | 42 | 0.09026 | 0.08854 | +0.00173 |
| sw091b | later | 41 | 39 | 0.03026 | 0.02938 | +0.00088 |
| sw097a | later | 10 | 9 | 0.00884 | 0.00777 | +0.00106 |
| sw100b | later | 53 | 37 | 0.18033 | 0.17865 | +0.00168 |
| sw115b | later | 15 | 12 | 0.18540 | 0.18353 | +0.00187 |
| sw133b | later | 32 | 24 | 0.10548 | 0.10649 | −0.00101 |
| sw134a | later | 12 | 9 | 0.23170 | 0.23505 | −0.00334 |

- **Equal-date gain** −0.00080, positive on 5/7 development dates. Dropping each date gives −0.00122 to +0.00042.
- **Shuffled cue** (1,000 permutations within date and stratum): median −0.00017, 95th percentile +0.00124. p = 0.9021.
- **Rotated cue** (1,000 rotations within recording and caller): median +0.00004, 95th percentile +0.00156. p = 0.8092.
- **Pooled coefficient** +0.3669 (expected positive).
- **Later dates** (reuse check): +0.00019, positive on 4/6. *Post hoc sensitivity checks, added 2026-12-22 in [#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654):* +0.00005, 3/5 without 1 April 2015, and +0.00060, 2/3 with those dates also joined when at most three days apart. Both use calendar gaps only and do not show that 31 March and 1 April are one encounter: the first has codas of units F and U, the second of unit S, with no identified whale in common. Six dates joined by recorded unit (S, J, A): +0.00099, 3/3. Joined by an identified whale in common: +0.00063, 3/4. All three units were also recorded on development dates ([units and whales by date](../../experiments/README.md#1654-s01-later-dates)). The verdict comes from the development dates and stays.

**Reading.** Knowing that the caller matched the recipient's last click count did not improve the forecast of a repeat. A nonpositive gain on reused dates cannot show that matching has no effect on the recipient.

## Individual cases

Held-out cases where adding the cue changed the loss most, at most one per date. Rows count the header as 1. Negative means a better forecast. Every role is a local label, so which animal called, and whether it heard the cue, is unresolved in all of them.

| Cue | Row | Reply row | Tag, role, clicks | Cue value | Outcome | Baseline loss | With cue | Change |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| hurt | 164 | 166 | sw061b, role 2, 4 | +0.000 | 1 | 0.1176 | 0.4928 | +0.3752 |
| hurt | 3210 | 3213 | sw106a, role 1, 4 | +1.000 | 0 | 0.3932 | 0.4983 | +0.1051 |
| hurt | 2228 | 2230 | sw090a, role 1, 4 | +0.000 | 1 | 0.0568 | 0.0809 | +0.0241 |
| helped | 443 | 445 | sw061b, role 3, 4 | +0.000 | 0 | 0.6850 | 0.2798 | −0.4052 |
| helped | 1408 | 1409 | sw078a, role 7, 13 | +0.000 | 0 | 0.6857 | 0.6229 | −0.0627 |
| helped | 1758 | 1760 | sw085a, role 1, 7 | +0.000 | 0 | 0.4073 | 0.3504 | −0.0569 |

## Independent check

[matched_repeats_check.py](../../experiments/matched_repeats_check.py) is a standard-library recount. A separate agent wrote it from the plan text alone, without seeing this code. After the corrections it reproduces the case and outcome totals on the development and later dates. It repeats the arithmetic on the same recordings and is not a replication. Both versions once shared the overlap error, so their agreement had not exposed it.

## What this cannot settle

Roles are local labels, not identified animals. The partial annotation cannot prove silence, so a missing start may be an unmarked one. Click count stands in for rhythm type. The seven development dates have been reused by many studies, and the six later dates are spent. The outcome is conditional on a reply within 10 s, so it describes replies that happened, not whether one happens. This is one of 21 tests by one owner on the same data. Treat any nominal success as a lead for new recordings, not as a finding.

## Next decisive test

Freeze the corrected rule and score it once on independent encounters with localized, fully marked voices. For reply tests, include the shared tempo or activity of the preceding minute in the baseline.
