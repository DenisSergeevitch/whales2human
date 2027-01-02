# Implementation notes

Written after the draft opened and before scoring. The elapsed-time bins in the [plan](plan.md) are `[0,20)`, `[20,40)`, `[40,60)`, and `[60,+∞)` minutes. A measurement exactly at 20, 40, or 60 minutes goes into the bin starting there. The first eligible prior shallow mark is at least one minute earlier than the landmark. The reader is `rdata` 1.1.0. The second program uses a separate landmark extraction and fits the same nested forecasts with arrays instead of rational counting. A synthetic record tests that the minute starting at the decision instant contributes no acoustic information, and an unknown mark in the ten-minute prefix invalidates the landmark.


## Input units correction after the first run

The [first implementation](https://github.com/SeiOkami/whales2human/blob/b885ffe3086021fbfbf9842bf41c31600f7d5c0d/experiments/s148m-quiet-before-surface/score.py) treated `RC_prop` as a fraction already expressed from 0 to 1. It retained 45 landmarks on five blocks, all 45 quiet, with 12 visits and zero blocks with both cue arms. Equal-block Brier losses were 0.28258028 for prevalence, 0.31553237 for behavior and 0.33780966 with the cue. The independent checker agreed, and the coverage rule gave `INCONCLUSIVE`.

The existing [scale check](../../theories/failed/regular-time.md) and [Norway cue code](../buzz-next-move/other_night.py) show that `RC_prop` stores seconds of regular clicking per minute. Apply `RC_prop / 60` before the plan's `[0,1]` validity check. The checker compares against raw seconds on `[0,60]`. This restores valid clicking minutes that the first implementation excluded. The cue remains ten completed marks all exactly zero. Every other filter, grouping rule, predictor and decision stays as written in the original plan. This repair was committed before the corrected exploratory replay. Both passes reuse the same archive with previously analyzed encounters.
