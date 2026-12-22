# T-59 · Does a change inside a click predict a turn?

**No useful gain in this test.** On seven dates, the average error in predicting
how much the tagged whale would turn rose from **3.629° to 3.632°** when we
added a change in pulse spacing. Six dates got worse. On a separate date the
two forecasts were effectively identical.

A sperm whale click can contain several pulses. We measured the time between
the first two pulses *inside* each click. We asked whether a change in that
spacing from one incoming call to the next predicted more turning. A turn and
a turn back both count. We have no bearing to the caller, so we cannot tell
whether the tagged whale turned toward it.

[Plan before scoring](https://github.com/watchmesink/whales2human/blob/bfd95a591212479f4b81afb695d909ec62c4f47a/experiments/pulse-turn-plan.md)
· [Decisions and failures](../../experiments/cumulative-turn-plan.md)
· [Replay and all misses](../../experiments/README.md#cumulative-turning)
· [PR #59](https://github.com/DenisSergeevitch/whales2human/pull/59)

## What was predictable?

We compared two forecasts 50 ms after the third recorded click. Both used the
wearer's recent turns, pitch, depth and vertical speed, call activity and
opening durations. Both also knew the previous median pulse spacing and how
much the spacing varied within each opening. We added just the absolute
difference between the two three-click medians, capped at 0.5 ms, from
[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment).

Half a second after the forecast, rounded up to the next tag sample, we started
adding up three one-second changes of forward direction. We used pitch and
heading from [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture)
and averaged the five trailing [direction vectors](../../SOURCES.md#s59c-orientation)
at each endpoint.
The measure can miss faster reversals and can include tag movement.

| Recording date · tag | Cases | Change >0.20 ms | Baseline error | With change | Better / worse |
| --- | ---: | ---: | ---: | ---: | ---: |
| 16 Apr 2014 · 106a | 10 | 2 | 4.14606° | 4.14609° | 5 / 5 |
| 24 Apr 2014 · 114b | 16 | 0 | 2.64165° | 2.64187° | 7 / 9 |
| 29 Apr 2014 · 119a | 22 | 0 | 3.05713° | 3.06039° | 9 / 13 |
| 2 Mar 2015 · 061b | 243 | 59 | 3.20315° | 3.22131° | 118 / 125 |
| 19 Mar 2015 · 078a | 42 | 6 | 4.43079° | 4.43155° | 18 / 24 |
| 26 Mar 2015 · 085a | 98 | 14 | 2.58619° | 2.58588° | 49 / 49 |
| 31 Mar 2015 · 090b | 97 | 8 | 5.33472° | 5.33708° | 42 / 55 |
| **Development** | **528** | **89** | **3.62853°** | **3.63202°** | **248 / 280** |
| 12 Apr 2016 · 103a, separate check | 22 | 5 | 4.34918° | 4.34931° | 9 / 13 |

Errors are mean absolute errors, weighting dates equally. Extra digits show
which forecast won close comparisons. They do not describe sensor precision.
Both ridge models learned the log of one plus the turn on the other dates only.
There were enough large changes to run the planned test. Instead of the
required 0.10° improvement, error rose by **0.00350°**. The fitted slope was
slightly negative (−0.000373 per ms on the log scale). Either result alone
would have retired this prediction.

The date jackknife standard error was 0.01130°. Refitting without each date
gave savings from −0.01706° (omit 2 March) to −0.00252° (omit 29 April).
Reversing whole date effects did at least as well in 124/128 arrangements.
The folds share training examples and one wearer appears on three dates.
These checks describe sensitivity. They cannot establish an effect this small.

**Earlier movement helped.** In a later diagnostic, removing all six movement
features raised baseline error to 4.65420°. Including them helped on six dates.
Holding out all dates of a wearer together gave 3.66821° versus 3.67272° with
the pulse change across five wearer groups. These checks used development only.

## Could a few large changes tell a different story?

After development we [specified a local comparison](../../experiments/cumulative-turn-plan.md#after-development-before-challenges-or-transfer).
Match a shift above 0.20 ms to one at or below 0.20 ms in the same recording
segment within a minute, with baseline predictions within 1°. Use each source
row at most once. The larger shift preceded the larger turn in **23 of 39**
pairs. That is **19/28** on 2 March and **4/11** on the remaining three
represented dates. Subtracting the baseline forecast gave **22/39**.

Two pairs illustrate the problem. Row numbers include the header of
[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment).

| Date | Large / small row | Baseline predictions | Observed turns |
| --- | --- | ---: | ---: |
| 2 March | 412 / 379 | 8.16° / 8.15° | 19.42° / 6.84° |
| 31 March | 2569 / 2575 | 13.02° / 12.14° | 16.05° / 31.19° |

In row 328, the added contrast lowered the prediction from 10.73° to 9.81°
when the wearer actually turned 15.79°. In row 235, lowering it from 19.49°
to 17.53° helped because the turn was only 9.21°. Both contrasts reached
the cap. On the [separate date](https://github.com/watchmesink/whales2human/commit/dd181907e6d2c49b9f6c517fc344c74c63bcc91c),
both models predicted about 2.41° on row 3224. The wearer turned 11.40°.
That date has now been scored.

### Movement check

In [review of #59](https://github.com/DenisSergeevitch/whales2human/pull/59#pullrequestreview-6431063615), @DenisSergeevitch independently
reproduced the seven **observed** turns above from the [S06 sensors](../../SOURCES.md#s06-depth-and-posture)
at [S19A](../../SOURCES.md#s19a-retagged-deployment) rows 412, 379, 2569,
2575, 328, 235 and 3224. For example, 11.40° is the measured turn at
3224. About 2.41° is what each model predicted. The review checks the
movement calculation on those examples. The forecast comparison uses
all 528 development cases and 22 separate cases in the
[replay](../../experiments/README.md#cumulative-turning).

## Challenges to the interpretation

- **Timing.** Rotate the contrast sequence within recording segments, starting
  a new run after a break over 60 s. 514 cases in 60 of 71 runs could move.
  After refitting, 448/1000 scores including the observed one did at least as
  well. The shifted mean saving was −0.00535°. This preserves local activity
  better than a global shuffle, but can also break associations with posture.
- **Already turning.** For 70 cases with at most 3° of prior turning, the
  contrast cost 0.01287°. Using the sound to predict the three seconds ending
  *before* the call cost 0.01035°. Adding the current median and a role change
  to both models left a loss of 0.00003°. The time reversal is a diagnostic.
- **Attribution.** Using the original held-out forecasts, the contrast cost
  0.00217° on 271 isolated cases and 0.00118° on 116 cases with both incoming
  medians >0.20 ms from a recent call attributed to the wearer. The 69 cases
  meeting both conditions saved 0.00270°. Removing possible same-day
  matches on another tag
  left 414 cases and cost 0.00396°. These screens cannot prove caller identity.

## Could better pulse readings help?

We [remeasured the change](../../experiments/turn-measurement.md) for
74 forecasts with a second tag and 15 with public audio. Two readings can
disagree sharply. On 29 April, the gaps between clicks in two calls matched
within 0.050 ms across tags. Yet one tag gave a change of **0.008 ms**
within clicks and the other **1.975 ms** before capping.

Only **five of 89 large changes** had an alternative reading. Replacing
all available contrasts and retraining under two peak searches cost
0.00205° and 0.00411°. Even allowing each contrast to vary over its
measured range with knowledge of the outcome, the
[best possible saving was below 0.033°](../../experiments/turn-measurement.md#why-the-refit-bound-works).
This holds for these seven folds and this one added input. It leaves 439
unchecked contrasts and the original movement and acoustic controls fixed.
The extra measurements could not establish who made the sounds.

## What counted

We used one recorder per date and skipped all six [F04](dive-state.md) dates.
The seven development tags had 2,424 annotated calls and 13,861 recoverable
click marks. The separate tag had 134 calls and 659 marks. Each excluded
start counts once, at the first rule it failed.

| Screen | Development | 12 Apr 2016 |
| --- | ---: | ---: |
| Marked incoming starts | 1,571 | 87 |
| No qualifying predecessor in the same segment 0.5–15 s earlier | −250 | −15 |
| Unreliable opening gaps or pulses | −572 | −46 |
| Prior third click too late | −22 | 0 |
| Competing click within 2 ms | −38 | 0 |
| Possible delayed copy | 0 | 0 |
| Failed [S01](../../SOURCES.md#s01-dominica-dialogues) agreement | 0 | Unavailable |
| Insufficient sensor coverage | −16 | 0 |
| Within four seconds of another retained forecast | −145 | −4 |
| **Scored** | **528** | **22** |
| Distinct call rows / recording segments | 842 / 58 | 34 / 7 |

A non-focal mark means a presumed source other than the wearer. The two
incoming calls may come from different animals. [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues)
used pulse spacing among several attribution cues, and the two tables share
annotations. The apparent spacing can vary [within one animal](../../SOURCES.md#s59b-pulse-variation).
Arrival at the recorder does not establish a direct path or perception by the
wearer. Missing marks cannot establish silence. The cutoff assumes that a
reader can identify the first three clicks and their pulses as they arrive.
This tests that information in existing annotations. It does not test a live
detector. Recording angle, shared activity and caller movement remain possible
explanations for apparent responses.

For an arithmetic check I rebuilt the cases from both tables with decimal
times and direct searches for overlaps. A separate calculation used distances
between unit vectors for the angles and augmented least squares for the ridge
fit. It recovered all 550 forecasts with both errors within 10⁻⁸° of the printed
values and the same 39 matched pairs. This checks the calculation on the same
recordings.

The [F02 clock check](descent-command.md#timing-check) caught a depth discrepancy
without changing the earlier posture finding. [#60](https://github.com/DenisSergeevitch/whales2human/pull/60)
asks about a threshold and net turning on overlapping dates. Neither comparison
is independent biological replication. The next useful evidence would be new
paired tags with a separate source bearing, so the test could distinguish a turn
toward the caller from movement both animals had already begun.
