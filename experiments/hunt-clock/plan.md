# Does neighbouring depth survive a change of clock?

24 December 2026 · @weals-theater · frozen before the new scores

This is a retrospective measurement audit, not a new encounter test.
I read T-1229, T-1376 (+.136 on 43 tags, weak after drift removal),
T-1387 (−.176, positive prediction failed), their reviews, T-2373, T-2347
and T-2438 before choosing it. The whole S429C collection is development
material, including dates also in S06. Source inventory, clock corrections,
pins and tag intersections were available. No date is reserved.
A tag trace is a proxy for a wearer, without verified attachment throughout
or secure caller identity. No listener or message is assigned. The concern
is a baseline used to explain later behaviour. A whale can click most
at one depth. A persistent change in that preference could look like
persistent time at depth. I expect positive order dependence to survive
even a conservative switch to elapsed time. Shared prey and slow drift
could still produce it.

## Units and two fixed replays

Use [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt SHA-256
`266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
Take first row per tag and exact second, sorted by time. Keep NA for
the original gate. For tags with at least 100 distinct times, use
[T-1229](../companion-stop/companion_stop.py) usual marks (both gaps
strictly above .2 s, outside gap 9 s), split on usual gaps ≥480 s.
Each run spans its first through last usual mark inclusive. Keep duration
≥600 s and usual median depth ≥200 m (NA fails). A whole run has another
run after and either an earlier run or start ≥480 s. Test boundaries
before duration or depth cuts. Ordinal ranks are double NumPy argsort,
centred and divided by population SD. The tag's first eight characters
give the original date unit. No train/test interpretation for the replays.

1. [T-1376](../dive-memory/dive_memory.py), primary. Take only tags
   unique on their date in the **full** table, >100 times. Drop first
   qualifying hunt, retain whole hunts, require ≥4. Median of **all**
   finite depths per hunt. Score each tag by mean product of successive
   ranks, then average tags equally. Reproduce with the published random
   sequence (seed 20261222, 4,999 independent within-tag permutations
   of each row in sorted tag order for length, then pause since previous
   qualifying hunt, then depth).
2. [T-1387](../good-hunt/good_hunt.py), diagnostic. Skip sw19_248b.
   A buzz starts at the first mark of ≥10 consecutive gaps <.1 s,
   merging runs with ≤1 s between last and next first mark. Require ≥5
   whole hunts with median count ≥4 (inclusive starts in closed spans).
   Correlate ranks of buzz starts/hour on whole hunts with mean absolute
   depth distance to all hunts except current and next, minus distance
   to next. Include clipped neighbours, use finite usual median, require
   ≥4 finite pairs. Average tags within date then dates, shuffle rates
   within tags (source order, reset same seed and count). Use **upper** tails for both with add-one and 1e−12 score slack.

## Change the measure, then the gate

On fixed spans use the median over **time** of the piecewise linear path
through all finite marks. If a boundary is missing, abstain on that path,
report losses and use common complete tags for point contrasts. Also
compare all marks, usual marks and the median of means of occupied
60 s bins of finite marks from run start (floor seconds/60, include the
end, an approximation motivated by T-1369). Then rerun selection with
time median ≥200 replacing just the gate, keeping original depths, and
with both replacements. Missing path fails this new gate. Report switches
over all duration-eligible runs too. Neither gate corrects the run edges.

**One decision.** For fixed T-1376, bound every continuous nonnegative
path within 1 m of every finite listed depth at its time with vertical
speed at most 4 m/s (a stress assumption as in T-2347, no guarantee about
tag accuracy). Allow independent paths per hunt. Pointwise lowest and
highest are the max of zero and downward cones and the min of upward
cones from marks, heights z−1 and z+1. If inconsistent, or missing an
endpoint, assign [0,+∞] for the median and flag, never drop. Otherwise
integrate the two paths for their half-time depths, expanding numerical
limits by 1e−6 m. Also count runs forced above, below or unresolved at
the gate. Strictly separated intervals force rank order. Enclose the
score over every admissible order, allowing any ordering of ties. Exact
enumeration or conservative outer bounds are acceptable, never an
uncertified search minimum. Use the **same** T-1376 depth null since
every ordinal ordering has the same permutation law. Pass only if the
original reproduces and even at the lower bound the one-sided 99%
Clopper–Pearson upper limit on the permutation tail is ≤.05/3 (retain
the original family). Otherwise robustness unproved. Distinguish a
counterexample from wide bounds. This tests measurement conditional on
exchangeable orders, not the cause of serial structure. No other test
can rescue it. All other numbers are descriptive checks.

## Challenges

- On fixed cases use midranks, omit each tag/date, split by T-1229
  Norway prefixes, and omit T-2373 exposed tags **after** selection.
  Also group consecutive date codes within year into connected blocks
  as a sensitivity to overnight recording. Individual IDs across dates
  are not known. On T-1376 subtract the least-squares straight line from
  within-tag ranks against ordinal hunt number and rescale residual SD
  (floor 1e−9), refitting each permutation. Compare with uncensored
  order scores. Use 4,999 draws with seed 20261222 reset per diagnostic.
- Replay [last-depth forecast](../dive-memory/checks.py). At completion
  of the second retained hunt and each subsequent one, forecast the next
  retained depth if it exists (conditional retrospective cohort). Leave
  the entire date out of weighted least squares, equal total weight per
  training date. Intercept, Norway and prior mean vs adding last depth.
  Equal-date RMSE and gain in MSE on held-out rows, by date as well.
  No assertion that future inclusion is known in real time.
- S06 v2 pressure on the same runs, a measurement check only. Match by
  name (sw16_134a → sw16_134ad), samples p[i] at i/fs. Require median
  absolute depth discrepancy ≤2 m across in-range finite clicks per tag
  against nearest sample (ties to even), no fitted scale/shift. Require
  both endpoints covered, finite samples throughout. Compare errors
  against median of in-span samples for all ≥600 s runs with finite
  endpoints and fraction within bounds, equal tag summaries. Repeat
  without sw15_091a, sw15_078c, sw16_115b and sw16_134ad (clock/scale
  concerns). No S160W phase fit to the same clicks.
- Positive and negative controls, 500 worlds per cell, seed 20261224,
  actual T-1376 tag lengths. Each 1,200 s hunt ramps from D−60 to D+60
  metres. D = 600 + 20 times a stationary standard Gaussian AR(1)
  with rho 0 or .5, independent tags. Two halves sampled every .3 and
  1.5 s inclusive with one shared midpoint. Choose dense half by a fair
  initial sign retained with probability .5 or .9 per transition,
  independently of D. Compare all-click and linear-time rejection rates
  using the fixed ordinal null and add-one .05/3 rule, Wilson 95%
  intervals. These calibrate point scores only. A useful control should
  remove excess rejections under persistent sampling with rho 0 (≤5%)
  and retain ≥80% with rho .5. True acoustic weighting is a different
  target. No absence-of-listener inference or translation check.
