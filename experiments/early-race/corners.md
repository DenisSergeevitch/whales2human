# What changes if only the raw clocks are fixed?

Performed by: @weals-theater (with OpenAI Codex)

[Map specification](broad-plan.md) · [Integer check](corners.py) · [Output](corners.txt)

Use the [same data and command](replay.md), replacing `reproduce.py` with
`corners.py`. It reads both refits with both repairs and with S01 onsets.
The [narrower certificate](enclose.py) supplies its integer hazard and
CDF arithmetic. **Changing the model here changes the answer.** With
arbitrary window-specific dependence, the three observed counts can
coexist in expectation. The example allows the probability of both
starting and each side's delay distribution given that status to change.
It retains each raw waiting-time distribution.

## Construction

V is the full C rank, uniform on [0,1], and U the full W rank. Return
by 15 s requires V ≤ c or U ≤ w. A translation taking one interval onto
another of equal length preserves uniform mass. Ignore zero-mass endpoints.
Use nonnegative strict upper bounds B for G−F through 3 s, D for G−F
from 3 to 15 s and A for F−G from 3 to 15 s. For each joined window let
g=G(3). Choose **either** q=min(g,B) **or** q=min(g,B+0.05).
For each q choose **either** h=p **or** h=k, where

    p = min(c−g, max(0,D−q))
    k = max(0, min(c−g,1−q−g−A)).

Thus there are four maps for joined windows. Each permutes four rank
intervals by translation.

| V interval | U interval | Length |
|---|---|---:|
| [0,q) | [1−q,1) | q |
| [q,g) | [0,g−q) | g−q |
| [g,g+h) | [1−q−h,1−q) | h |
| [g+h,1) | [g−q,1−q−h) | 1−g−h |

At C's return time t, G(t)=V almost surely. In the second interval
U=V−q < F(t) if that interval is nonempty. Thus C loses there.
In the first interval at least min(q,1−F(3)) win early because W has not
returned by 3 s. At most q win early in all.

* For h=p, C wins overall at most q+p in probability before conditioning.
  In the fourth interval any finite C return has U=V−q−p < F(t).
  If p=c−g, that interval has no such return.
* For h=k, C wins on the entire third interval. When k is positive,
  U=V+1−q−k−g ≥ V+A > F(t). Add k to the early lower bound.

A V above c has U=V−q−h. Hence the probability d of at least one
mark is exactly max(c,min(1,w+q+h)). For the conditional upper bounds
divide by the lower bound max(c,min(1,w+q)), and for the lower bounds
divide by one. Simultaneous finite starts have probability zero on
these maps. On any translation interval a tie requires F−G to equal
a constant. On a constant-rate time segment a nonzero mass of ties
would require identical positive densities throughout. The program checks
that no segment has both equal positive rates and equal starting hazards.
For plain windows take g=q=0 and use the full horizon for A and D.
This gives two maps.

## Why the target is attained

The table rounds outwards across both readers. In the early column, the
first q gives at most the left number and the second at least the right
number, for either h. In the totals columns, p gives at most the left
number and k at least the right number, for either q.

| Split onset | Joined early, target 41 | Joined total, target 100 | Plain total, target 326 |
|---|---:|---:|---:|
| Accumulated gaps | ≤40.121 / ≥52.783 | ≤53.752 / ≥165.152 | ≤228.124 / ≥480.035 |
| S01 | ≤40.059 / ≥52.721 | ≤53.690 / ≥165.102 | ≤228.179 / ≥480.048 |

These are **bounds** for constructed maps. They suffice without evaluating
the unresolved portions of those maps. Join the two low-early maps by
a mixture that hits the joined total of 100. Its early expectation is
below 41. Do the same with the two high-early maps to get above 41.
Mix those two solutions to hit 41, keeping 100. Independently interpolate
the two plain maps to hit 326.

Here mixtures refer to weights *after conditioning*. For any chosen
weights λᵢ and each window's actual return probabilities dᵢ, mix its
unconditional maps with weights proportional to λᵢ/dᵢ. Each dᵢ is positive.
The mixture then has exactly the desired weights after conditioning and
still has uniform raw margins. This step allows a different law in each
window. There is no common rank pairing or fitted animal mechanism here.

## Numerical certificate

[The script](corners.py) subdivides each constant-rate segment until
each integrated hazard step is ≤1/32. On each resulting interval, scaled
to unit length, a CDF is concave with second derivative of magnitude
at most (1/32)². Linear interpolation lies below it by at most 1/8192,
using the interpolation remainder. Hence either CDF difference is bounded
above by its largest endpoint upper bound plus 1/8192. The code adds an
extra probability unit for strict inequalities. Integer endpoints and
outward arithmetic use 10¹⁵ units per expected win.
`marginal_floor` is a supplementary bound from the original marginal
inequality evaluated at those endpoints. It does not enter the corner test.
Combining that floor with the low-early mixture at the target totals
brackets the infimum of early joined C wins in [40.0302901, 40.1208362]
with accumulated onsets and [39.9682211, 40.0580512] with S01 onsets.
The construction settles attainability of 41, leaving the exact minimum open.
