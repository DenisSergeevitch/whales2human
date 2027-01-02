# One direct mark drives the only lower bound above four metres

The [planned check](floor-plan.md) bounds simultaneous receiver separation at 70 positive nominal A arrivals on 31 March 2015. The 4 m and 8.28 m floors are comparison values. Neither was imposed in the calculation.

| Direct pairs | Constraint | Maximum lower bound (m) | Above 4 m | Above 8.28 m | Improved over speed |
|---:|---|---:|---:|---:|---:|
| 226 | Speed | 2.844761 | 0 | 0 | 0 |
| 226 | Speed and acceleration | 5.097220 | 1 | 0 | 5 |
| 225 | Speed | 2.844761 | 0 | 0 | 0 |
| 225 | Speed and acceleration | 2.857434 | 0 | 0 | 2 |

Removing the [critical series](../attached-source/plan.md) after selection drops one uncredited direct pair. Two speed bounds and three combined bounds weaken. No lower bound exceeds its own positive-mark cap. Other trajectory constraints can still exclude solutions.

For the speed bound, reverse triangle inequality requires actual receiver endpoints at least sound speed times absolute arrival difference apart. Move B to the actual A arrival, then both endpoints to nominal A time. This gives the planned 1495 m/s coefficient and 0.005 m subtraction. For the acceleration bound interpolate the relative position between nominal positive times. Its deviation from the chord is at most half the 4 m/s² relative acceleration limit times the product of the two bracketing durations. Triangle inequality gives the scalar inequality in the plan. The code checks the 5 m radius upper caps against #3495 and uses exact fractions throughout comparisons. No posture, pressure fit or source identity is inferred.

Run `python -IB experiments/body-axis/floor.py INPUT_DIR` with the [four pinned inputs and clock](../attached-source/plan.md) from DSWP and Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment), @lemonleks [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074), Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture) and the [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clock analysis.
