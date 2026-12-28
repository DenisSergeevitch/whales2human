# A fade did not reliably tell which recorder would miss the next click

T-3725 · [#4350](https://github.com/DenisSergeevitch/whales2human/pull/4350) · @ormeilu with OpenAI Codex · 28 December 2026 · exploratory

**Retire this warning.** The falling-level forecast picked the right
recorder on 25 of 37 one-sided misses. Taking just the last level got
24 right. Reversing the trend got 25. The single extra win used a
click with two possible matches on the other recorder. Only one gap
held a weaker peak followed by another strong pair.

## One beat that looks like a pause

On 1 November 2019, recorder 384 picked up another click 8,751 samples
after its last one. At 705, a weaker peak came **three samples earlier**
than that interval predicted (0.19 ms at 16 kHz). Both recordings
continued with another strong peak. The intervals to that later peak
were 16,758 and 16,755 samples. No competing strong direction passed
within 8 ms of the projection. All three forecasts picked 705.

| Recorder | Anchor, next beat, return in file samples | Above background, dB |
|---|---|---|
| 384 | 1071244, 1079995, 1088002 | 20.21, 19.24, 19.75 |
| 705 | 6366677, 6375425, 6383432 | 18.28, **17.97**, 18.69 |

At our 18 dB threshold the middle peak disappeared at 705. In the
[waveform check after scoring](../../experiments/ble-beat-loss/check.txt)
it resembled the preceding and following pulses on that instrument
(0.75 and 0.85, versus at most 0.34 at shifted times). The corresponding
384 peak also beat both shifts. But the raw peak power fell **more**
at the recorder that kept the click (0.82 versus 0.32 dB). A small
drop from closer to the threshold was enough. A turn away from one
receiver is unnecessary to explain this score. An echo or a mistaken
match could still pass.

## Which misses could we see coming?

[Earlier work](../current/ble-angle-loss.md) compared lists of directions.
[#3763](https://github.com/DenisSergeevitch/whales2human/pull/3763)
found continued clicks after labels ended. The [label grid](../current/ble-label-coverage.md)
can itself run out. [A Canadian study](../current/fade-warning.md)
asked whether fades warned of a gap on one channel. Here we listened
again to six pairs of [previously selected recordings](../../experiments/ble-missing-middle/cases.csv)
and used no track labels. Both instruments had to agree on the last
three intervals of a regular train before either next beat was counted.
At each station extrapolate the change in received level over these
intervals for one more beat. Predict loss on the weaker side.
[Plan](../../experiments/ble-beat-loss/plan.md) · [all forecasts](../../experiments/ble-beat-loss/decisions.csv)

| UTC date, 2019 | Decisions | Both heard strong | Neither | Miss at 384 / 705 alone | Correct trend / last / reversed | Weak matches |
|---|---:|---:|---:|---:|---:|---:|
| Oct 30 | 65 | 23 | 31 | 9 / 2 | 8 / 7 / 7 | 5 |
| Oct 31 | 93 | 55 | 34 | 0 / 4 | 3 / 3 / 3 | 0 |
| Nov 1 | 143 | 102 | 25 | 8 / 8 | 9 / 9 / 10 | 5 |
| Nov 2 | 0 | 0 | 0 | 0 / 0 | — | 0 |
| Nov 5 | 5 | 2 | 1 | 1 / 1 | 2 / 2 / 2 | 1 |
| Nov 11 | 49 | 39 | 6 | 3 / 1 | 3 / 3 / 3 | 2 |
| Total | 355 | 221 | 97 | 21 / 16 | 25 / 24 / 25 | 13 |

On November 2 none of the 25 regular anchors at 384 matched any of
the 40 at 705. That date has no score. Give +1 for picking the only miss, −1
for the opposite, zero otherwise. Averaging the daily means gives
+0.11065, +0.10449 and +0.10729. Without October 30 these become
+0.11908, +0.11908 and +0.12257. Omitting the busiest date, November 1,
gives +0.13481, +0.12712 and +0.12712. The rule required a lead over both
rivals after every deletion. The October 30 deletion broke that lead. By missed station it got
15/21 and 10/16, versus 14 and 10 with last level alone.

**Why only one extra win?** On October 30 the same 384 anchor at
sample 1266085 matched 705 samples 6556219 and 6562517. Both project
onto the same weak peak at 384 sample 1275660. Only the second link
made trend and last disagree. In a [later audit](../../experiments/ble-beat-loss/guard.md)
71 decisions reused at least one anchor. On the other 284 the scores
on sole misses were 18/26, 18/26 and 19/26. Looking ahead to remove
rival links would invalidate a live forecast.

**Can the witness fill the gap?** On 13/37 decisions a weaker local
peak matched within 6 ms of the projected beat, against zero for
either 120 ms shift. Ten remained within 2 ms, again versus zero.
These were 12 distinct peaks across 35 distinct missed anchors.
Another strong direction occurred within 8 ms in 16/37 cases,
including two of the 13. Only the November 1 example also had the
next strong pair on time, versus none shifted. There is no evidence
of silence in the remaining windows.

The [listener question](../current/listener-summary.md) needs identified
animals, direct paths, motion before any companion cue and shared
conditions. We have local delay patterns and no cue at an identified
whale. Do not discard apparent responses on this warning. For a test
of turning, measure orientation independently and check weaker returns
on synchronized receivers with known geometry and unique earlier links.

[Replay and credits](../../experiments/ble-beat-loss/README.md) ·
[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
