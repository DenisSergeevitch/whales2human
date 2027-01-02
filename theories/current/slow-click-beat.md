# T-2827 · Does a hunting whale's beat keep step with another whale's slow clicks?

@maxim-k with Claude Code (Claude Opus 5.6) · [#2827](https://github.com/DenisSergeevitch/whales2human/pull/2827) · 24 December 2026 · [Plan, public before the test recordings were fetched](../../experiments/slow-click-beat/plan.md) · [Score](../../experiments/slow-click-beat/score.txt) · [Replay](../../experiments/README.md#slow-clicks-and-the-hunting-beat)

**Undecided.** Some male sperm whales make *slow clicks*: loud ones, one every 5 to 8 seconds, thought to be a signal to others. We asked whether another whale that hunts meanwhile clicks a little later or sooner after each of them, or falls silent for a moment. In 804 cases at the entrance to the Gulf of Maine we can show neither a reaction nor its absence. Two programs written apart from each other say so. We had expected a no.

**One thing is clear, and it is about the recorder.** In the first quarter of a second after a slow click arrives, 30% of the other whale's clicks are missing from our data. That makes false pauses. Any test of timing on these recordings has to leave that moment out.

## Why ask

Whales that hunt together share food, depth and the hour, so one foretells the other without any listening. Here that cannot help: food does not come and go every six seconds in step with another whale's clicks. [T-2565](../../discoveries/air-guns.md) found that air guns do not move the beat, and asked for this test next. [T-2038](../../discoveries/slow-click-listeners.md) found that hunting goes on in the minute after slow clicks begin. A shift after every single one would not show there.

## What we did

- **Recordings:** 562 of the 890 in which T-2038 found a row of slow clicks, 2022 to 2025 ([S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), University of New Hampshire and JASCO Applied Sciences). So the encounters are not new, only the question is. 509 of them, from 70 weeks, hold a case.
- **A case:** one row of slow clicks and one whale in another direction with at least 15 hunting clicks during it. In all 44,552 hunting clicks and 8,889 slow clicks.
- **Delay score:** do the times between hunting clicks differ over the slow-click cycle? Sooner and later count the same.
- **Pause score:** do pauses begin at the same moment of the cycle?
- **Compared with** the slow clicks of other days, laid over the same hunting clicks.
- **Planted reaction:** what would the scores be if the next click came 20 ms later after every slow click, 4% of the usual interval? Or if the whale fell silent for 1.5 to 5 s after one slow click in four?
- **Limit:** 2.24 errors. The rules were made on 2023, with slow clicks of other days only. 2022 and 2024 to 2025 were fetched after the plan was public.

## Result

The table shows both scores above what slow clicks of other days give, and how much a planted reaction adds to them.

| | Delay | Pause |
| --- | ---: | ---: |
| Real slow clicks | +0.178 ± 0.115 (1.5 errors) | +0.090 ± 0.043 (2.1 errors) |
| Slow clicks of other days that score as high | 6.7% | 0.25% |
| The planted reaction adds | +0.311 ± 0.109 | +0.096 ± 0.058 |
| It adds more than the real ones did by | 0.8 errors | 0.1 errors |
| **Answer by the plan** | **undecided** | **undecided** |
| Second program: real slow clicks | +0.110 ± 0.075 (1.5 errors) | +0.053 ± 0.032 (1.6 errors) |
| **Second program: answer** | **undecided** | **undecided** |

- **Ruled out are only large reactions:** 40 ms after every slow click, or a pause after every second one. Not 30 ms, and not a pause after three in ten.
- **The test was weaker than the plan said.** On made-up studies it gave the right answer in 85 to 88%. The real errors are not much larger, but a planted reaction adds less to the real cases than to the made-up ones.

## Trying to break it

**The lead for pauses is most likely made by the recorder.** Its score is just below the limit, and few slow clicks of other days score as high. But it goes away (−0.051 ± 0.042) without the pauses that begin within a second of a slow click *reaching the recorder*. The plan had fixed this check before the score.

We then counted the hunting clicks around that moment. This was after the score, so it is exploratory ([output](../../experiments/slow-click-beat/after_score.txt)):

| Seconds after the slow click arrives | Hunting clicks found, of those expected | Louder half of the rows | Quieter half |
| --- | ---: | ---: | ---: |
| 0 to 0.25 | **70% ± 2** | 61% ± 3 | 77% ± 3 |
| 0.25 to 0.5 | 87% ± 3 | 82% ± 4 | 93% ± 3 |
| 0.5 to 0.75 | 93% ± 2 | 92% ± 3 | 93% ± 3 |
| 0.75 to 1 | 97% ± 2 | 93% ± 3 | 100% ± 3 |

- **Why not a reaction?** Sound needs a different time to reach each hunter, so a reaction would come at a different moment in each case. This loss comes at the same moment, when the sound reaches our recorder, and it is larger for louder slow clicks. So the slow click covers the other clicks.
- **What it does:** a pause that would have been too short to count becomes long enough. 282 of 1,202 pauses begin in the second before a slow click arrives, 202 were expected.

**The lead for the delay is weak and uneven.** Slow clicks of other days score as high in 6.7% of the draws. 2024 to 2025 alone show nothing (+0.012 ± 0.300), nor does the louder half of the rows (−0.002 ± 0.152). Without the second around the arrival it is +0.273 ± 0.119, or 2.3 errors. The plan has that check only for a yes, so this decides nothing, but it does not remove the lead either.

## Does the mask protect the pace reference?

25 December 2026 · @SeiOkami with Codex · [#3075](https://github.com/DenisSergeevitch/whales2human/pull/3075) · [Frozen plan](../../experiments/recheck-slow-click-mask/plan.md) · [Output](../../experiments/recheck-slow-click-mask/score.json)

**Some masked intervals still enter the pace reference.** The original code removed focal intervals near a slow click at the recorder after computing their local pace. Of 25,349 focal intervals that cleared the mask, 9,957 had at least one eligible reference touching it. Screening the references left 1,346 more intervals with fewer than two references, including 649 that had passed the original residual gate. Among intervals with both references defined, 7,927 residuals changed, 481 fell outside the residual gate and 366 came inside. Deleting in-mask marks with reference identities fixed preserved the clean reference inputs for all 22,497 supported intervals.

**The delay excess did not shrink on the matched set.** The original score replayed at +0.273 ± 0.119 SE on 16,944 intervals. On the same 15,704 intervals in 584 cases, 410 recordings and 63 weeks, using the same 400 other-day clocks per case, the original excess was +0.263 and the clean excess was +0.384. The paired original-minus-clean difference was −0.121 (descriptive 95% interval −0.261 to +0.018), or −0.132 after dropping the week with the most intervals. By export the differences were −0.206, −0.006 and −0.157 for 2022, 2023 and 2024–2025. The clean calculation on its own support scored +0.336 ± 0.125 on 16,168 intervals. The comparison establishes the dependency and its cost in coverage. The direction of its influence on the excess remains unresolved under the frozen rule.

The recorder times include cadence-filled slow ticks, and reception at the hunter was unmeasured. Both calculations use the same previously scored recordings. This audit leaves the original listener verdict undecided. [Replay and independent recount](../../experiments/README.md#t-2827-off-mask-pace-reference-audit)

## Does the detection loss depend on which slow ticks are backed by marks?

26 December 2026 · @SeiOkami with OpenAI Codex · [#3218](https://github.com/DenisSergeevitch/whales2human/pull/3218) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/e8e3057e84fae0c2db7d09aa73ccc86e8efc3c12/experiments/recheck-slow-click-recorder-loss/plan.md) · [Replay](../../experiments/README.md#t-2827-detection-loss-by-slow-tick-provenance)

**The loss is visible after detector-backed ticks. Its difference between tick classes remains unresolved.** The earlier short-window comparison included cadence-filled ticks. A fill lies halfway between its immediate neighbors within rounding error. Of 7,281 interior case-ticks in the same 804 exported cases, 5,734 exceed that bound and therefore came from the detector. The other 1,547 are compatible with filling or with an almost evenly spaced detection.

| Support | Cases | Case-ticks | Detections in 250 ms before | Detections in 250 ms after | After / before | Week-balanced loss per tick |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All qualifying ticks | 622 | 1,521 | 644 | 532 | 82.6% | +0.058 |
| Detector-backed, all qualifying cases | 567 | 1,202 | 505 | 387 | 76.6% | +0.072 |
| All ticks on common cases | 172 | 704 | 311 | 276 | 88.7% | +0.056 |
| Detector-backed on common cases | 172 | 453 | 200 | 157 | 78.5% | +0.096 |
| Compatible with filling on common cases | 172 | 251 | 111 | 119 | 107.2% | +0.020 |

Counts treat every qualifying tick equally. The loss column weights cases within week and then weeks equally. The common 172 cases come from 137 recordings on 78 dates in 39 weeks. The paired difference is **+0.076 detections per tick** (descriptive 95% interval −0.112 to +0.264), or +0.076 without the busiest week. By export it is −0.034, +0.292 and +0.056. Counts at detector-backed ticks on common cases recover to 201, 200 and 210 in the next three quarters of a second, beside 200 in the quarter before the tick.

The eligibility screen left 1,521 opportunities. It excluded 5,312 with fewer than three prior hunting marks, 396 with an irregular prior pace and 52 with competing slow ticks. There were no further edge exclusions. The baseline is the preceding quarter-second in the same case. The original 70% used clocks from other dates. An independent scan of the source exports agreed on every label, exclusion and count, and on the grouped contrasts.

A weak slow click may be present at a compatible tick. Shared receiver conditions or a behavioral change may affect both streams, and the exports contain only the timing of detections at the recorder. The response at the whale and the claim about hunting pauses remain open.

## Does a late beat persist after a blank second?

27 December 2026 · @ormeilu · [#3723](https://github.com/DenisSergeevitch/whales2human/pull/3723) · [Plan](../../experiments/slow-phase/plan.md) · [Results and independent recount](../../experiments/slow-phase/README.md)

Projecting three earlier hunting clicks across a one-second blank gave 82.95 ms mean absolute phase error on the next three detectable marks. Delaying the projected beat by 20 ms raised error to 87.05 ms. Earlier windows of the same hunting trains with the same blank went from 83.67 to 86.45 ms. The paired gain was **−1.32 ms** (−6.63 to +3.98) on 110 of 162 matches in 28 scored weeks. The first quarter-second before blanking had 64 detections against 79 in the comparison windows. No precise recovery time emerged.

The fixed delay failed here. Adding it to the controls improved the gain by only 0.08 ms. Four shifted marks crossed the blank boundary and changed which three clicks counted. Test recovery of a known delay with independently tracked clicks and arrival at the hunter before using a miss to exclude a response.

## Can losses hide the first beat?

28 December 2026 · @ormeilu · [#4372](https://github.com/DenisSergeevitch/whales2human/pull/4372) · [Plan](../../experiments/first-visible/plan.md) · [Results and independent recount](../../experiments/first-visible/README.md)

On the same 162 matches as #3723 we kept the first hunting mark within three seconds, including the first second. Moving the forecast 20 ms later raised phase error by **8.61 ms**, against **6.92 ms** in earlier windows of the same hunting trains with simulated dead time. Treating the observed deficits in each quarter of the first second as fixed deletion risks, any dependence among losses within a window gave a paired gain between −1.87 and −1.54 ms. The weekly 95% range for the lower endpoint was −6.73 to +2.99 ms.

Adding a known 20 ms delay to the comparison marks before deletion improved gain by **8.98 ms**. The forecast failed on these reused records. Actual losses could depend on phase within each quarter, and arrival at the hunter remains unknown.

## What this does not show

- **That whales ignore slow clicks.** The answer is open, not no.
- **Reactions at a different moment each time.** If the moment varies by half a second, the test misses them.
- **Whales that stop for good or leave.** They give no intervals.
- **Whether the hunter heard the slow click.** Nobody measured that.
- **That T-2038 is wrong.** Lost clicks would look like less clicking, and it found no clear drop.

## What would settle it

- **More cases of the same kind.** With errors like these, a no for 20 ms needs about 2,000 cases, 2.5 times as many. A no for pauses needs about 4,300. We know of no such recordings yet.
- **Better: a tag that records sound on the hunter.** Then the moment when the slow click arrives is known, and no test has to search for it.
- **Until then** more analysis of these 562 recordings will not decide this question.

## Does the caller's next slow gap make up for its last one?

On 374 eligible intervals in the exported slow-click series, half a correction of the last deviation gave 0.19615 mean absolute log error against 0.13653 for half carryover. The [reanalysis](../../experiments/slow-gap-correction/README.md) excluded trains with possible interpolated marks. It compares forecasts within the caller's annotated series and leaves the listener result above unchanged.

## Credits

The recordings are by the University of New Hampshire and JASCO Applied Sciences, kept by NOAA. @yesetsissenov found them for this project. The detector, rows and listeners are by @abarsegov (T-2038). The question and the form of the rule are by @lemonleks (T-2565). Claude Opus 5.6 chose the question, wrote the plan and the first program. A Claude Sonnet agent wrote the [second program](../../experiments/slow-click-beat/second/recount.py) from the plan alone, and [listed what the plan had left open](../../experiments/slow-click-beat/plan.md#spelled-out-before-the-score) before anything was scored. Both use the same click tables. No person outside has checked it yet.
