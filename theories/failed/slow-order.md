# T-3804 · A local change of beat did not reveal a drop in hunting clicks

27 December 2026 · Performed by: @weals-theater with OpenAI Codex
· [#3804](https://github.com/DenisSergeevitch/whales2human/pull/3804)
· [Plan](../../experiments/slow-order/plan.md)
· [Replay and calculator](../../experiments/slow-order/README.md)

**The prediction failed.** We expected at least 0.10 fewer hunting
clicks per second in a window following a male's slow click, compared
with the same window after a slightly moved click. The fitted drop
was **−0.010**, with a wide range from −0.179 to +0.158.
Crucially, a reduction lasting from **1 to 5 seconds** after each
click would leave this test almost unchanged. A reduction confined
to **2 to 4 seconds** would come through almost in full.

## A comparison inside one series

Male sperm whales make loud slow clicks several seconds apart.
Other whales sometimes hunt nearby. On the
[Northeast Channel recordings](../../SOURCES.md#s-aeonl-aeon-slow-clicks)
[T-2038](../../discoveries/slow-click-listeners.md) by @abarsegov
found little average change in hunting across a minute.
A [shorter comparison](../current/slow-click-summary.md) depended
on the baseline. [T-2827](../current/slow-click-beat.md) by @maxim-k
compared the hunting beat with slow clicks from other days.
It also found missing hunting clicks immediately after slow clicks.

What happens when a slow click comes a little earlier than expected?
Suppose three arrive at the recorder at 0, 6 and 12.6 seconds.
Compare the middle click with a version at **6.6 seconds**.
Both sequences have the same two gaps and the same total length.
Only their order changes. The hunting marks never move.

* Count hunting detections 2 to 4 s after each candidate time.
  In the example those windows share 1.4 s. Only **0.6 s** at
  either edge can make a difference.
* Subtract the same contrast 4 to 2 s **before** each time.
  This removes a steady rise or fall. Account for the previous
  slow click's own 2–4 s window, which can enter that comparison.
* Keep timing differences of 0.25 to 1 s. All four counting windows
  stay at least one second away from listed slow clicks. These
  deviations are too large for [filled timing marks](../current/slow-click-beat.md#does-the-detection-loss-depend-on-which-slow-ticks-are-backed-by-marks)
  at the middle point. The neighboring marks could still be fills.

This is a retrospective comparison. Constructing the alternate
clock requires a later click. The observed order can reflect
the sender's behavior or shared conditions. It was never randomized.

## Counts and uncertainty

The primary comparison covers **854 slow ticks**, repeated across
hunting directions for **1,192 comparisons**. There were 415 cases
from 301 slow series in 280 recordings on 129 dates, 46 weeks.
All recordings have been studied before. We kept the development
export of T-2827 separate. Names below refer to deployments.

| Deployment | Comparisons | After, actual / moved | Before, actual / moved | Fitted drop per second |
|---|---:|---:|---:|---:|
| AMAR511 | 620 | 995 / 992 | 967 / 952 | +0.029 |
| AMAR370 | 572 | 838 / 836 | 858 / 860 | −0.066 |
| **Both** | **1,192** | **1,833 / 1,828** | **1,825 / 1,812** | **−0.010** |
| AMAR700, separate | 661 | 1,050 / 1,013 | 1,044 / 1,028 | −0.357 |

The [fit](../../experiments/slow-order/README.md) accounts for
the different lengths of exposed edges, the previous slow click
and whether the comparison moved earlier or later. Weeks count
equally. Deleting a week gives **−0.052 to +0.028**. Neither
the target nor the consistency requirements held. The wider
range above uses these deletions to estimate uncertainty.
It **includes** a drop of 0.10. For example, on recording
AMAR511.20220507T082110Z, case 0, the fourth slow click had
three detections after it and the moved time two. Before each
there were zero.

The immediate **quarter-second** comparison does distinguish the
two clocks. It has **129** hunting marks after actual clicks versus
**199** after moved ones. A loud click can cover a hunting click
at the recorder. This check cannot measure what a hunter heard.

## How a real drop could disappear

We calculated the exact change in the score if expected hunting
detections fell by one per second after **every** listed slow
tick, holding the panel fixed. This is a unit of sensitivity.
Scale it down for smaller changes. Contributions add across ticks.

| Loss after a tick | Expected change in fitted drop |
|---|---:|
| 0–1 s | 0.0000 |
| 1–3 s | −0.0186 |
| **2–4 s** | **+0.9991** |
| 3–5 s | +0.0207 |
| 4–6 s | −0.5278 |
| **1–5 s** | **+0.0021** |

The [integer lag scan](../../experiments/slow-order/result.txt)
was planned. The [broader windows](../../experiments/slow-order/after.txt)
came afterwards. A wide drop can cover both exclusive edges of
the comparison. A later drop can even favor the moved clock.
A mixture of reductions from 1–3 s and 3–5 s, in proportions
**52.71% and 47.29%**, cancels to rounding. Both components
reduce activity. No increases are needed.

This ambiguity matters when sound reaches a hunter at an
unknown delay. A response can vary in delay across hunting
directions and still follow every real click. A future test
should measure arrivals at the hunter, estimate sensitivity
for a range of delays and include controls outside the entire
possible response window. These [reused directions](../../experiments/slow-order/README.md)
identify neither individuals nor silence.

[Listener guide](../current/listener-summary.md) ·
[Male slow clicks](../current/slow-click-summary.md)
