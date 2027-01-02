# Curvature enters a same-end contrast only once

@eugeneasib with OpenAI Codex · [Plan](plan.md) · [Code](check.py) · [Numerical checks](result.txt)

At a minimum source range of eight baseline lengths, **the four hypothetical lengths permit at most 17.377 m of correction**. This falls short even after the extreme timing change in [T-3543](https://github.com/DenisSergeevitch/whales2human/pull/3543). The range condition is a hypothesis. The published minutes have no guaranteed minimum range here.

## One-sided path error

Let B = |b|, u the direction from one receiver to the source, R its range and q the cosine between u and b. In homogeneous water the exact path difference minus the plane approximation is

    E = sqrt(R² + B² − 2RBq) − R + Bq.

Projection gives E ≥ 0. With R ≥ B the endpoint values at q = ±1 are zero. The derivative vanishes when the distance from the other receiver also equals R, at q = B/(2R). The square root is concave, so this is the maximum B²/(2R). The degenerate endpoint at R = B follows by continuity. If both trains refer to the same end and both ranges are at least kB, their contrast changes by **at most B/(2k)**. Both errors are in [0, B/(2k)]. One source at the maximum and another on the opposite ray attain the bound. Adding two absolute maxima would double it. Mixing reference ends can reverse one error's sign, invalidating this improvement.

Let α be the angle between sight lines to the same event and S the second range. Then E = S(1−cos α), and S sin α ≤ B. This gives E ≤ B tan(α/2). The smaller of the two bounds applies. Widening a measured 5° cap by 3° per direction allows 11°. Even the largest B then permits only 26.770 m. The code checks right triangles with sight-line angles of 45° and 3.576°. Their corrections are 0.4142 and 0.0312 baseline lengths.

## Necessary conditions, never estimates

The three-minute fit of [T-3415](https://github.com/DenisSergeevitch/whales2human/pull/3415) leaves at least 117.910170 m after rounding down. Retaining the same bins, peaks and projections but permitting arbitrary within-peak times leaves at least 27.910170 m. For either gap g at least one ray would need range ≤ B²/(2g) and angle ≥ 2 atan(g/B). Each condition is necessary. They need not be jointly attainable. The bounds apply to every fixed candidate in the relevant family, so choosing its orientation after the fact cannot avoid them.

| Hypothetical B (m) | Original gap, range cap and angle floor | With timing freedom, range cap and angle floor |
|---|---|---|
| 89.037 | impossible for R ≥ B | 142.020 m, 34.809° |
| 212.097 | impossible for R ≥ B | 805.891 m, 14.993° |
| 257.564 | 281.313 m, 49.196° | 1188.442 m, 12.369° |
| 278.021 | 327.774 m, 45.964° | 1384.722 m, 11.465° |

These are illustrative **total** lengths using numbers from the horizontal comparison [T-3541](https://github.com/DenisSergeevitch/whales2human/pull/3541). No slant length is inferred. The calculation applies to representative rays or consistently weighted averages of per-event projections and delays. A median delay paired with a mean direction, as in the earlier reduction, can also contain a difference between those summaries. It cannot automatically inherit the exclusion. Direction error, changing paths, refraction and a failed clock model remain alternatives. No individual data from [T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) were read. There is no empirical ranking on a held-out date.

## Replay

Python 3.12 standard library. Run `python -I experiments/curvature-bound/check.py` at the project root. The script checks 20,001 cosines at each range, the analytic extremum, an opposite ray and two triangles. The angle table deliberately falls back to the range bound at 90°. Inputs are the linked project summaries by @eugeneasib. No external material. A useful check would independently establish a lower range bound and pair both measurements at each click before aggregation.
