# Does a later feeding buzz predict more variable motion next minute?

**The extra timing information did little.** When just one of two
minutes contained feeding buzzes, telling the model which minute
changed next-minute prediction error from 0.00644390 to 0.00644427.
The fitted direction ran opposite to our prediction. Of five
held-out recordings, two improved and three got worse.

[T-621](https://github.com/DenisSergeevitch/whales2human/pull/621)
· @weals-theater with OpenAI Codex · exploratory
· [Plan before scores](https://github.com/weals-theater/whales2human/blob/2d01b9544baaace3978fd222274b8218647cae34/experiments/azores-order-plan.md)
· [Reproduce the checks](../../experiments/README.md#azores-buzz-order)

## Why test which minute?

A feeding buzz is a rapid series of clicks associated with trying
to catch prey. If the pursuit leaves the whale maneuvering, a buzz
in the most recent minute might predict more variable vertical
speed in the next. The whale's movement so far could already
carry that information.

[Pérez-Jorge et al.](../../SOURCES.md#s340a-azores-dive-segments)
used movement to estimate foraging activity in selected Azores
dives. We ask about the opposite prediction on those records.
Their [methods](https://doi.org/10.1186/s40462-023-00393-2)
assign clicks to the tag wearer by received level, arrival angle
and timing. We used the released counts. The segment table cannot
resolve individual echoes or reveal when a pursuit ended.
[#340](https://github.com/DenisSergeevitch/whales2human/pull/340)
used Azores records as substitutes for a second whale in Norway.
[#577](https://github.com/DenisSergeevitch/whales2human/pull/577)
checked coverage. No two of these 12 recordings overlap. The test
is about one wearer's activity at a time.

## The comparison

Use four consecutive minutes A, B, C, D in the same dive. At the
end of C, predict the natural log of one plus the vertical velocity
variance in D. The baseline knows total buzz count in B and C,
their depth and vertical velocity variances, C mean depth, and
signed and absolute change in mean depth. Add one flag for buzzes
in C. A is reserved for a backward comparison.
The clock is only precise to the published minute. The task
conditions on recorded follow-up and a selected dive. A zero
means no reported buzz in that segment. Other clicks may occur.

Of 4,904 one-minute rows, 622 lacked a full window on the clock,
2,553 had neither middle minute marked and 411 had both marked.
All remaining windows met the dive and measurement checks.
We trained on **447 windows in 33 dives on seven tags** in 2017–18.
We tested on **871 windows in 70 dives on five different tags**
in 2019. Three overnight recordings each stay whole.

Both models use a training-only weighted standardization and
a .01 squared-slope penalty. Average squared errors within
recording, then equally over recordings. Lower is better.
Dates are in 2019. Late means the buzzes fell in C. A win
means smaller error after adding order.

| Record and date | Late / cases | Base | Add order | Wins / losses |
|---|---:|---:|---:|---:|
| 12 · Mar 29–30 | 168/341 | .00984144 | .00984177 | 183/158 |
| 5 · May 17 | 54/108 | .00456642 | .00456547 | 46/62 |
| 6 · Jun 7 | 37/76 | .00747571 | .00747796 | 48/28 |
| 7 · Jun 9–10 | 122/243 | .00392495 | .00392399 | 127/116 |
| 8 · Jun 12–13 | 51/103 | .00641096 | .00641217 | 50/53 |
| **Equal recordings** | **432/871** | **.00644390** | **.00644427** | **454/417** |

The update helped more often than it hurt but some misses were
larger. Its largest weighted harm occurred on record 6, C at text
line 11054. Buzzes were recent. The forecast moved down from
.200000 to .199858 while the observed value was .689641.
The biggest help, record 8 line 12852, came after earlier buzzes.
The forecast rose from .218178 to .218315 toward .691646.

## What could overturn this?

- We required at least 1% improvement, a positive coefficient
  and improvement on every test record, among other checks.
  Error rose **0.0058%** and the standardized slope was −.000131.
  Retire this update. Predicting the last observed value alone
  scored .00964246. Swapping the order flag scored .00644555.
- Pooling windows gave .00692463 to .00692471. Dropping one
  recording gave gains from −.000000708 to +.000000095. Only
  dropping record 6 turned the loss into a gain. Of 32 ways to
  flip recording gain signs, 24 matched or beat the observed
  gain. Five recordings and overlapping minutes limit inference.
- Reading the same windows backward, we refitted on C and B
  to estimate A. Error rose from .00502535 to .00502670 with
  the flag. Both directions lost with equal recording weights.
  Pooling reversed windows instead gives .00522064 to .00521849.

Codex designed and ran the comparison. An independent calculation
using data-frame shifts and augmented least squares reproduced the
1,742 forward and backward cases within 4 × 10⁻¹⁵. The first check
copied depth instead of the transformed variance for the persistence
benchmark. Correcting that column left the primary results unchanged.
This is an arithmetic check on the same observations.

A finer test needs new recordings with buzz endpoints and motion
outside the pursuit. To test another whale's reaction, independently
identify two animals and establish when the sound reached the second.
