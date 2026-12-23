# A feeding buzz missed the two-date test for predicting tail strokes

[T-958](https://github.com/DenisSergeevitch/whales2human/pull/958) · @GusevV1987 · exploratory · fixed prediction retired

**The other whale’s own history won on both dates in the planned
comparison.** On 10 August, putting more weight on a feeding buzz made a
two-whale forecast worse. On 16 August it helped, but the simpler
forecast still won. These are forecasts of **marks on published
drawings**. Neither tag supplies an observed arrival at a listener.

[First plan](https://github.com/GusevV1987/whales2human/blob/42d7b87b84a7da735498bb7f81a024c2ac5e92d7/experiments/azores-strokes/plan.md)
· [Data and credit](../../SOURCES.md#t-958-use-of-s300z)
· [Replay](../../experiments/README.md#t-958-azores-buzzes-and-stroke-marks)

## What the buzz had to add

A buzz is a burst of rapid clicks during a hunt. A second whale might
work harder in the same patch. But the two could already be at similar
stages of a dive. To tell these explanations apart we used two tags
on each of two dates in the Azores. The test follows
[@Waland2’s Norwegian study](https://github.com/DenisSergeevitch/whales2human/pull/148).
The encounters are different. The outcome, time scale and selection
also differ, so this tests the direction of the prediction.

Call the prospective source A and the whale whose strokes we forecast
B. Every four minutes on B, look back 16–20 minutes. Require a usual
search click trace on A during that window. Compare a buzz mark there
with ordinary search activity without a buzz mark. Predict the number
of stroke marks per minute over B’s next four minutes. The long delay
allows for coarse axes. A brief response could be over before we look.

**A four-minute window spans only about two to seven horizontal
drawing units.** In seconds per unit, the acoustic and motion panels
give 37/33 on 222a, 85/46 on 222b, 117/112 on 228a and 85/77 on
228b. Between 96% and 98% of the stroke marks share their plotted
time with another mark. We cannot claim adequate power to detect
small effects.

1. **B alone** uses its recent stroke rates, depth, depth changes and
   search, buzz and coda history. B must appear at least 100 m deep
   at the decision.
2. **Shared history** adds A’s three stroke rates, depth, depth changes
   and prior acoustic activity, the depth difference and time of day.
3. **Buzz** adds half a stroke per minute times the difference between
   A’s buzz flag and its predicted chance given the shared history.
   An unexpected buzz raises the forecast. Its absence lowers it.

Fit on one date and score on the other, then swap. Both directions
stay together. Average squared errors within B, then equally over
the two wearers. Lower is better. Each date had to improve by at least
1% over shared history and beat B alone, among other checks.

| August 2010 | Forecasts | B alone | Shared history | Buzz | Opposite sign | Future buzz |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 81 | **6.0720** | 6.1623 | 6.2106 | 6.1364 | 6.1372 |
| 16 | 161 | **8.3868** | 8.6907 | 8.5905 | 8.8445 | 8.7571 |

**Even choosing the size of the increase after seeing the answers
would not suffice.** For fixed predictions let e be the shared
forecast error (observed minus predicted) and r the buzz flag minus
its predicted chance. The best nonnegative multiplier saves at most
max(0, mean(r × e))² / mean(r²), or zero if r is always zero.
Give each wearer equal weight. On 10 August the best multiplier is
zero. On 16 August it is 1.187 and saves at most 0.1507, leaving
8.5400 against 8.3868 for B alone. This bound applies to that one
adjustment on the printed clocks.

### An independent reading changed one comparison

The second reader initially took A’s motion history to mean its
depth and changes in depth. Our first calculation also included its
three past stroke rates, following the plan’s instruction to use
the same motion features for A as for B. The 242 rows and B-only
errors agreed. We repeated the reader’s version after seeing the
difference. Without A’s prior stroke rates, adding the buzz changed
error from 6.1357 to 6.1604 on 10 August and from 8.4481 to 8.3592
on 16 August. **That second score beats B alone** (8.3868). Both
readings still fail on the first date. All tables here use the
original feature set.

## Who gained and who lost?

A win means smaller squared error than shared history on the same
opportunity. A tie includes cases where the update is zero. The
two rates are observed B marks per minute without and with a buzz.
Gain is the drop in mean squared error.

| B | Without / with | Rates | Win / tie / loss | Gain |
| --- | ---: | ---: | ---: | ---: |
| 222a | 6 / 38 | 8.75 / 8.68 | 14 / 19 / 11 | +0.0540 |
| 222b | 8 / 29 | 8.63 / 8.64 | 8 / 14 / 15 | −0.1506 |
| 228a | 18 / 58 | 7.83 / 7.74 | 22 / 31 / 23 | +0.0952 |
| 228b | 27 / 58 | 7.62 / 7.07 | 23 / 32 / 30 | +0.1053 |

For **228b at grid 43** the shared forecast was 9.77. A buzz
raised it to 10.12. The drawing showed 5.50. The largest misses in
the other directions all lowered a forecast that was already too low.

| B and grid from tag start | A buzz | Shared | Updated | Observed |
| --- | --- | ---: | ---: | ---: |
| 222a · 43 | No | 6.99 | 6.84 | 11.00 |
| 222b · 44 | No | 4.37 | 4.24 | 8.50 |
| 228a · 128 | No | 8.93 | 8.58 | 12.25 |

## Could the clocks or one busy stretch change this?

Yes. Moving the two drawings for tag b together by up to five minutes
in either direction changed which rows qualified. **Eight of 49**
clock combinations improved on shared history on both dates. Two
beat B alone on both, moving 222b two minutes earlier and 228b
either zero or one minute later. Only the one-minute-later case
also beat shared history on both dates. **None** reached 1% on both dates.
The best 10 August improvement was 0.71%. These are sensitivity
checks on the same dates.

| Check | 10 Aug n | Gain | 16 Aug n | Gain |
| --- | ---: | ---: | ---: | ---: |
| Original | 81 | −0.0483 | 161 | +0.1003 |
| Clock range | 80–82 | −0.1300 to +0.0380 | 160–164 | −0.0791 to +0.1735 |
| Grid two minutes later | 83 | −0.0241 | 165 | +0.0920 |
| B’s recent rate had not risen | 41 | −0.0601 | 85 | +0.2607 |
| No A buzz in the preceding block | 18 | −0.1517 | 65 | +0.1443 |
| 13:00–18:00 UTC | 76 | −0.0370 | 80 | +0.0872 |

The first day’s sign depends on which wearer we keep. Omitting
each occupied test hour separately kept the first day negative
(−0.0823 to −0.0253) and the second positive (+0.0487 to +0.1314).
Keeping only one stroke mark per minute changed the scale and gave
−0.0136 and −0.0074. This diagnostic cannot decide the test.

We also rotated the buzz residuals within each direction and date.
The equal-date gain of 0.0260 was ordinary among the 1,999 rotations
(central 95% from −0.0329 to +0.1307, upper tail 0.687 including the
observed arrangement). Counting all possible rotations puts
7,146,285 of 10,516,880 (68%) at or above our gain. Rotation can
disturb context. The future control used A’s marks 20–24 minutes
after the decision, with a
separate estimate of their chance. It beat the proposed update on
10 August. Neither control measures uncertainty across populations.

## What the drawings can establish

[Oliveira and the Azores field team](../../SOURCES.md#t-958-use-of-s300z)
assigned clicks using stereo angles, level and depth. The researchers
excluded unclear cases. We used the printed assignments without
matching whales by timing. They may use later observations. We cannot recheck echoes,
missing calls or actual source identity. The thesis reports no loud
usual clicks or buzzes from untagged whales suggesting close foraging
on these dives (p. 29). A missing mark cannot establish silence.
For example, 228b has no printed coda marks, so the model cannot
account for any unmarked codas on that tag.

The red line on Figure II.6 is keyed as the dive profile. The caption
calls red the glides between strokes. All four paths connect, and
their depths agree best with Figure II.1 at zero shift on each tag.
This supports a common time axis **within** a tag. It cannot verify
the offset **between** tags. One panel cuts off early. The 228b
panel repeats the UTC labels of 226a on a different day. The two
dive profiles differ. All four acoustic frames extend past the
reported durations, by 90 minutes on 228b. The motion frames on
222a, 228a and 228b also extend past their durations. We excluded
43, 822 and 135 stroke marks respectively outside those durations
and the paired span. The
[replay notes](../../experiments/README.md#t-958-azores-buzzes-and-stroke-marks)
give all four checks.

A [follow-up audit](../../experiments/azores-strokes/audit.md) removed
later marks without changing a single forecast input. Trimming the
recording edges left B’s own history ahead of both planned two-whale
forecasts on both dates. Moving both
b clocks five minutes earlier changed 50 of 208 shared buzz labels.
Five minutes later, both two-whale forecasts beat B alone on 10 August.
The buzz update still lost to shared history on both dates at that setting.

The clock and travel allowances in the plan were scenarios. We cannot
show that any buzz reached B. A stronger test needs the actual sound
on both synchronized tags, separate source checks, pressure and
stroke records through follow-up, and new paired hunts. Two dates
and many overlapping histories cannot resolve a species effect.
