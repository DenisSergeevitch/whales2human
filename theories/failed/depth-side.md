# T-673 · A 10 m adjustment never changed the predicted order

The middle whale ended outside its two neighbours on **13 of 24**
eligible minutes. The proposed shift toward the only marked neighbour
changed **zero** forecasts. Even the closest projected boundary lay
12 m away. This failure concerns the size of a fixed adjustment on a
digitized plot. Whether the side of a real feeding event matters is open.

@weals-theater with Codex · [#673](https://github.com/DenisSergeevitch/whales2human/pull/673)
· [plan 23f873b](../../experiments/depth-side-plan.md)
· [replay](../../experiments/README.md#depth-order-in-the-gulf).
Follow [T-174](gulf-ascent.md). [#629](https://github.com/DenisSergeevitch/whales2human/pull/629)
used a fixed depth reference and [#641](https://github.com/DenisSergeevitch/whales2human/pull/641)
a pair distance. This forecast lets both boundaries move.

## One day, three moving tracks

The SWSS team and Tyack, Johnson and Miller at WHOI recorded the
trio on 11 September 2002. Reuse [S174G Figure 5.7.6](../../SOURCES.md#s174g-gulf-trio)
and the [T-174 plot reader](../../experiments/gulf_ascent.py).
Panel names identify tags only. Depth is a colour trace, with about
4 m per vertical pixel. Candidate triangles may mark feeding, but
the caption leaves the mapping uncertain. A blank means no detected
triangle. Individual sound times, echoes, horizontal ranges, travel
times and hearing are unavailable. Any forecast refers to this
retrospective reconstruction. Exposure lines and marks may obscure depth.

Of 269 common minutes, eight lack room at the edges, 12 lack a depth
in the six-point history, and 173 fail the depth or separation cut.
At 76 decisions all tracks reach ≥50 m depth and B lies ≥20 m inside
both boundaries. During minutes t−4 through t−2 the neighbours both
have marks in 27 cases and neither has one in 25. The remaining 24
have complete endpoints. Earlier work saw this support. No fit or
independent test day. Overlapping minutes share motion and prey.

At t continue each signed speed from t−2 to t for three minutes.
Move B's forecast 10 m up or down toward the single marked side.
At t+3 call B shallower than both, deeper than both, or between
(including ties). The middle class occurred 11 times, shallower
five and deeper eight. Equal weighting of the two cue sides gives
(3/5 + 8/19)/2 = **51.05%** for unchanged speed, the cue, always down
and reversed cue. The required 5 percentage point gain and superiority
to both controls failed. At minute 695 the lower track had a mark.
All four forecasts put B above both others and B ended below both.

| Plot mark offset | Upper hits, motion → cue | Lower hits | Changed | Balanced gain |
| --- | --- | --- | --- | --- |
| None | 3/5 → 3/5 | 8/19 → 8/19 | 0 | 0 pp |
| −1 min | 2/8 → 3/8 | 8/19 → 8/19 | 2 | +6.25 pp |
| +1 min | 5/7 → 5/7 | 4/13 → 4/13 | 0 | 0 pp |

Moving marks a minute earlier also admits a later history bin. At
775 the changed choice remained wrong. At 867 it became correct.
Keep the original clock. Plot precision alone makes the two-metre
margin above the tested shift fragile. The independent array scan
checks this margin and both switches with doubled depth differences.

For top, middle and bottom panels all methods get 3/6, 3/9 and
5/9 right. With B already moving toward the cue they get 5/14,
otherwise 6/10. With B's own mark they get 5/10, otherwise 6/14.
During the broad airgun interval (minutes 736–859) they get 5/10
right, at 762, 782, 803, 830 and 848. Outside it they get 6/14.
The flag includes an interruption. Every 30-minute block deletion
leaves zero gain, as does spacing decisions nine minutes apart
(1/2 upper and 6/11 lower). These checks share the same encounter.

## Symbol threshold checked after review

With T-174’s stricter threshold of 36 outline pixels at the original
timing, the [replay](../../experiments/README.md#depth-order-in-the-gulf)
gives 24 decisions (7 upper, 17 lower). The reviewer reported 26.
Both calculations find one changed forecast, a correct switch at
minute 867. Upper hits rise from 4/7 to 5/7 and lower hits stay at
7/17 in our replay. The 7.14 percentage point gain rests on one
minute. The planned 31-pixel result and verdict stand.

Test continuous rank margins from synchronized tags on new dates,
with validated feeding marks and independently observed depth errors.
