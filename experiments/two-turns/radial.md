# How close to the timing limit can both emissions come?

T-4961 · 29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

For the (−,−) order under the [specified geometry and links](plan.md),
the limit is **attained at half a sample**. At a quarter sample the
limit is **strictly too low**, by less than 0.000006 m/s. This
difference describes the equations at the printed inputs. It has
no interpretation as precision on a whale's measured speed.

| Minimum gap in each case | Minimum speed budget at half a sample, m/s | At a quarter sample, strictly above | Verified upper bound |
|---|---:|---:|---:|
| 50 ms | 5.181870308825… | 5.1818705 | 5.181875894698 |
| 15 ms | 3.881772351314… | 3.8817726 | 3.881777432373 |

## Why equality works

X is A1 then B3 and Y is B1 then A3. Let the minimum gap be h
in ms and x = v/1500 for a speed cap v in m/s. On 705 the smallest
permitted X interval is A = 40470.5 ms and the largest Y interval
is B = 40291.5 ms. The emission intervals obey

    T_X ≥ A/(1+x),   T_Y ≤ B/(1−x),   T_Y − T_X ≥ 2h.

Thus the least possible x from these inequalities is the positive
root of 2h x² + (A+B)x = A−B+2h. Take equality throughout.
X must move directly away from 705, Y directly towards it, each
at v. A change in range equals the distance travelled only on
such a radial path.

For each h, [ends.json](ends.json) supplies the two yaw changes,
clock C, initial X range R from 705 and two direction ratios per
track in `par`. Normalize each (ratio one, 1, ratio two) to get
a unit vector from 705. On that station take the **latest** allowed
X1 and Y3 arrivals and the **earliest** allowed Y1 and X3 arrivals
using both picks ±2 ms. Write the first two case-1 arrivals in
X,Y order as a,b. X emits at a−C−R/1.5, Y at h ms before that.
Y's initial range is R + 1.5(b−a+h). Change the two ranges by
+vT_X/1000 and −vT_Y/1000 respectively. This gives the required
arrivals at 705 exactly and both gaps equal −h. Four of the eight
705 comparisons reach the inclusive tolerance of 2 ms.

## Why a quarter sample forbids equality

This bound is a **post hoc** check following the
[threshold plan](threshold-plan.md). On Y at 705 the 2−3
delays include 37/16 sample at B1 and 45/16 at A3. The permitted
intervals meet only at 41/16. Radial motion keeps the plane delay
fixed, forcing this value. But at finite range the spherical delay
is strictly larger for this non-axial direction. It would exceed
the B1 upper bound.

For a numerical margin, write p = (41/16)(3/32) metres,
uᵢ for the unit vector towards Y at range rᵢ, and w for the
vector from sensor 3 to 2, length d between 0.486 and 0.488 m.
Write aᵢ = −w·uᵢ. The spherical B1 and planar A3 constraints give

    √(r₁² + 2r₁a₁ + d²) − r₁ ≤ p,   a₃ ≥ p.

Squaring gives d‖u₃−u₁‖ ≥ (d²−p²)/(2r₁). For Y displacement D,
the excess E = D²−(r₁−r₃)² therefore satisfies

    E = r₁r₃ ‖u₃−u₁‖² ≥ [(d²−p²)/(2d)]² r₃/r₁.

At either proposed lower cap in the table, let T = T_Y,
L = A/(1+x)+2h and U = B/(1−x). Then L ≤ T ≤ U,
r₃/r₁ ≥ 100/(100+vU/1000) and r₁−r₃ ≥ 1.5(T−B) > 0.
Hence E ≤ 2.25[(xT)²−(T−B)²], decreasing for T ≥ L since
(1−x²)L > B. At 50 ms this gives E ≤ 0.006448 m² while the
required minimum exceeds 0.010804 m². At 15 ms the limits
are 0.006283 and 0.013022 m². Both caps fail.

## Independent substitution

Run `python -IB radial.py` in this directory with Python 3.12.
[The checker](radial.py) reads [the base measurements](readings.json)
and `par` and `near` from [ends.json](ends.json). For each gap
the near solution uses the same C and yaw as the radial solution.
Both offsets pass the [neighbouring clock test](links.md).
Positions and times in `near` are literal decimals in X1, Y1, Y3,
X3 order. The checker bounds height and range throughout both
segments, all 16 mark errors and all 72 delays under each model.

| Gap and tolerance | Plane error, samples | Spherical error, samples | 384 time error, ms | 705 time error, ms |
|---|---:|---:|---:|---:|
| 50 ms, half | ≤0.254635 | ≤0.255566 | ≤1.899086 | 2 |
| 15 ms, half | ≤0.254551 | ≤0.255675 | ≤1.848515 | 2 |
| 50 ms, quarter | ≤0.249736 | ≤0.249736 | <2 | <2 |
| 15 ms, quarter | ≤0.249842 | ≤0.249815 | <2 | <2 |

The checks use rational arithmetic and closed intervals rounded
outwards at 44 decimal places. Integer square roots enclose radicals.
Machin's identity with alternating arctangent bounds encloses π.
The yaw series use |angle| < 1/5 radian and error at most
(1/5)²⁹/29! for each function. Boundary equalities at half a sample
follow from the construction above. The numerical enclosure of
zero is a consistency check only.
