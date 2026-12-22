# Can we predict a second whale’s start before click two?

**A rough warning works. The first click’s sound hasn’t improved it.** The most interesting cases occur when the second whale starts earlier than its recent rhythm suggests. The evidence comes from previously studied recordings. The timing is measured at a tag, and the whales’ identities are provisional.

T02, open test by @yes-i-like-pina-coladas with Codex. [Plan](../../experiments/first-beat-plan.md) · [Run instructions and sources](../../experiments/first-beat-replay.md). Codex wrote the analyses. Separate implementations rebuilt event eligibility, checked the model predictions and reproduced the matched pairs using integer times.

This extends the [return timing test](return-clock.md) and [target selection audit](../failed/target-clock.md). We set the decision time at the opening click plus 10 ms and hold the next marked return fixed across comparisons. Related analyses test [overdue returns](https://github.com/DenisSergeevitch/whales2human/pull/394) and [two-tag arrival order](https://github.com/DenisSergeevitch/whales2human/pull/383). The new comparison matches cycles at the same elapsed time and tests whether the first pulse adds information. The recordings overlap earlier work.

## What could we predict in advance?

Imagine B starts every four seconds. At B’s last start we can pencil in the next one four seconds ahead. Now A starts. At **10 ms after A’s first click**, ask whether B is already overdue or is due within the next 250 ms. Only past starts and marks through the decision are available. We learn A’s actual second-click time afterwards.

From Assayag et al.’s [Dominica annotations](../../SOURCES.md#s19a-retagged-deployment), take the first eligible forecast for each of 402 different recorded returns by the tag wearer B. A is another local role. B starts before click two on 42 occasions.

| B’s projected start | Before click two | At or after click two | Early fraction |
| --- | ---: | ---: | ---: |
| Due soon or overdue | 21 | 40 | 34.4% |
| Due later | 21 | 320 | 6.2% |

The warning catches half the early starts and gives 40 false alarms. On the later dates the counts were 4/15 against 2/54. A typical interval from other training dates also works reasonably well at 19/53 against 23/349. The exact timing is harder. Using B’s prior interval without any update at A, the estimate was within 250 ms for 149/402 returns, including just 16/42 early ones. Moving expired predictions up to the decision time raises those figures to 159 and 24. That update can make coincidence look like anticipation.

The table conditions on a clear B return within six seconds. Before requiring that return or removing repeated targets there were 639 usable cues. We found 43 early marks among 169 warnings (six unknown) and 33 among 470 other cues (12 unknown). Recording gaps can hide starts. A missing annotation does not establish silence.

## Does the moment of A’s first click add anything?

An exploratory check compares different B cycles in the same recording. At a control time with no marked click within 10 ms, match time elapsed since B’s last start exactly. Match B’s prior interval within 250 ms, the warning category, and the age of the previous A-side onset within one second, capped at 12 seconds. Require over 250 ms since that onset. Use each B return at most once across both columns. This leaves 132 pairs across 11 dates. Both sides require a recorded return.

| Time after the decision | Real start | Control time |
| --- | ---: | ---: |
| First 250 ms | 13/132 | 5/132 |
| Next 250 ms | 11/132 | 11/132 |

All 13 fast returns beat click two. Applying the real first gap to both sides instead of using 250 ms gives 14 versus 6. Matching the prior interval within 50 ms gives 11 versus 2 in the first 250 ms across 79 pairs. Histories can overlap. March 2 supplies 75 pairs, March 31 contributes four of the eight excess starts, and the later dates give just 3 versus 2 in 20 pairs. The one-sided sign-flip tail for the first window across equally weighted dates was 0.078. These checks followed inspection of the data.

**Where to look next.** Within the 123 pairs where B was due later, there were 10 fast starts versus 2. In the nine already due or nearly due pairs it was 3 versus 3. Excluding ambiguous previous starts, ongoing B calls, competing click marks and questionable credits leaves 5 versus 2 in 34 later-due pairs. That strict check can preferentially remove real overlaps. On the later dates alone the original later-due comparison is 1 versus 1. A shared event that changes both whales’ pace could produce this pattern.

## Eight consecutive early starts

On 31 March 2015 in `sw090a001_5117` the first start credited to Pinchy came 1,113 ms after the other role’s first mark. In the following eight turns Pinchy’s mark fell between that role’s first two clicks. This was the longest run in a separate scan of consecutive alternating starts. The scan does not require the forecast history.

| Turn | Pinchy delay, ms | Delay on Fork’s tag, ms | Forecast, ms | Click two, ms |
| --- | ---: | ---: | ---: | ---: |
| 2 | 333.6 | — | — | 433.4 |
| 3 | 358.6 | — | — | 441.7 |
| 4* | 99.1 | 99.9 | 184.3 | 448.0 |
| 5 | 297.7 | 298.3 | 214.6 | 445.2 |
| 6 | 109.1 | 109.7 | 326.4 | 441.8 |
| 7* | 248.2 | 248.8 | 297.9 | 441.8 |
| 8 | 181.3 | 181.8 | 198.6 | 438.9 |
| 9 | 95.0 | 95.7 | 95.7 | 441.6 |

Fork’s tag independently recorded the final six delays to within 0.8 ms. Its annotations put both callers in nonwearer roles. We matched equal click counts and the first two gaps within 2 ms, using unique reciprocal matches within half a second of the estimated clock offset. Only turns 5, 8 and 9 agree throughout both trains within 2 ms. The starred turns have competing later marks. With strict screening the longest run anywhere is three, on March 2. These are two views of one event. We lack the continuous audio for this sequence.

For the last six turns we averaged B’s projected delay (floored at 10 ms) and the previous A–B delay. Mean absolute error was 76 ms, compared with 121 ms for B’s projected delay and 157 ms for the previous delay. This example was selected after inspection. On 285 comparable alternations the average scored 453 ms. Simply averaging B’s projection with a typical pace scored 451 ms. Even where the two voices’ predictions differed by at least half a second, the comparison was 667 versus 665 ms. There is no clear advantage specific to knowing A’s pace.

## What about the sound?

The original test scored every eligible decision, including repeated forecasts for a return. On 493 forecasts of wearer returns, projecting B’s previous interval with a floor at the decision gave 663 ms date-averaged absolute error. A fixed training wait gave 1,754 ms and a regression with both histories gave 992 ms. Across 633 intervals chosen independently of A’s arrival, repeating B’s period gave 581 ms versus 575 ms using an ordinary training interval. A steady tempo alone can explain much of the predictability.

| Change to the timing model | Trials | Error before | Error after |
| --- | ---: | ---: | ---: |
| Identify a real start among scheduled probes, evaluated on real starts | 493 | 966 ms | 961 ms |
| Add first-click pulse spacing, predicting the wearer | 488 | 996 ms | 1,002 ms |
| Add first-pulse spectrum for a wearer calling first | 402 | 1,070 ms | 1,094 ms |

None met the planned 20 ms improvement with consistent gains across date groups. [Beguš et al.’s first-pulse spectra](../../SOURCES.md#s182c-click-spectra) cover a retrospectively selected set of wearer calls with 3–10 clicks. The spectrum also worsened the probability forecast of beating click two (Brier score 0.1250 to 0.1287). Roles can themselves depend on the full waveform.

In a [separate raw audio test](../../experiments/first-beat-wave/README.md) using [Gubnitsky et al.’s nine May 2018 recordings](../../SOURCES.md#s04-may-recordings), we stopped six milliseconds into click one. Of 228 decisions, 23 had the other role start before click two. Timing error increased on both dates when we added the waveform features, from 645 to 681 ms on average. This test uses root mean squared error and caps waits at two seconds. Only three of the 23 passed a conservative pulse separation check. In three March 2 examples with [overlapping archived audio](../../SOURCES.md#s07-wham-clips), shared samples agree on the time offsets but neither channel passes separation in any case. The tests leave other hearing cues open.

## What would distinguish the explanations?

Freeze the later-due comparison on new synchronized recordings with both callers localized. Predict B’s timing before A starts. Compare naturally early, late and skipped A turns at the same point in B’s cycle, including periods with complete follow-up and no return. Use path lengths to estimate A’s arrival at B and time B’s emission on its own tag. Measure movement and common background events before the forecast.

If B stays on schedule through late and missing A turns, that favors a shared rhythm. If B shifts with the arrival of A’s unexpectedly early or late click, after accounting for shared events, that favors an onset cue. Repeated starts by B before the earliest possible arrival of A would rule out a reaction to that particular click. To implicate the sound itself, the waveform must improve forecasts beyond arrival time and both histories on new dates. None of these tests alone identifies a recipient or a meaning.

**Tried on existing recordings.** [Sound or beat](off-beat-join.md) ([#1336](https://github.com/DenisSergeevitch/whales2human/pull/1336)) compares A's early, late
and on-time starts at equal time in B's cycle. B started about 2.5 times as often after each. That
retires a beat readable from A's last two periods. It does not separate a reaction from a moment
both whales respond to.
