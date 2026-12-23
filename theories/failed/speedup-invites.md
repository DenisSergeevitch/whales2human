# T-265 · When a whale speeds up a repeated coda, does another reply sooner?

**Retire this cue.** Corrected after review: equal-date gain **−0.00024** on seven development dates (positive on 4/7), p = 0.6953 for a shuffled cue and 0.6973 for a rotated one, against the series threshold 0.0024. Six later dates: −0.00145 (0/6).

[@yesetsissenov](https://github.com/yesetsissenov) · [PR #265](https://github.com/DenisSergeevitch/whales2human/pull/265) · [Frozen plan](../../experiments/speedup-invites-plan.md) · [Replay](../../experiments/README.md#t-265) · Series of 21 tests after [T-240](https://github.com/DenisSergeevitch/whales2human/pull/240)

## The idea

Shortening a familiar coda could signal urgency to a listener. **Rival:** Speeding up and quick replies both follow the rising activity of the exchange.

- **Cue.** −ln(duration / duration of the caller's previous coda with the same click count within 60 s).
- **Outcome.** Another local role has an annotated coda start within 2.0 s after the cue ends.
- Full definitions, baseline and decision rule are in the [frozen plan](../../experiments/speedup-invites-plan.md). The plan and code were committed before any outcome was computed. The code was corrected afterwards, as listed below.

## Corrected after review

The frozen score came first. Review then found errors, and the corrections below were made on 2026-12-22 **after the outcomes were known**. They can withdraw a claim but cannot confirm one. The [frozen report](https://github.com/DenisSergeevitch/whales2human/blob/6d6f96ceade9ff49d0352fe3a6a8317bea5ee55e/theories/failed/speedup-invites.md) and [frozen code](https://github.com/DenisSergeevitch/whales2human/blob/6d6f96ceade9ff49d0352fe3a6a8317bea5ee55e/experiments/speedup_invites.py) stay available.

- **What the outcome means.** S01 is a partial annotation, so an empty window is *no annotated start*, not silence. The outcome and conclusions now say so. The title keeps the original question. The score is a retrospective comparison at annotated coda endings, because a live listener could not know that a coda was complete.
- **Baseline clock.** History (time since the other roles' latest start, recent counts) was measured at the cue's first click. It is now measured at the last click, the stated prediction time.
- **Second control.** Each caller's cue sequence is also rotated within its own recording. This keeps recording, role and serial dependence, which the shuffle breaks. Support now needs both.
- **Power claim withdrawn.** The planted-effect check treated outcomes that share the same later onset as independent and reused one cutoff for every simulated data set. It cannot support a detection rate, so `--power` and its numbers are removed. A failure here does not exclude a modest effect.
- **Missing link.** The frozen plan points to a report on the first test of this series that is not in this tree. That test is [PR #240](https://github.com/DenisSergeevitch/whales2human/pull/240). Together with the twenty plans it makes the 21 tests behind the threshold of 0.05/21. The plan itself is unchanged.

| Score | Cases | Gain | Dates better | Coefficient | Shuffle p | Rotation p | Later dates | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen, 2026-12-20 | 1,307 | −0.00026 | 4/7 | −0.3954 | 0.7063 | not run | −0.00132 (0/6) | fail |
| **Corrected, 2026-12-22** | 1,307 | −0.00024 | 4/7 | −0.4090 | 0.6953 | 0.6973 | −0.00145 (0/6) | fail |
| Corrected, only windows with another mark in the following 10 s | 1,280 | −0.00027 | 4/7 | −0.3461 | 0.7223 | not run | not run | sensitivity |
| Corrected, baseline knows when the recording's marks began | 1,307 | −0.00019 | 4/7 | −0.3835 | 0.6304 | not run | not run | sensitivity |

The line for windows followed by another mark keeps only cases where annotation demonstrably resumes within 10 s after the window. It is selected on later marks and still does not document coverage of the window itself.

## Result

Data: [Sharma et al. dialogue table](../../SOURCES.md#s01-dominica-dialogues). Development counts: `{'annotation ends too early': 113, 'calls': 2491, 'cue undefined': 363, 'eligible': 1307, 'other voice already calling': 701, 'short or invalid gaps': 7}`. Later counts: `{'annotation ends too early': 43, 'calls': 592, 'cue undefined': 94, 'eligible': 318, 'other voice already calling': 136, 'short or invalid gaps': 1}`.

| Tag | Date | Cases | Outcome = 1 | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw106a | 2014-04-16 | 44 | 8 | 0.14399 | 0.14346 | +0.00053 |
| sw114b | 2014-04-24 | 28 | 11 | 0.28609 | 0.28821 | −0.00212 |
| sw119a | 2014-04-29 | 62 | 2 | 0.04091 | 0.04079 | +0.00012 |
| sw061b | 2015-03-02 | 696 | 211 | 0.20993 | 0.21048 | −0.00054 |
| sw078a | 2015-03-19 | 93 | 22 | 0.16114 | 0.16002 | +0.00112 |
| sw085a | 2015-03-26 | 209 | 30 | 0.13770 | 0.13871 | −0.00102 |
| sw090a | 2015-03-31 | 175 | 11 | 0.08044 | 0.08024 | +0.00020 |
| sw091b | later | 77 | 19 | 0.18902 | 0.19003 | −0.00101 |
| sw097a | later | 25 | 3 | 0.11640 | 0.11903 | −0.00264 |
| sw100b | later | 94 | 16 | 0.14776 | 0.14940 | −0.00164 |
| sw115b | later | 28 | 4 | 0.13693 | 0.13790 | −0.00096 |
| sw133b | later | 80 | 14 | 0.13935 | 0.14166 | −0.00230 |
| sw134a | later | 14 | 3 | 0.16070 | 0.16083 | −0.00013 |

- **Equal-date gain** −0.00024, positive on 4/7 development dates. Dropping each date gives −0.00047 to +0.00007.
- **Shuffled cue** (1,000 permutations within date and stratum): median −0.00012, 95th percentile +0.00045. p = 0.6953.
- **Rotated cue** (1,000 rotations within recording and caller): median −0.00011, 95th percentile +0.00051. p = 0.6973.
- **Pooled coefficient** −0.4090 (expected positive).
- **Later dates** (reuse check): −0.00145, positive on 0/6. *Post hoc sensitivity checks, added 2026-12-22 in [#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654):* −0.00153, 0/5 without 1 April 2015, and −0.00160, 0/3 with those dates also joined when at most three days apart. Both use calendar gaps only and do not show that 31 March and 1 April are one encounter: the first has codas of units F and U, the second of unit S, with no identified whale in common. Six dates joined by recorded unit (S, J, A): −0.00139, 0/3. Joined by an identified whale in common: −0.00153, 0/4. All three units were also recorded on development dates ([units and whales by date](../../experiments/README.md#1654-s01-later-dates)). The verdict comes from the development dates and stays.

**Reading.** Knowing that a repeated coda was faster did not improve the forecast of an annotated start within 2 s. The fitted association is negative, and all six later dates lost. Neither shows that speeding up changes what another whale does.

## Individual cases

Held-out cases where adding the cue changed the loss most, at most one per date. Rows count the header as 1. Negative means a better forecast. Every role is a local label, so which animal called, and whether it heard the cue, is unresolved in all of them.

| Cue | Row | Tag, role, clicks | Cue value | Outcome | Baseline loss | With cue | Change |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| hurt | 402 | sw061b, role 1, 5 | +1.662 | 1 | 0.1865 | 0.5728 | +0.3863 |
| hurt | 1918 | sw085a, role 2, 5 | −0.635 | 0 | 0.1262 | 0.1998 | +0.0736 |
| hurt | 3158 | sw106a, role 2, 5 | −0.833 | 0 | 0.0656 | 0.1061 | +0.0405 |
| helped | 1100 | sw061b, role 3, 4 | −1.168 | 1 | 0.6130 | 0.3248 | −0.2882 |
| helped | 1400 | sw078a, role 4, 5 | −0.783 | 1 | 0.3027 | 0.2515 | −0.0512 |
| helped | 1993 | sw090a, role 1, 5 | −0.692 | 1 | 0.7458 | 0.7017 | −0.0441 |

## Independent check

[speedup_invites_check.py](../../experiments/speedup_invites_check.py) is a standard-library recount. A separate agent wrote it from the plan text alone, without seeing this code. After the corrections it reproduces the case and outcome totals on the development and later dates. It repeats the arithmetic on the same recordings and is not a replication.

## What this cannot settle

Roles are local labels, not identified animals. The partial annotation cannot prove silence, so a missing start may be an unmarked one. Click count stands in for rhythm type. The seven development dates have been reused by many studies, and the six later dates are spent. This is one of 21 tests by one owner on the same data. Treat any nominal success as a lead for new recordings, not as a finding.

## Next decisive test

Freeze the corrected rule and score it once on independent encounters with localized, fully marked voices. For reply tests, include the shared tempo or activity of the preceding minute in the baseline.
