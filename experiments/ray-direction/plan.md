# Can eight arrivals point to one moving source?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

## What we already know

[#3437](https://github.com/DenisSergeevitch/whales2human/pull/3437)
gives a motion bound with two recorders and direct travel.
[#3461](https://github.com/DenisSergeevitch/whales2human/pull/3461)
allows missed direct paths and reflections in two tag excerpts.
Here we revisit the **four** drifting recorders in
[#4006](https://github.com/DenisSergeevitch/whales2human/pull/4006).
Of 108 selected close pairs, 23 already excluded one point emitting
at most twice in the synchronized test. Nineteen had actual stationary
solutions, leaving 66 unresolved. Two separate direct positions fit
74 cases. All these counts, selected marks and the previous methods
are known. The present direction test has been designed but has no
scores. Exploratory reuse of previously examined dates, no training
or independent test. No recipient, response, forecast or claim of
animal identity. This is a geometry test after all marks are known.

Can one position explain all inferred distances, with displacement
allowed up to the motion budget for the second emission? The earlier
test used a necessary linear constraint on squared ranges. Here the
same point must also lie in a **unit direction** from one receiver or
its mirror. Range differences and inverse distance are standard tools
in [arrival-time geometry](https://arxiv.org/abs/1402.2642).
We predict at least one new exclusion among the 66. Retiring ten
or more is a separate stronger benchmark. Keep the primary decision
even if a follow-up later changes the number still open.

## Fixed panel

Use Rychen et al., ETH Zürich, [WhaleSonic 2023–2024](https://doi.org/10.3929/ethz-b-000722140)
(2026, CC BY 4.0), [S09](../../SOURCES.md#s09-whalesonic), the
[T-1469](https://github.com/DenisSergeevitch/whales2human/pull/1469) tables by
@meowfield and the exact
[T-4006 release](https://github.com/weals-theater/whales2human/tree/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments/buoy-pairs).
Keep the [selection and four input hashes](https://github.com/weals-theater/whales2human/blob/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments/buoy-pairs/plan.md#selection)
and the [clock and position protocol](https://github.com/weals-theater/whales2human/blob/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments/buoy-pairs/clocks-plan.md).
Local station table after rounding and horizontal centring, SHA-256
over LF bytes, 6bc8585b198c46b1f091c6382f4891021c9e2fe7957c2e0e5e7652e3d7ab9df4.
No new audio, wave picking, station coordinates or sensitive locations
to be distributed.

Group the ordinary and zero-window click TSVs separately by wave,
date, file, segment start and reference buoy. Require is_3of4 = 0
and all four delays. In µs round decimal t_rel_s × 10⁶ plus tau_ms
× 1000 to nearest integer, ties even. Sort by reference time then
line. Consider all pairs with reference gap in (0,40000] µs.
Take the segment geometry nearest to the first reference time, first
in table on ties. Require coverage and reference gap ≤ 2h/c + 2 ms
at the original absolute reference depth h. Keep all eligible tracks.
Expect 15,301 input rows, 1,786 incomplete, 13 pairs missing geometry,
336 covered pairs, 108 selected on four dates. No duplicate removal
beyond the upstream protocol. These pairs can share clicks, tracks
and episodes. Report by date, leaving each date out, and by unordered
track pair within segment. Removing all previously seen dates leaves
nothing. Do not treat the pairs as independent.

## Baseline and motion

Use c = 1469.1 m/s, source speed at most v = 10 m/s, straight rays,
flat surface and nonnegative source depth. No bottom path, extra
arrivals, duplicates or false picks. Each emission supplies one
direct and one reflected path at each station. Either or both can be
missed independently in the sense that any subset is allowed. Local
orders and pulse assignments can differ between stations.

Use the earlier mark's station position, first row on ties. At each
mark the T-4006 station position uses the nearest second, ties even,
plus segment start, rounded to mm. Let d_i be the distance between
the station's two samples rounded **up** to mm. Use position error
r = 2 m, picking error e = 1 ms, clock tolerance f = 1 µs. Allow
W_i = r + d_i + 1 mm + c(e+f) independently per mark. These are
scenarios, not verified error limits. Repeat with r = 5 m, e = 3 ms
and the same f as a sensitivity check.

Use the same synchronized necessary test as T-4006. The maximum
emission spacing is [c times the span of the eight marks plus the
largest separation among the eight nominal direct and mirrored
stations plus twice max W_i] / (c−v). For local gaps g_i with
c g_i > 2h_i + 2W_i also intersect with

    [(c g_i − 2h_i − 2W_i)/(c+v), (c g_i + 2h_i + 2W_i)/(c−v)].

Start at zero if no lower bound applies. Round endpoints outward to
µs, split at multiples of 1 ms with closed edges. For bin [p,q],
enumerate all 12 ordered assignments of two distinct arrivals per
buoy to first or second pulse, direct or reflected. Each local time s
bounds nominal range to the **first** source position plus its emission
time times c, using the station or its surface mirror,

    first pulse      [c s − W_i, c s + W_i]
    second pulse     [c(s−q) − W_i − v q, c(s−p) + W_i + v q].

Intersect repeated paths and tighten the reflected excess to [0,2h_i].
Deduplicate identical intervals within a buoy. Reuse the published
triangle and affine test in sync.py, including its nonnegative depth
and outward integer bounds. Reproduce the earlier verdict before
applying the new test to each surviving assignment. Keep every
assignment until a case survives or all possibilities fail.

## New direction test

For an assignment write [L_i,U_i] for the path intervals above and
p_i for their nominal virtual stations. Try each shortest range index
j with L_j ≤ min U_i. Split [L_j,min U_i] into four equal closed
pieces. For piece [l,u], let a_i = max(0,L_i−u), b_i = U_i−l.
All distance differences from the pivot are then in [a_i,b_i].
Set d_i = p_i−p_j. Keep a possible zero pivot range if every
|d_i| lies within its interval. Otherwise let w be the direction to
the first source from j, and t the inverse pivot range. Require

    2 d_i · w + 2 a_i ≤ (|d_i|²−a_i²)t,
    2 d_i · w + 2 b_i ≥ (|d_i|²−b_i²)t,
    w_depth + depth_j t ≥ 0,     t ≥ 0,     |w|² = 1.

Retain t = 0 as an outer limit. Eliminate t by combining each lower
with each upper, keeping zero-coefficient constraints. Enclose w in
[−1,1]³ with integer endpoints on a 2⁻²² grid. Use exact integer
comparisons. For up to three sweeps per box tighten each coordinate
from each linear inequality using the minimum contribution of the
others, rounding each bound **outwards**. Reject if a minimum exceeds
the bound or if the minimum squared norm exceeds one or the maximum
falls below one. Tighten absolute coordinate maxima with the other
two minima of squares, again rounding outwards. Split the widest
remaining coordinate at its integer midpoint, first axis on ties.
A surviving box after eight splits, or one too narrow to split,
means undecided. The grid encloses real coordinates, it does not
restrict them to lattice points. An exclusion requires exhaustion
of all choices. No failure of a numerical search counts as a rejection.

## Checks and reporting

Require all 19 known synchronized stationary fits to remain open.
At each nominal geometry plant the T-4006 controls, fixed clock
and stations, rounding arrivals to nearest µs. Start under the
reference station at 500 m depth. Use a single emission on both
paths. Also use a second pulse 25 ms later, displaced 0.25 m in x.
In one control take first direct and second reflected at A,C and
first reflected and second direct at B,D. In another take both paths
of pulse one at A,B and both of pulse two at C,D. Any rejection of
these 324 feasible controls invalidates the method. Check arithmetic
by a second route on exclusions and include simple artificial inputs.
Report which new exclusions permit two independent direct locations
under the earlier test. Clock, path and correspondence assumptions
limit every statement. Additional missed emissions remain possible.

A constructive search for new stationary fits, if undertaken, will
have its own plan before scoring. A positive construction and a
failure of this necessary test are different outcomes.
