# How much refraction would still rule out a prompt?

28 December 2026 · @astandrik using OpenAI Codex · exploratory, before scoring the new test

[WhaleSonic S09](../../SOURCES.md#s09-whalesonic) · [T-4006](../buoy-pairs/plan.md) · [T-4242](https://github.com/DenisSergeevitch/whales2human/pull/4242) · [T-4276](https://github.com/DenisSergeevitch/whales2human/pull/4276) · [T-4535](https://github.com/DenisSergeevitch/whales2human/pull/4535)

## A prediction about what can be ruled out

On T-4242's same 47 examples, all of which T-4276 admits with 10 ms processing under a free metric, I predict at least one exclusion on **each of at least two UTC dates** even if sound speed can vary arbitrarily with depth between 1450 and 1500 m/s. One date alone fails. The question is which restrictions on propagation constrain a proposed exposure. A single verified example is interesting, two dates guard against dependence on just one geometry. No population inference. The primary statistic is the number excluded out of 47 with the number of represented dates. Report 158 common-order direct fits and 336 candidate pairs as wider denominators. The earlier single-recorder and two-array studies T-4400 and T-4535 used other waters and earlier echoes or measured angles.

For two putative emissions X and Y require information starting at X to reach Y by its emission. A response may be instantaneous. Either direction counts. In the primary test both acoustic sources are points. The first row arrives earlier at the reference buoy. Require a witness to two emissions, including the possibility of two unrelated acts, to avoid credit for impossible observations. Acoustic contacts, distinct animals, hearing and responses are unobserved. No sound can be declared a cause from these data. The test uses both pulses and later marks and cannot be a live forecast. It concerns this pulse, not a possible earlier signal.

## What is already known and how to reconstruct the panel

No new dates or holdout. All simultaneous views, waves and overlapping windows on a UTC date stay together. No fitting. Known before this plan are the parent aggregates, published sensitivities, detector selection, data fields and the navigation and speed-profile inventory. These are previously examined samples on 7, 24 and 29 December 2023 and 2, 4 and 11 January 2024, with two files on 4 January. The earlier gate includes a same-date search for four-way peaks and a 25 ms picker floor. All estimates are conditional on the chosen matches.

- Rychen et al., ETH Zürich, [WhaleSonic 2023–2024](https://doi.org/10.3929/ethz-b-000722140) (2026), CC BY 4.0. Use the four tab-separated files by @meowfield with checksums in [score.py](../buoy-pairs/score.py), as in T-1469. In the ordinary and zero exports separately keep `is_3of4=0` with all four delays. Group by wave, date, file, segment start and reference buoy. At each recorder round `10^6 t_rel_s + 1000 tau_ms` to microseconds, ties to even. Sort by the time at the reference then source line. Take all reference gaps in (0,40000] µs within a group with table geometry. Expect 15301 rows, 1786 incomplete, 13 pairs without table geometry and 336 included. No additional delay or track filter.
- Follow @weals-theater's [T-4242 selection and seven hashes](https://github.com/weals-theater/whales2human/blob/75e5dfc90d81b6072dec8237254e36bd0c89689a/experiments/buoy-order/plan.md). Require all 273 table snapshots to match. Use recorder A through D navigation at segment start plus nearest integer second to each local mark, ties to even. Take absolute depth, round to mm. Use each receiver's earlier local snapshot as nominal for both marks. Its displacement is the separation between snapshots rounded up to mm. The extra 1 mm follows T-4242. Calculations are conditional on actual positions and picking fitting the error budget. Keep receiver positions, example coordinates, clocks, unredacted matches and original data outside the contribution.
- Use T-4242 at the revision above, including its verified 1469.1 m/s two-emission examples from the [T-4006 search](https://github.com/weals-theater/whales2human/tree/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments/buoy-pairs). This requires a pair of points and times fitting all eight marks within 1 ms at the recorded positions by squared-distance comparisons. Expect 267 fits. At all four nominal receivers Y must follow X by strictly more than twice the parent distance error at 1469.1 m/s, using its outward rounding, 2 m and 1 ms plus 1 µs UTC. Expect 158. The parent's direct bearing test with 32 inverse-range bins and all signed sums gives 47. Stop on a discrepancy. Also require T-4276's metric comparison on those 47. A direct fit is admissible in our wider class. It is not evidence of the true profile or assignment.

## Fixed algorithm

Assume a static, horizontally homogeneous, isotropic ocean. Fastest travel time, no obstacles, currents or horizontal gradients. Horizontal paths at the prescribed depths can be changed freely. Speed u ≤ c(z) ≤ w. The unobserved profile is common to both emissions. Use length units of w times travel time. Let k=(u/w)². Primary u=1450, w=1500 m/s. The bounds are scenarios as in T-4242. Five files contain casts spanning 1467.379 to 1477.853 m/s in the sampled water. Two have none. The casts do not guarantee the bounds along every path.

Use integer mm, µs, exact rational ratios and outward rounding. For receiver i set

    E_i = ceil((w/u)(position + displacement_i + 1) + w(pick + 1)/1000).

Position is 2000 mm, pick 1000 µs. Nominal gaps use w times the signed time difference divided by 1000. Add E on each end, rounding lower limits down and upper limits up. Test each receiver as pivot P. For differences between receiver j and P within a row also include ceil((w/u)|z_j−z_P|) to move j vertically to P's nominal depth. Write [L,H] for each resulting interval, g for that horizontal baseline.

For either source let a be its scaled time to P, x its horizontal displacement from P, q=1/a. At the other endpoint let its scaled time be a+δ. Our layered inequality gives

    g · (x/a) = |g|² q/2 − λ δ(1+δ q/2),   k ≤ λ ≤ 1.

Use R=max over baselines of floor(|g|)−H. Abstain at this pivot if either row has R≤0. Otherwise 0≤q≤2/R. Use 32 closed equal bins for each row. For each bin [l,r] minimize the projection's lower bound over the two endpoints using H and λ=1 if H≥0 else k. For the upper bound maximize at those endpoints using L and λ=k if L≥0 else 1. If L r < −1 use ceil(|g|) for the upper bound instead. Enclose projections at 1 mm resolution and clip at ±ceil(|g|). Also project on every nonzero sum of the baselines with coefficients −1,0,1 up to overall sign, summing the intervals and clipping again. Drop empty bins. No credit for inconsistent rows.

For the proposed direction write X first, Y second, with inverse-time bins [l,r], [s,t]. Let d be the upper bound on the local scaled lag Y−X at P. A negative d excludes that order outright. For d≥0, a reply requires

    t ≥ l/(1+d l),
    || y/b − m x/a ||² ≤ 2d [t − l/(1+d l)]
    for some k/(1+d r) ≤ m ≤ 1/k.

Here b is the scaled Y time to P. In each projection take the interval for X times the entire multiplier interval by the four corners. Reject this bin pair only on strict failure of the first inequality or when the squared distance between projected intervals exceeds the squared baseline length times the right side for at least one ray. Either order remains possible for this screen unless at least one pivot rejects all its bin pairs or directly rejects by order. Require both directions rejected. Equality never excludes. The proof will give the path variation and reciprocal-time argument without a ray fit.

## Checks and reasons to stop

Compare the same pairs under the following independent changes. Leave out each receiver, then each day. Keep the 47 membership frozen despite the use of four receivers for selection. Repeat after taking pairs greedily in parent order over all 336, discarding a pair on reuse of either input row. Also report grouping by segment and unordered track pair. No resampling of individual clicks.

- Increase position and picking errors jointly to 5 m and 3 ms. Separately use 1400 to 1550 m/s. Separately allow 25 ms of excess path time per mark over fastest arrival, adding it once in each difference, in either direction. Test a possible earlier cue by adding 250 ms to the lag. These checks use the same row assignments.
- As in T-4535 separately enlarge the time allowed at the other emitter by 15 ms, and include 20 m between emission and reception points plus 20 m/s motion for those 15 ms. Add ceil(15w + (w/u)20300) mm to d. This is a sensitivity to a near-coincidence criterion, not a reaction time.
- Verify projections and every primary exclusion by a separate implementation. Test synthetic causal pairs, impossible and zero-lag examples and refraction. Require no exclusion of any of the 48 known two-emission fits admitting a response. A false exclusion, a missing fit or a disputed inequality blocks the result until resolved. Preserve failed versions and label any later changes.
- Test one rival assignment separately. Allow either pulse on either row at each receiver, one fastest arrival per emission and no duplicate. When the measured absolute local gap is strictly greater than the sum of both errors the earlier mark must belong to the triggering emission. Use only those receivers, sorted locally. Require ≥2 remaining. For the surface stress allow also a single reflection with excess between zero and 2z/u at nominal depth (plus the same position and clock errors). Drop receivers not strictly separated even after this excess, allowing their two picks to come from just one emission. Add the maximum excess of the subtracted mark for upper bounds and that of the other for lower bounds. This stress is conditional on those caps, not all multipath.

Treat a surviving exclusion as a conditional veto of this exposure. Count failure to exclude as unresolved. A wider acoustic class, out-of-bounds position or timing, additional emissions, echoes or a wrong association could defeat the inference. Additional calibration or a new analytical bound needs a separate dated plan.

## Synthetic check before scoring

The first invented 435 ms pair, with sources 1700 m apart and four buoys on the coordinate axes, did **not** yield a veto although the supplied truth precludes a response. This is a missed exclusion. It did not reject any admissible trial. Keep that failure for both uniform and two-layer water. After seeing it we tried displaced receivers with the same emissions and retained a detectable oblique layout as a positive control. This is a demonstration, not a sensitivity estimate. No change to the solver, panel or forecast. For synthetic boundary checks we use 64 deterministic layouts (seed 44004535), including an exact Snell calculation at one interface and both directions.

## Audit of the first run

The first run at fd988332ac reported 44 retained in the primary test and then stopped on a control assertion for the sorting stress. That assertion required even noncausal fits to remain feasible with sorted local assignments. On these controls the input orders differ across buoys, so sorting changes the row association that the original example fits. Of 267 fitted pairs, eight became incompatible in this check and two in its surface version. All these incompatibilities were outside the primary 47. All 48 examples explicitly admitting a reply still had that direction open or too few usable receivers. Count incompatible sorted rows separately as abstentions and keep the original guard elsewhere. The primary rule and timings are unchanged.
