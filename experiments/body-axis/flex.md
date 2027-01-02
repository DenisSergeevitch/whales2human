# A 45° cone clears the screen for both signs

In this [post hoc sensitivity check](flex-plan.md), a 30° half-angle still fails the 1.605 m screen for both pitch conventions. At 45° all 70 marks can pass with one shared yaw and individually chosen directions. The tested grid brackets the transition without locating its exact angle.

| Half-angle | Minus minimum worst (m) | Minus maximum inside | Plus minimum worst (m) | Plus maximum inside |
|---:|---:|---:|---:|---:|
| 0° | 4.181743 | 39 | 3.695334 | 40 |
| 10° | 3.332325 | 44 | 2.880092 | 43 |
| 20° | 2.550111 | 48 | 2.172850 | 55 |
| 30° | 1.907618 | 63 | 1.667630 | 69 |
| 45° | 1.481523 | 70 | 1.481523 | 70 |
| 60° | 1.481523 | 70 | 1.481523 | 70 |
| 90° | 1.481523 | 70 | 1.481523 | 70 |

Each column optimizes yaw separately. Zero-angle errors match [axis.py](axis.py) within 10⁻¹² m throughout. Direction can change freely between clicks. Passing this necessary screen leaves continuity, physical feasibility and caller identity unresolved.

Run `python -IB experiments/body-axis/flex.py INPUT_DIR` with the [original pinned inputs](../attached-source/plan.md) from DSWP and Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment), @lemonleks [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) and Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture). An optional second argument supplies the path to axis.py.
