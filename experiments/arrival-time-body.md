# How far would the recorded axes have to miss?

[Study](../theories/failed/arrival-time.md) · [Follow-up plan and amendments](arrival-time-body-plan.md) · [Code](arrival_time_body.py) · [Replay](README.md#which-clicks-could-have-arrived)

This is a post hoc challenge to the 27.5 ms example. The key distinction is between fitting the acoustic timestamps alone and fitting the direction and depth information as well. Assume X is the wearer of A and Y of B, correct first marks within ±5 ms, and direct sound. The angular allowance α covers mounting, changing orientation, and differences between sensor pitch and each required direction. Azimuth is free. There is no measured bound here on α.

## What the pressure and pitch files establish

We use the processed 10 Hz pressure and pitch in [Jacobs et al., S06](../SOURCES.md#s06-depth-and-posture), Mendeley Data v2, CC BY 4.0. At the two X marks in [S19A](../SOURCES.md#s19a-retagged-deployment), lines 2675 and 2745, take the preceding samples on the unshifted coda clock following [#488](../theories/current/coda-clock.md). A and B have depths 123.860 and 123.570 m, pitches −87.33° and −75.19°, and five-second descent rates 1.170 and 1.118 m/s. All four excerpts in the acoustic example have finite coverage with positive five-second slopes. A stationary fit through both excerpts contradicts the observed depth changes.

For comparison only, advancing A by 11.27 s gives 135.58 m and −80.56°. Moving B back by 11.27 s gives 110.53 m and −69.49°. Neither is an adopted alignment. The search-click discrepancy gives no reason by itself to shift the coda clock. See also the [orientation methods](../SOURCES.md#s90m-orientation-methods). Posture, sensor placement, alignment, sound origin, ear position and even the caller credits remain uncertain.

## Moving points

Measure a and b from the corresponding pressure sensors to X and Y at emission, f from B's pressure sensor to Y's potential reception point E when X reaches B's hydrophone. All are in metres. We use 15 m caps, and sometimes 12 m for f. The illustration with f = b−3 separates two points on one segment. It gives no anatomical estimate of their separation. Use a constant propagation speed ≥1400 m/s, motion ≤15 m/s for every point, clock rate error ρ = 0.0001, and write R = 1385 m/s.

The recorded B gap of 27.2 ms leaves at least g = 0.0172/(1+ρ) seconds after mark and rate uncertainty. With pressure sensor to hydrophone distance ≤h, the time from X arriving at E to Y emitting is at least g−(b+f+2h)/R. At h = 0.2 m, a nonpositive margin needs **b+f ≥ 23.4196 m**. This requires b ≥ 11.7098 m if b = f, or b ≥ 13.2098 m if f = b−3. An 11 m cap on both leaves over 1.02 ms, whatever the pitch. The [literature review](../discoveries/published.md) summarizes [Marcoux et al.](https://doi.org/10.1139/z06-035)'s breeding-area size estimates, with 95% of measured codas in the 9–11 m band. These estimates concern whole animals in another sample. No hard limit or probability for either wearer follows.

To use posture, let θ and β be the largest allowed angles from downward for X's source and E, their respective 90° plus pitch plus α. All tested angles are below 90°. Let d be the measured depth difference A minus B, p the possible error per depth, and t the sum of worst elapsed times from the two pressure samples to X's two hydrophone arrivals. X could have emitted up to (a+h)/R seconds earlier than the A arrival. Its depth relative to B's pressure point at the B arrival is bounded below by

    Z = d − 2p + a cos θ − 15 [t + (a+h)/R].

At unknown horizontal distance L from X to B's pressure point, place E as far away horizontally as possible. For the actual vertical separation z, horizontal projection H of the reception vector and downward component V, the excess distance from X to E over X to the pressure point is bounded by

    hypot(L+H, z−V) − hypot(L, z)
    ≤ hypot(H, max(V−2 max(Z,0),0)) = F.

Use the triangle inequality after replacing the vertical magnitudes by |z−V| and |z|. If the first is smaller, the excess is at most H. The right side increases with receptor offset and angle from downward, so take H = f sin β and V = f cos β at their limiting values. Adding h covers the distance to the actual B hydrophone. From that instant onward the point E can move against the wave at up to 15 m/s. If the wave already arrived at E the lower bound is conservative. Subtract (b+2h+F)/R from g.

For the preceding ticks, t = (0.0354+0.0368+0.010)/(1−ρ) plus up to 0.1 s per trace for alignment. A tighter treatment of the same alignment uses the nearest tick. Even including mark error each nearest tick falls within one tick of the original floor. Set t = 0.1/(1−ρ), take the smallest A depth and greatest B depth across their respective triplets, and allow the largest angle from downward on each triplet, 2.71° and 15.60° before α.

| With ±0.5 m per depth, h = 0.2 m, ±0.1 s alignment and α = 15° | Lower margin using preceding ticks | Nearest ticks and worst pitch |
| --- | ---: | ---: |
| a ≥ 15 m, b and f ≤ 15 m | +0.695 ms | +0.566 ms |
| a ≥ 10 m, b and f ≤ 15 m | −0.053 ms | +0.566 ms |
| a ≥ 5 m, b and f ≤ 15 m | −4.751 ms | −2.082 ms |
| b−a ≤ 5 m, all three ≤ 15 m | −1.321 ms | +0.566 ms |

For the last row maximize b+2h+F with b = min(15,a+5). Check a = 0, 10, 15 and the clipped root of Z = 0. Between those points b is affine and F is constant or a convex norm of a fixed horizontal and a nonnegative convex vertical component. The nearest-tick guarantee runs out at **18.54°**. A negative lower bound does not establish a reversal.

## What would actually reverse the order?

Now use a separate fixed snapshot of the two trains, exact nominal depths, zero sensor separation within each tag, unit clocks and c = 1.5 m/ms. Hold b = 15 m. Take E at fraction u = f/b on the segment from B to Y. This deliberately ignores subsequent motion. Write D = |XB|, G = |YA| and J = |XE|. To admit margins of opposite signs at least m ms from zero, the adverse schedule needs

    J − D ≥ q = c(17.2+m) − b.

For a fixed clock offset, the difference between X and Y intertag lags is (D+G−a−b)/c. Its upper limit uses the smallest recorded X lag minus the largest recorded Y lag plus 20 ms. With only first marks this gives a distance limit T = 30.9 m on D+G−a−b. All five ranks give 30.4368 m. If intervals are unchanged, the two trains must shift relative to each other by at least 2m. This uses 2m of the interval width on the two tags combined in the lag difference bound, reducing T by 2mc.

A triangle through A and Y gives J ≤ a+G+b−f and hence 2D ≤ 2a+2b+T−f−q. Tighten this using M = 2a+b+T and the exact squared-distance identity for E on BY.

    (D+q)² ≤ J² = (1−u)D² + u|XY|² − u(1−u)b²
                    ≤ (1−u)D² + u(M−D)² − u(1−u)b².
    D ≤ [u M² − q² − u(1−u)b²] / [2(q+u M)].

Use Z = d+a cos θ and cap L at the square root of the squared D limit less Z². The first distance difference in the moving calculation increases with β and decreases with z ≥ 0. At z = Z it peaks at the L cap or, if V > 2Z, the smaller of the cap and ZH/(V−2Z). Bisect α for the first time this upper bound reaches q.

For explicit examples choose horizontal and downward coordinates B = (0,0), X = (−L,Z), A = (a sin θ−L,d), Y = (b sin β,b cos β). Scan L by 0.01 m and α by 0.1°. At each location intersect the lag intervals for both trains and both first-mark differences across tags. Remove clock and travel times to obtain each emission interval. For the half-millisecond check split the required 1 ms relative shift between trains according to the narrowest remaining interval in each. Centre the starts at coincidence and apply half the shifts in either direction to every rank. Propagate both schedules forward and check all 20 recorded marks, order, and both margins.

| a (m) | Either sign, f = 15 m | Either sign, f = 12 m | ±0.5 ms, f = 15 m | ±0.5 ms, f = 12 m |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 22.06–22.1° | 48.84–48.9° | 28.68–28.7° | 60.20–60.3° |
| 5 | 30.66–30.8° | 51.71–51.9° | 35.43–35.6° | 62.27–62.4° |
| 7.5 | 34.81–35.2° | 54.31–54.5° | 39.38–39.8° | 64.09–64.2° |
| 10 | 37.95–38.6° | 56.21–56.5° | 42.31–42.9° | 65.40–65.5° |
| 15 | 42.34–43.2° | 58.80–59.1° | 46.35–47.0° | 67.15–67.3° |

Each interval brackets the least common angular allowance. Lower ends round down. Upper ends give feasible examples. In the first two columns some margins are smaller than 0.0002 ms, motivating the last two columns. Only those last columns require identical within-train intervals between schedules. At a = 15 m the half-millisecond examples use L = 27.26 m and 28.44 m. These are geometric constructions for the two trains only. No alignment, anatomical dimensions or sensory response have been established.
