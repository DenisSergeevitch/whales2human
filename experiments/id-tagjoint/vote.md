# Neither recorder dominates the conflicting votes

In 253 later windows with opposing fast votes, the first device A has the larger absolute calibrated contrast 129 times (75 correct), B 124 times (67 correct). No magnitudes tie. Summing the two contrasts and following the larger magnitude always give the same answer here.

| Date | Conflicts | A larger | B larger | Correct always A | Correct always B | Correct larger |
|---|---:|---:|---:|---:|---:|---:|
| 2014-04-29 | 70 | 33 | 37 | 28 | 42 | 43 |
| 2015-03-02 | 48 | 24 | 24 | 27 | 21 | 29 |
| 2015-03-31 | 73 | 36 | 37 | 44 | 29 | 33 |
| 2015-04-01 | 62 | 36 | 26 | 33 | 29 | 37 |
| Pooled | 253 | 129 | 124 | 132 | 121 | 142 |

Equal-date conflict accuracy is 56.68% for larger magnitude, 52.44% for A and 47.56% for B. Removing April 29 reverses the gain over A to −1.48 percentage points. Gains over B stay positive at 6.60–11.68 points. A and B label recorder order within date. This [post hoc comparison](vote-plan.md) cannot identify emitters.

Run `python -IB experiments/id-tagjoint/vote.py clall.txt SENSOR_DIR` with the [#3598 inputs and credits](../tag-motion-clicks/README.md). An optional third argument selects [joint.py](joint.py). [Aggregate output](vote.txt) includes wins by selected side.
