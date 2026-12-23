# Own cycle 2018: post hoc outputs after review

Added after scoring, following review on 21 December 2026. Nothing here was in the [frozen plan](own-cycle-2018-plan.md). The frozen numbers on the [result page](../theories/current/own-cycle-2018.md) stay as scored. Python 3.13.3, xlrd 2.0.2.

## Rotation null under the corrections named on #516

`own_cycle_2018_rotation.py "$D"` (about 4 min). The first row is the null as scored. "Sheet name" is the draw order of #516's scorer. Full output:

```text
O 31; observed beta cue -0.391017; flagged other rows in the rotation pool 8
draw order | flagged other rows | wrap by | E_rot | O/E_rot | premise p | p_lower | p_upper
clip number | rotated | start | 58.635271 | 0.528692 | 0.0020 | 0.0060 | 0.9960
clip number | rotated | end | 58.653307 | 0.528529 | 0.0020 | 0.0060 | 0.9960
clip number | held | start | 58.332665 | 0.531435 | 0.0020 | 0.0060 | 0.9960
clip number | held | end | 58.350701 | 0.531270 | 0.0020 | 0.0060 | 0.9960
sheet name | rotated | start | 58.480962 | 0.530087 | 0.0020 | 0.0060 | 0.9960
sheet name | rotated | end | 58.498998 | 0.529924 | 0.0020 | 0.0060 | 0.9960
sheet name | held | start | 58.214429 | 0.532514 | 0.0020 | 0.0060 | 0.9960
sheet name | held | end | 58.232465 | 0.532349 | 0.0020 | 0.0060 | 0.9960
```

## The two clips that carry most of the cue

From the frozen scorer, `own_cycle_2018.py "$D"`, rerun unchanged after review. Columns: intervals, events, E_rot, O, E_own, Δ.

```text
   sw140b_Coda_25: 34, 33, 16.551102, 11, 8.348806, 10.853489
   sw143a_Coda_7: 25, 25, 8.741483, 6, 2.783722, 9.174039
```
