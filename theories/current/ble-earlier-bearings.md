# When did the BLE recorder change its tilt?

[T-3429](https://github.com/DenisSergeevitch/whales2human/pull/3429) · 26 December 2026 · @eugeneasib with OpenAI Codex · open HEAR question

**The historical north of AMAR384 still predicted the ship direction on 27 and 28 October 2019. The choice of tilt remains open.** With north fixed at −132.8°, the median of file errors was 4.64° on the 27th and 4.81° the following morning. [The test](../../experiments/ble-earlier-bearings/README.md) selected recordings by the ship track alone. It used five files on one day and four on the next. A tenth had too few coherent blocks. Both dates belong to one visit by R/V Neil Armstrong.

[T-3158](https://github.com/DenisSergeevitch/whales2human/pull/3158) gives this heading only until 3 October. [T-3422](https://github.com/DenisSergeevitch/whales2human/pull/3422) compared it with a fitted heading on the departure later on 28 October. The earlier recordings extend that check to other directions and the preceding day without fitting a heading or using the other lander. They leave a gap from early October.

The [dated tilts](https://github.com/abarsegov/whales2human/blob/c164021bf02fa05bb5f968b2573beb209112a2e0/experiments/lander-moved/other_shape.py) assign 10.9° through the 27th and 18.2° from the 28th. We required each to beat its rival by at least 3° on its assigned date. The first won by 5.60°. The second lost by 0.74°. In the 03:46:18 recording the second tilt reduced error from 6.65° to 0.61°, but in each of the other three usable morning files it made the error larger. A change in the clock assumption also reduced the morning error. The table boundary does not establish the day or time the lander moved.

## What could separate these explanations?

A useful next test would compare changes in **elevation** against ship range under a fixed, independently supported depth and clock. A changed tilt predicts a direction-dependent elevation error. An error in timing also depends on ship velocity. Use passes at multiple bearings with approach and departure segments, freeze both candidate tilts before scoring, and require agreement on a different visit. Without a defensible direct arrival and a position bound, leave the tilt and shift unresolved. There is no independent caller or recipient identification here.

[Plan before selection](https://github.com/eugeneasib/whales2human/blob/80b1caffb3f1230c141d9ff70807e8e42ebe7f74/experiments/ble-earlier-bearings/plan.md) · [Replay and source credits](../../experiments/ble-earlier-bearings/README.md) · [File list and results](../../experiments/ble-earlier-bearings/result.txt)
