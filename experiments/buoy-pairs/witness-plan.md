# Which alternatives actually fit on one clock?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

Last diagnostic after the [clock test](clocks-plan.md). Seen all
gaps and earlier results. That test excluded 23 of 108 and left all
three T-3114 pairs open for two pulses. A separate direct source
for each row fit 74/108. We have no synchronized single-stationary-
source scores. Preserve the original decisions.

1. On each of those three pairs, ask whether *one pulse* survives
   the clock test. Keep exactly the same eight marks and the same
   four allowance settings. Set p = q = 0 and assign one direct and
   one reflected arrival at each buoy. Try both orders independently
   and reuse the interval intersection and affine veto. Test also the
   108 true single-pulse controls of that plan. Losing one invalidates
   this diagnostic.
2. For the 85 open under the published precision scenario, seek a
   single stationary source emitting twice at the new positions,
   with exactly zero clock shifts, zero position adjustment and 1 ms
   picking error. Count witnesses and overlap with two direct
   locations at the same settings. A failure to find a witness
   leaves the case open. Check that no success is vetoed with the
   clock test at nominal positions.

## Constructive search

Reuse the [second plan](positions-plan.md) inversion, limits and
rounding to propose single points in space and a first candidate
time T. Try each row in order and all 16 direct or image choices
in ABCD order, direct first and D fastest. Use each mark's own
updated station. For a reflected path simply negate station depth
during inversion. Use both quadratic roots where defined, without
requiring that proposal marks keep their labels or pass any residual
threshold. The final check below tests all marks.

At a proposed point compute the two times of flight to each mark's
station, dividing the ordinary and image distances by c. Seek one
more emission time U within 2 s of T in either direction and at least
1 µs away. For the two marks at each buoy enumerate all 12 ordered
choices of distinct arrival among TD, TS, UD, US. Each T mark must
match its path within 1 ms. Each U mark puts a closed interval of
±1 ms about observed time minus time of flight on U. Intersect for
a given assignment, take the union within a buoy and intersect across
buoys. Try each resulting connected interval midpoint rounded to
nearest µs, earliest first. For each station choose the first fitting
assignment in the stated order, first label outermost. Retain the
first success. Verify final squared ranges with rational arithmetic
including both rows and the original 1 ms allowance. All eight marks
must pass.

## Additional search on just the three T-3114 pairs

If necessary, allow a single position adjustment per buoy shared
across its two marks, preserving zero clock shift. Generate proposals
as above using also mixed rows, all 16 ABCD choices in lexical order,
then the 16 path choices. Replace the proposal perturbations by
0, −1, +1, −2, +2 ms per mark, D fastest. Use 2.37 ms only to
propose U intervals at unshifted receivers, covering 1 ms plus
2 m/c. For each proposed T,U try a displacement per station on the
0.5 m grid within a ball of radius 2 m, increasing squared length
then x,y,z. Keep the same displacement on both rows and check
exactly at 1 ms as above. Verify any witness against the earlier
2 m clock test. No fitted offset applies to other examples.
