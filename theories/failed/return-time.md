# T02 · Five quick clicks did not improve the return-time forecast

When another voice started a call, could we tell **how soon the tagged whale
would start its next one**? In 206 recorded returns, adding a flag for five
clicks within half a second made the forecast slightly worse. The average
absolute timing error rose from **2.60 to 2.63 seconds**, giving each of seven
dates equal weight. The rule failed its planned test. The effect of other
cues remains open.

This exploratory follow-up to [W03](../../discoveries/paired-starts.md) uses
[Sharma et al. dialogues](../../SOURCES.md#s01-dominica-dialogues) and
[Jacobs et al. tag records](../../SOURCES.md#s06-depth-and-posture).
[Replay and all misses](../../experiments/README.md#return-time) ·
[Preserved plan](../../experiments/return-plan.md) · [Open question](../current/shared-rhythm.md).

## What the forecast knew

Start a clock at a non-wearer coda's first arrival. At 500 ms, compare
five or more marked clicks with two to four. Skip cases where the wearer
has already entered or its previous call overlapped the incoming start.
Measure seconds **from 500 ms** to its next marked start in the same excerpt,
only if observed within 16 seconds. This estimates timing conditional on a
recorded return. Partial annotation cannot establish a missing reply.

Both forecasts knew the wearer's last start interval, time since its last
start (both logged), last call duration and click count, and counts of wearer
and other starts in the 16 s before the incoming call. Both used depth,
five-second downward speed and pitch from the last 10 Hz sample at or before
incoming onset, using the [W02](../../experiments/dive.py) release buffers.
Only the second model saw the quick-opening flag. Shared activity and the
wearer's own pace might explain apparent coordination. We lack the other
animal's motion and a complete record of surrounding activity.

Fit log seconds by ridge regression on the other six dates, centering and
scaling on training rows (population SD), intercept free of penalty and
10 times squared slopes added to summed squared residuals. Exponentiate
predictions for the seconds check. The primary loss is absolute natural-log
error, which weighs proportional errors equally. Average first within each
test date, then across dates. Gain is baseline loss minus loss with the flag.

## The test failed

The [first commit](../../experiments/return-plan.md) required a gain of at
least 0.05 and a negative flag slope in every fold. **Gain was −0.012270**
and two slopes went the other way. The flag helped 86 times and hurt 120.
The unadjusted median waits were 1.48515 s for 18 quick openings and 1.48600 s
for 188 others. Five dates had both kinds, enough for the planned minimum.

| Held-out day | Returns | Quick | Baseline | With flag | Flag slope | Gain after deleting day and refitting |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 5 | 4 | 0.8300 | 0.8487 | −0.0204 | −0.0131 |
| 2014-04-24 | 4 | 0 | 0.4170 | 0.4159 | −0.0071 | −0.0263 |
| 2014-04-29 | 4 | 0 | 1.5822 | 1.5849 | −0.0164 | −0.0155 |
| 2015-03-02 | 129 | 3 | 1.5356 | 1.5597 | −0.2123 | −0.0517 |
| 2015-03-19 | 18 | 2 | 1.0642 | 1.0666 | +0.0076 | −0.0134 |
| 2015-03-26 | 30 | 8 | 1.6185 | 1.6545 | +0.0955 | −0.0060 |
| 2015-03-31 | 16 | 1 | 1.8387 | 1.8418 | −0.0267 | −0.0111 |
| Equal-date score | 206 | 18 | **1.269443** | **1.281713** | | |

On April 16 the flag moved both forecasts earlier. At S01 rows 3132→3133
it helped (1.188 to 1.117 s, observed 0.307). At 3144→3147 it hurt
(1.917 to 1.809 s, observed 11.357). Row numbers count the header as one.
The table in the replay prints every prediction and both errors.

## Could one day, assignment or head start explain it?

- Removing March 2 discarded 129 returns. Gain stayed negative, as it did
  in every deletion. These seven reused dates have overlapping histories
  and unequal support. Date deletion shows sensitivity, not a population bound.
- Rotate the flag sequence independently within each excerpt, keeping timing,
  behavior and outcomes in place. Refit 1,999 times, seed 0. Mean gain
  −0.003104. In 1,606 rotations gain equalled or beat the observed value
  (plus-one tail 0.8035, planned maximum 0.05). Only six of 37 scored excerpts
  mixed flag values, so just 55 rows could move. This control preserves local
  prevalence and cyclic order but can break associations with behavior.
- The shortest wait was 0.9 ms (99→100). Some entries may already have been
  underway. Removing all 31 waits up to 200 ms gave **+0.002981** on 175,
  a small reversal below the required gain. Restricting to role 2 with no
  third label in the preceding 16 s through forecast gave −0.016721 on 126.
- Removing any case with a possible echo or shared click in either history
  call, cue or return gave −0.004788 on 146. Replacing instruments where
  possible gave −0.011933 on 172 over six dates. Those are overlapping checks.
- A [later audit](../../experiments/return-audit.md) truncated the previous
  coda at forecast time. All events and features were identical. No scored
  activity count included a disputed wearer and no scored return reached a
  release cutoff. Codex also rebuilt intervals between wearer starts using
  decimal times and solved the penalized fit by augmented least squares.
  All 206 row pairs, 34 unscored cues and both sets of predicted seconds
  agreed at printed precision. This checks arithmetic on the same data.

## Accounting and attribution

On the seven [development dates](../../experiments/README.md#which-recordings-count),
take one tag per date (most wearer marks). The 103 excerpts contained 2,491
codas and 13,973 clicks. Of 1,525 incoming starts, exclude in order 29 without
a second click by 500 ms, 149 with wearer entry by then, 719 without two
recent wearer starts, 3 with disputed history, 230 with ongoing prior calls,
10 without usable sensor history and 145 repeat opportunities. The first
qualifying cue per last wearer start gave 240 forecasts. In 18 there was
no later wearer mark in that excerpt, in 16 it came too late. The other
206 targets were unique. The six [spent dates](dive-state.md) stayed out.

Use S01 local role 1 as the putative wearer following W02. The
[source methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC11076547/)
describe acoustic attribution with arrival direction, channel delay, frequency
and pulse structure. We inherit the labels. Other roles can pool animals.
Veto wearer histories and targets if another tag credits its own wearer with
an equal-length train differing by under 2 ms in every gap that day. This
conservative screen flagged 45 primary marks, even without a clock match.
It can flag chance matches and miss partially annotated duplicates.

Within an excerpt flag overlapping trains matching the same way (four
marks) and clicks within 2 ms across calls (266 calls). These are diagnostic
flags, not waveform adjudications. TsTo is the recorder clock. Printed decimals
do not establish physical accuracy. Unknown paths, echoes, tag alignment and
motor preparation limit ordering claims. A tag recording sound cannot show
that a whale heard it or intended a response.

**Next test.** Freeze the comparison on new, continuously annotated paired
tags with independent source assignments and synchronized movement from
both whales. Check the arrival at the recipient and score silent windows
only when coverage is verified. The present test cannot tell whether a call
makes a return more likely.
