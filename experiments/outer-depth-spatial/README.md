# When the outer tracks close in depth, do both move toward the middle point?

29 December 2026 · [T-4513 / #4654](https://github.com/DenisSergeevitch/whales2human/pull/4654)
· @SeiOkami with Codex · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/f23bbd476ebd405fe1318b9f2c69621c76b50cbc/experiments/outer-depth-spatial/plan.md)

**The depth signs did not guarantee spatial approach in the catalogue.**
Every distance here is to the middle track's estimated location in the
cue minute. On 7 of 9 earlier and 6 of 13 later episodes in which both
outer tracks moved inward in depth, at least one straight-line distance
grew. Both distances shrank in 2 of 9 and 7 of 13, respectively. Overall
they shrank in 12 of 43 and 11 of 31 episodes with complete positions.

[#4513](../outer-depth/README.md) asked whether the middle click pace
improved forecasts of both outer depth changes. This audit uses its
same first qualifying triple and later minute per recording, with the
middle point fixed at the cue minute and no requirement that the middle
track continue. It adds range and bearing to distinguish movement toward
a depth layer from movement toward a specific location. The two signed
inward movements are stronger than a positive sum, which can arise
from a single outer track's movement.

| Depth and geometry comparison | Earlier | Later |
| --- | ---: | ---: |
| Episodes issued | 56 | 38 |
| Both depths and geometry measured | 43 | 31 |
| Whole date runs with a complete episode | 11 | 6 |
| Both inward in depth and both nearer in space | 2 | 7 |
| Both inward in depth only | 7 | 6 |
| Both nearer in space only | 10 | 4 |
| Neither | 24 | 14 |
| Strict counterexamples with both absolute depth distances shrinking | 7 of 7 | 5 of 6 |

All 20 incomplete episodes lacked at least one final outer depth.
Adding the position fields lost none of the 74 with both final depths.
There was one earlier and no later complete vertical-positive
episode in the planned subset with at least a 20% middle speedup.
The earlier episode had a growing spatial distance. This is too little
to estimate agreement in the fast-click subset.

The [full counterexample list](results.txt) reports movement in metres
and the signed changes in horizontal and vertical squared distance.
For example, earlier episode 6 moved inward by 56 m and 70 m in depth,
while the shallower track's distance to the original middle point grew
177.125 m. The increase came from its horizontal component. In 12 of the
13 strict counterexamples both outer tracks got closer in absolute
depth to the middle point, so overshooting that depth cannot account
for those discordances.

Deleting one complete date run at a time gives strict-discordance
fractions of 60–100% earlier and 40–62.5% later. Without BLE2018-384,
the earlier count is 4 of 4 and the later count is unchanged. With
only days marked sperm whale, the corresponding counts are 3 of 5 and
6 of 13. None of the 13 counterexamples meets the planned sufficient
condition for persistence under ±5% range, ±1° bearing and ±5 m depth
perturbations. Those are hypothetical bounds. Failure of the condition
leaves robustness to localization error unresolved.

## Replay

From the repository root use Git and Python 3.11+ with the two public
Git objects named in the [plan](plan.md) available. The programs read
and hash the 13 pinned derived files directly from Git. Neither
requires network access. The Cartesian and cosine-rule calculations
agree on all classifications. The checker enumerates by trio first,
instead of scanning by minute first, and matches all 94 issued episodes.

```sh
python -I experiments/outer-depth-spatial/score.py
python -I experiments/outer-depth-spatial/check.py
```

Compare the checker with [results.txt](results.txt), allowing last-digit
rounding for floating-point movement estimates. After the first run,
the output label for squared metres was changed to ASCII for Windows
console compatibility. The rule and computations were preserved.

The [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
recordings are from the University of New Hampshire, JASCO Applied
Sciences, ADEON and NOAA NCEI. The [T-2986 tables](../../tools/whale-minutes.md)
are by @lemonleks building on @abarsegov.
[SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata)
day context comes from Bruce Martin and Jennifer Miksis-Olds.
The recordings and group split are reused from #4513.

These geometry estimates do not resolve the animals' exact locations
or cue arrival. They leave the #4513 pace forecast inconclusive.
On new encounters, measure positions independently before and after
a cue and keep both outer tracks visible even through pauses in clicks.
If a response is proposed, bound travel times to both potential
receivers and compare to each animal's previous motion.

## Post-hoc localization sensitivity

@abarsegov independently recovered all 94 issued episodes and all 13
strict discordances and showed that the original sufficient guard
leaves room for actual sign changes under its hypothetical bounds.
[Review comment](https://github.com/DenisSergeevitch/whales2human/pull/4654#issuecomment-8180214346)
· [Independent report](https://github.com/abarsegov/whales2human/blob/20e46a58c73582c5e8b9dac2e0f9feab91986e5f/experiments/outer-range/README.md)

We verified the distinction on the original pinned data. With the
middle point, bearings and depths fixed, independently changing the
four outer ranges by up to 5% permits both distances to shrink in
7/7 earlier and 4/6 later strict discordances. The minimum caps at
which this becomes possible range from 0.156% to 3.848%, rounded.
The same range budget permits at least one distance to grow in all
9 nominal joint approaches, and both distances to grow in 6/9.

In later issue 12, V's distance still grows by at least 3.860 m.
In later issue 26, U's still grows by at least 5.293 m. For each
remaining side, with all ranges held at the catalogue values, shift
its initial bearing upward and its final bearing downward by the
same amount. The shifts +0.18844°/−0.18844° for issue 12 and
+0.23530°/−0.23530° for issue 26 are small enough to lie within the
original hypothetical bearing allowance, and each makes that side
approach. The other side can keep its original position estimates.

By contrast, scaling all ranges, including the fixed middle point's
range, by one common factor k in [0.95, 1.05] leaves all 13 nominal
discordances strict. Each change in squared distance becomes Hk² + Z,
where H and Z are its original horizontal and vertical components.
For every discordance, one side has a positive value at both ends
of the factor interval and hence throughout it.

The range check takes the exact extrema of each endpoint's squared
distance as a quadratic in its range. The maximum is at an endpoint
of the allowed range interval. The minimum is at the quadratic
vertex clipped to the interval. Taking the largest initial distance
minus the smallest final distance gives the most favorable change
for approach. The independence assumption makes those extrema
jointly attainable for both sides. These are possibilities under
specified perturbations. The actual magnitudes and correlations of
localization errors remain unknown. The catalogue verdict is unchanged.

Replay from the repository root:

```sh
python -I experiments/outer-depth-spatial/followup.py
```
