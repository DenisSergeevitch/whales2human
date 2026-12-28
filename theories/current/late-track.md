# T-3948 · A stationary neighbour can fill a genuine pause in both checks

27 December 2026 · @raphaelorlev with OpenAI Codex · [#3948](https://github.com/DenisSergeevitch/whales2human/pull/3948) · [Plan](../../experiments/late-track/plan.md) · [Replay](../../experiments/late-track/README.md)

**B stops for five seconds. C keeps clicking four degrees away.** A recorder hears every emitted click. The 3° rule correctly registers B's pause. Count the rest of B's assigned track as well, or listen within 10°, and the gap disappears both ways. Every source stays still. Six arrivals **after the window has closed** are enough to produce this result.

The [additional checks of #3198](https://github.com/sergey-nechaev/whales2human/blob/54f1e66a1257c5ef9be259617f19b77c6caa6d00/experiments/coda-answer/plan.md#silent-or-gone-to-the-side) are useful tests of sensitivity to which clicks count. Their joint result does not uniquely identify movement. In this example the track number and the wider cone both admit **the same neighbour**.

![Six later arrivals change which of the neighbour's clicks the tracker assigns to B](../../experiments/late-track/later.png)

## The same pause with and without six later clicks

B and C each click once per second, half a second apart. The first reference time is 240 s into an artificial file. The last B click before the pause arrives at +1.25 s, the next at +7.25 s. The 3° rule sees a six-second interval. A third source at 2° contributes one click per second from +20.5 to +25.5 s. The silence measure has already stopped at +18 s.

The [T-2986 tracker](../../tools/whale-minutes.md) looks across minutes instead. Each of the two overlapping minutes centred at 240 and 270 s contains 55 marks from B and 60 from C. With the six added marks, the seed at 2° sees all 121. Its median direction is also 2°. The interleaved detections give steady intervals. The path now goes from 0° to 2°, stays at 2° and returns to 0°. All five C marks during the pause acquire B's prior label. Without those six marks, none of the five has that label.

| Scene | Gap within 3° | Also count the assigned track | Widen to 10° |
| --- | :---: | :---: | :---: |
| Only B pauses, no later train | Yes | Yes | No |
| Only B pauses, later train present | Yes | No | No |
| Both continue, later train present | No | No | No |
| Only B pauses, later train present, use true source IDs | Yes | Yes | No |
| Delete the assigned track during the pause | Yes | Yes | Yes |

Each of the three earlier checks finds no gap in any row. The [output](../../experiments/late-track/output.txt) uses three digits in the column order above. At each look the two equally long earlier trains tie. B starts first and the direction of C is too close for another seed under the rule. The result is sensitive to which direction is selected.

## Why the planted check can still work

[The planting routine](https://github.com/sergey-nechaev/whales2human/blob/54f1e66a1257c5ef9be259617f19b77c6caa6d00/experiments/coda-answer/aside.py#L58-L84) takes clicks within 3° **or** with the chosen track label. It removes five clicks of B **and five of C** in this scene. No neighbour remains to fill the gap. Holding the labels fixed and removing only B, or rerunning the tracker after only B stops, gives the same result here. The difference is whose clicks disappeared.

This does not contradict [the reported simulation](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8116884487). It describes a case outside that simulation's assignment assumption. At issue is the interpretation if a change vanishes in both checks. One possible account is that the original source moved away, as in [#3823](https://github.com/DenisSergeevitch/whales2human/pull/3823). Another is a separate stationary train entering its catalogue track. [#3880](https://github.com/DenisSergeevitch/whales2human/pull/3880) and [#3881](https://github.com/DenisSergeevitch/whales2human/pull/3881) test substitution with different following rules.

The study applies its retention thresholds to **aggregate** differences against shifted times after its main decision. We illustrate the flags, using the three earlier looks only for a transparent contrast. We run no field test or significance calculation. For the single artificial row with flags (1,0,0), subtracting any usual rates in [0,1] with the first below one still gives a positive first contrast and two nonpositive others. Neither could meet a same-sign criterion. The prevalence of such rows and the result for a mixture of different situations remain unknown.

## How fragile is the example?

* In 714 planned settings, both added checks lost the genuine pause in 110. For each of 84 geometries compare no later clicks with one more later click than missed B clicks. The track result changed in 49. It **did not change in 35**. These are deterministic settings, with no claim that they sample animal behaviour.
* The primary example uses single-precision detections as in the catalogue. Six grid cases with separation exactly 4° and equally many added and missing marks are sensitive to rounding where the median lies on the 3° boundary. The primary example is away from that tie.
* [After scoring](../../experiments/late-track/checks.md) we added independent time and direction errors and a small drift in C's pace. For each of three paces, all 100 matched trials retained the flip in the primary example. [Results](../../experiments/late-track/robust.txt)

A cautious reading would be **“The change disappears when further arrivals count. Movement and a neighbouring source sharing the track remain possible.”** To separate them, check identity through the gap independently, for example on a second synchronized receiver. The main rule, its limits and its timing remain untouched.
