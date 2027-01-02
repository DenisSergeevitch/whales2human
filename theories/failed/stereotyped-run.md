# T-267 · Does a run of identical codas silence the others?

**Retire this cue.** Corrected after review: equal-date gain **−0.00127** on seven development dates (positive on 2/7), p = 0.9950 for a shuffled cue and 0.9700 for a rotated one, against the series threshold 0.0024. Six later dates: +0.00177 (6/6).

*Added 1 January 2027 by @sergey-nechaev ([#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)):* if each conversation ends [where the table says it does](../../experiments/conversation-borders/README.md), the frozen rule says **"inconclusive"** in place of "fail". @makifag found this on 24 December ([#2623](../../experiments/number-scope/README.md#what-moved)). Four files of S01 hold several conversations, and the program took only the end of a file as an end. So 102 calls of 2 March stayed in, each just before such a pause. Without them the gain is +0.00015 on 4 of 7 dates, with p = 0.10 for a shuffled cue and 0.04 for a rotated one. That is far from the threshold of 0.0024, so the cue stays retired. Borders at other codas of that day leave the word at "fail" in 20 of 20 copies.

[@yesetsissenov](https://github.com/yesetsissenov) · [PR #267](https://github.com/DenisSergeevitch/whales2human/pull/267) · [Frozen plan](../../experiments/stereotyped-run-plan.md) · [Replay](../../experiments/README.md#t-267) · Series of 21 tests after [T-240](https://github.com/DenisSergeevitch/whales2human/pull/240)

## The idea

Repeating one coda type could be a display that others do not interrupt. **Rival:** Runs and silences both reflect who is active. The caller's own rate is already in the baseline.

- **Cue.** 1 if the caller's previous two codas, both starting within 30 s before the cue, have the same click count as the cue, else 0.
- **Outcome.** No other role has an annotated coda start in the 10 s after the cue ends.
- Full definitions, baseline and decision rule are in the [frozen plan](../../experiments/stereotyped-run-plan.md). The plan and code were committed before any outcome was computed. The code was corrected afterwards, as listed below.

## Corrected after review

The frozen score came first. Review then found errors, and the corrections below were made on 2026-12-22 **after the outcomes were known**. They can withdraw a claim but cannot confirm one. The [frozen report](https://github.com/DenisSergeevitch/whales2human/blob/d829002e931acbb05fcb5808276ff43394ca6a9b/theories/failed/stereotyped-run.md) and [frozen code](https://github.com/DenisSergeevitch/whales2human/blob/d829002e931acbb05fcb5808276ff43394ca6a9b/experiments/stereotyped_run.py) stay available.

- **What the outcome means.** S01 is a partial annotation, so an empty window is *no annotated start*, not silence. The outcome and conclusions now say so. The title keeps the original question. The score is a retrospective comparison at annotated coda endings, because a live listener could not know that a coda was complete.
- **Baseline clock.** History (time since the other roles' latest start, recent counts) was measured at the cue's first click. It is now measured at the last click, the stated prediction time.
- **Second control.** Each caller's cue sequence is also rotated within its own recording. This keeps recording, role and serial dependence, which the shuffle breaks. Support now needs both.
- **Power claim withdrawn.** The planted-effect check treated outcomes that share the same later onset as independent and reused one cutoff for every simulated data set. It cannot support a detection rate, so `--power` and its numbers are removed. A failure here does not exclude a modest effect.
- **Missing link.** The frozen plan points to a report on the first test of this series that is not in this tree. That test is [PR #240](https://github.com/DenisSergeevitch/whales2human/pull/240). Together with the twenty plans it makes the 21 tests behind the threshold of 0.05/21. The plan itself is unchanged.

| Score | Cases | Gain | Dates better | Coefficient | Shuffle p | Rotation p | Later dates | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Frozen, 2026-12-20 | 1,496 | −0.00122 | 2/7 | +0.1559 | 0.9950 | not run | +0.00179 (6/6) | fail |
| **Corrected, 2026-12-22** | 1,496 | −0.00127 | 2/7 | +0.1596 | 0.9950 | 0.9700 | +0.00177 (6/6) | fail |
| Corrected, only windows with another mark in the following 10 s | 1,440 | −0.00084 | 3/7 | +0.2921 | 0.9660 | not run | not run | sensitivity |
| Corrected, baseline knows when the recording's marks began | 1,496 | −0.00138 | 0/7 | −0.0003 | 0.9980 | not run | not run | sensitivity |

The line for windows followed by another mark keeps only cases where annotation demonstrably resumes within 10 s after the window. It is selected on later marks and still does not document coverage of the window itself.

## Result

Data: [Sharma et al. dialogue table](../../SOURCES.md#s01-dominica-dialogues). Development counts: `{'annotation ends too early': 287, 'calls': 2491, 'eligible': 1496, 'other voice already calling': 701, 'short or invalid gaps': 7}`. Later counts: `{'annotation ends too early': 124, 'calls': 592, 'eligible': 331, 'other voice already calling': 136, 'short or invalid gaps': 1}`.

| Tag | Date | Cases | Outcome = 1 | Baseline error | With cue | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| sw106a | 2014-04-16 | 62 | 22 | 0.19340 | 0.19452 | −0.00111 |
| sw114b | 2014-04-24 | 25 | 7 | 0.06557 | 0.06621 | −0.00064 |
| sw119a | 2014-04-29 | 65 | 48 | 0.17609 | 0.17559 | +0.00050 |
| sw061b | 2015-03-02 | 832 | 209 | 0.13538 | 0.14128 | −0.00591 |
| sw078a | 2015-03-19 | 104 | 20 | 0.14930 | 0.14938 | −0.00008 |
| sw085a | 2015-03-26 | 220 | 34 | 0.12727 | 0.12683 | +0.00044 |
| sw090a | 2015-03-31 | 188 | 72 | 0.20577 | 0.20785 | −0.00209 |
| sw091b | later | 71 | 23 | 0.08741 | 0.08659 | +0.00083 |
| sw097a | later | 29 | 12 | 0.17726 | 0.17292 | +0.00433 |
| sw100b | later | 102 | 21 | 0.14906 | 0.14804 | +0.00102 |
| sw115b | later | 34 | 10 | 0.17203 | 0.17032 | +0.00172 |
| sw133b | later | 80 | 25 | 0.09748 | 0.09688 | +0.00060 |
| sw134a | later | 15 | 0 | 0.09813 | 0.09599 | +0.00214 |

- **Equal-date gain** −0.00127, positive on 2/7 development dates. Dropping each date gives −0.00156 to −0.00050.
- **Shuffled cue** (1,000 permutations within date and stratum): median −0.00019, 95th percentile +0.00038. p = 0.9950.
- **Rotated cue** (1,000 rotations within recording and caller): median −0.00038, 95th percentile +0.00036. p = 0.9700.
- **Pooled coefficient** +0.1596 (expected positive).
- **Later dates** (reuse check): +0.00177, positive on 6/6. *Post hoc sensitivity checks, added 2026-12-22 in [#1654](https://github.com/DenisSergeevitch/whales2human/pull/1654):* +0.00196, 5/5 without 1 April 2015, and +0.00144, 3/3 with those dates also joined when at most three days apart. Both use calendar gaps only and do not show that 31 March and 1 April are one encounter: the first has codas of units F and U, the second of unit S, with no identified whale in common. Six dates joined by recorded unit (S, J, A): +0.00150, 3/3. Joined by an identified whale in common: +0.00133, 4/4. All three units were also recorded on development dates ([units and whales by date](../../experiments/README.md#1654-s01-later-dates)). The verdict comes from the development dates and stays.

**Reading.** A run of equal click counts did not improve the forecast of 10 s without an annotated start on the development dates. The later-date gain on 6/6 is a reuse check of a failed rule and is not counted as support.

## Individual cases

Held-out cases where adding the cue changed the loss most, at most one per date. Rows count the header as 1. Negative means a better forecast. Every role is a local label, so which animal called, and whether it heard the cue, is unresolved in all of them.

| Cue | Row | Tag, role, clicks | Cue value | Outcome | Baseline loss | With cue | Change |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| hurt | 203 | sw061b, role 2, 5 | +0.000 | 1 | 0.2807 | 0.5270 | +0.2463 |
| hurt | 1358 | sw078a, role 1, 5 | +0.000 | 1 | 0.6530 | 0.6887 | +0.0356 |
| hurt | 3231 | sw106a, role 2, 7 | +1.000 | 0 | 0.0915 | 0.1265 | +0.0350 |
| helped | 206 | sw061b, role 2, 5 | +0.000 | 0 | 0.3899 | 0.1727 | −0.2172 |
| helped | 3146 | sw106a, role 2, 5 | +0.000 | 0 | 0.1987 | 0.1653 | −0.0333 |
| helped | 1428 | sw078a, role 3, 5 | +1.000 | 1 | 0.4657 | 0.4423 | −0.0235 |

## Independent check

[stereotyped_run_check.py](../../experiments/stereotyped_run_check.py) is a standard-library recount. A separate agent wrote it from the plan text alone, without seeing this code. After the corrections it reproduces the case and outcome totals on the development and later dates. It repeats the arithmetic on the same recordings and is not a replication.

## What this cannot settle

Roles are local labels, not identified animals. The partial annotation cannot prove silence, so a missing start may be an unmarked one. Click count stands in for rhythm type. The seven development dates have been reused by many studies, and the six later dates are spent. This is one of 21 tests by one owner on the same data. Treat any nominal success as a lead for new recordings, not as a finding.

## Next decisive test

Freeze the corrected rule and score it once on independent encounters with localized, fully marked voices. For reply tests, include the shared tempo or activity of the preceding minute in the baseline.
