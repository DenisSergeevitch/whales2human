# T-2729 · Audit a depth measured at clicks

[Result](../../theories/current/hunt-clock.md) · [Frozen rules](plan.md) ·
[PR and review](https://github.com/DenisSergeevitch/whales2human/pull/2729)

## Apply it to another study

Decide whether the target is a typical **click** or a typical **second**.
For each existing span send [clock.py](clock.py) its sorted, unique
seconds and recorded depths in metres, including both ends. Keep the
original case keys private. For example, from this folder in Python
with NumPy installed:

```python
from clock import bounds, rank_range

point, lo, hi, status = bounds([0, 100], [150, 150])
# 150, about 49 to 251 m. The unobserved gap matters.
smallest, largest, exact = rank_range([300, 295, 340], [310, 321, 345])
```

1. Change the depth measure only. Compare estimates with pressure on
   exactly those spans. Flag incompatible records and missing boundaries.
   A straight line gives a point comparison even when the speed limit
   fails. Never use such a line as a certified reconstruction.
2. At a ≥200 m gate, a run is forced in if `lo >= 200`, forced out if
   `hi < 200`, otherwise unresolved. Change the gate separately and
   rebuild exclusions, pairs and predictions. Preserve the original
   roster for comparison.
3. Only use `rank_range` for T-1376's **ordinal adjacent rank product**
   within one tag. For another score retain the intervals and bound
   that score afresh. These routines do not locate missing hunts,
   establish who clicked, prove attachment or align clocks.

## Replay

Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. Run at repository root.
The first check needs no recordings. For the other two set `D` to a
directory outside the checkout with the paths in [inputs.sha256](inputs.sha256).
Obtain the linked releases manually, unpack the 27 native pressure MATs
under `S06`, and put `clall.txt` under `S429C`. Both commands check every
pin. The scripts print aggregates only.

```sh
python3 -I experiments/hunt-clock/check.py
python3 -I experiments/hunt-clock/replay.py "$D"
python3 -I experiments/hunt-clock/strangers_check.py "$D"
```

Expect `OK`, then 1,327 runs, 421 fixed hunts, 20/4,999 at the lower
bound and 180/25,000 for the separate post hoc search. The last command
uses 50 tags and 527 hunts. Allow several minutes and a few GB of RAM.

- [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  Tiago A. Marques, [cue-rate supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd)
  (2024), “Related Files”. Credit the original multi-site DTAG field and
  annotation teams, including DSWP, SWSS and Norway 3S. No separate
  licence identified. Local analysis only. S300T reuses this source.
- [S06](../../SOURCES.md#s06-depth-and-posture), Ellen Jacobs, Shane
  Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy
  DeRuiter and Peter Teglberg Madsen (2024), [v2](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Native
  pressure and sampling rate only. sw16_134a maps to sw16_134ad here.
  sw16_115a and sw16_133b are absent from the click table.
- The [T-2373 roster](../sonar-recheck/exposed.txt) from #1953,
  [T-1632 attachment](../behaviour-labels/deployments.csv) and
  [T-1927 faults](../pressure-faults/faults.csv) are repository-derived
  inputs. Full SHA-256 checks are in [runs.py](runs.py) and
  [replay.py](replay.py). Drop the exposed after forming the original
  singletons. No claim that the remaining recordings are undisturbed.

The [encounter register](../../tools/encounter-register.md) and
[clock audit](../../theories/current/coda-clock.md) inform the overlap
limits. Credit @lazarevtill for the source check in #429 and @gulldan
for #1229. @Danikanik supplied the original #1376, #1387, #1930 and
#2373 comparisons. [#2347](https://github.com/DenisSergeevitch/whales2human/pull/2347)
tested a single gap. [#2438](../click-gaps/README.md) tested whether
a gap marks a surfacing. Here the gap threshold stays fixed. No independent
collection was scored. S1767C's Azores deployment could test the measurement
on another tag, but its native files were unavailable for this replay.

## Why the bounds work

With tolerance e and speed V, the lower path is the maximum of zero and
all zᵢ − e − V|t−tᵢ|. The upper is the minimum of zᵢ + e + V|t−tᵢ|.
Every admissible trajectory lies between them. If the cones agree with
all measurement intervals and nonnegativity at the marks, both envelopes
are themselves feasible, being V-Lipschitz. Otherwise we give that run
[0,∞] as a relaxation. Between consecutive marks only the strongest cone
from either side matters. Their meeting point splits the lower envelope
into two straight segments, with trough height (Lᵢ+Lᵢ₊₁−VΔt)/2 before
clipping to zero. Negation handles the upper envelope. Sum the time
below a candidate height on these segments, including flat pieces, then
bisect 60 times. Clipping at zero commutes with taking this median.
Outward padding is 10⁻⁶ m. Feasibility comparisons allow 10⁻⁹ m for rounding.

If the upper limit of one run is below the lower limit of another, its rank must be lower. Enumerate
orders respecting those constraints. With n hunts the integer labels
2r+1−n (r starts at zero) have variance (n²−1)/3. Charge each adjacent
product once as its second label becomes known. If the search exceeds
25 million nodes, use the min/max rank at each position from the forced
predecessors and successors. Optimising edges independently then gives
outer bounds. No final search here needed that fallback.

The intervals restrict the observed scores. The **reference** is the
historical uniform within-tag permutation of all ordinal ranks, independent
between tags. For fixed counts this law does not depend on the chosen
ordering. The smallest allowed score therefore bounds every upper tail
using the same draws. Ties can break in any order in the bound. No
midrank permutation claim follows. The 99% limits describe Monte Carlo
uncertainty about conditional tails, not biological uncertainty. Only
the fixed T-1376 comparison uses the original three-outcome .05/3 rule.
The remaining comparisons are diagnostics, with no project-wide inference.

## Changing membership

**Post hoc.** Of 79 singleton candidates, 78 supply 721 long runs.
554 must pass, 137 must fail and 30 can move, including 7 unbounded.
[gates.py](gates.py) tries both choices per uncertain run within tag,
clips admitted intervals at 200, reapplies the first-hunt and boundary
rules, and retains the lowest score per possible count. Omitted tags
contribute zero to both sums. The common denominator cancels.

137 distinct order searches give 12 variable tag counts and 107,520
vectors. For each tag and positive count, draw 25,000 independent
orders (seed 247028). Reuse draws across vectors. The chance of any
missed upper limit is at most the sum of the individual probabilities.
Use one-sided Clopper–Pearson limits at error .01/107520. The largest
exceedance count is 180, giving a simultaneous upper limit .010386.
This addresses the same conditional reference at different counts.
It cannot establish exchangeability after selection.

## Different-date pairs

**Post hoc.** In [T-1930](../strangers/plan.md) keep the gate, starts,
last marks, offsets, all 1,500 pooled pairings per setting and all
199 altered orders per control. Use the historical seed 20261223 reset
at each setting. Reuse each order and all 2,000 draws of 14 pairs for
the two log-depth measures. Count upper-tail passes at .05. Each cell
gives click → time (number changing decision in either direction).
The draws reuse tags and pairings. No independent-study uncertainty
is implied.

| Start tolerance | Control | Same depth | Nearer in one dive |
| --- | --- | ---: | ---: |
| 10 min | Scatter | 57 → 61 (58) | 22 → 35 (51) |
| | Shuffle | 118 → 119 (113) | 82 → 94 (118) |
| | Slide | 92 → 84 (84) | 66 → 78 (102) |
| | Short | 114 → 108 (122) | 152 → 177 (213) |
| 180 min | Scatter | 98 → 104 (96) | 42 → 34 (64) |
| | Shuffle | 144 → 144 (128) | 73 → 63 (96) |
| | Slide | 119 → 122 (111) | 129 → 92 (143) |
| | Short | 139 → 150 (117) | 184 → 186 (236) |

At 180 min the short-shift same-depth rate moves from 6.95% to 7.50%,
crossing the descriptive 7% line on this seed. None exceeds 10%.
No re-evaluation of the three non-depth endpoints or other seeds.

## Failure log and independent checks

- The first 100,000-node cap returned a conservative −.02860 lower
  bound. A separate dynamic program completed the largest search
  (3,440,000 orders). Raising the cap for exact agreement gave −.02294.
  A test ramp at exactly 200 initially rounded just below it. Returning
  the upper bisection endpoint fixed that case. No measured inclusion
  changed. The rate calculation uses the original divide-then-multiply
  order after a check found last-bit differences but no rank changes.
- Separate Codex workers reconstructed spans without this implementation,
  inverted the time distribution by sorted knots, and checked pressure
  with a separate reader. All 1,327 keys, endpoints, original gates,
  boundary flags and buzz counts matched. Both rosters under both gates,
  all 154 pressure joins and exclusions, 670 held-out targets and their
  two predictions matched (largest prediction discrepancy <4×10⁻¹¹ m).
  All 721 singleton interval bounds agreed within 10⁻¹¹ m. Independent
  rank extrema, all 4,999 reference scores, the 101 tag/count minima for the 78 tags
  with long runs, including possible omissions, and synthetic rejection counts
  agreed to rounding. These are code checks on shared material.
- T-1930's original reader and scorer checked all 50 series and the first
  four accepted pairs for each start tolerance. The eight paired panels
  matched all missing cells and finite scores within 4×10⁻¹⁴.
  Independent scratch programs and private row comparisons are not
  required inputs. [Public checks](check.py) cover ramps, flat paths,
  contradictions, gate changes and small exhaustive rank searches.
- Post hoc exclusions use complete spans inside [on, off) with no
  intersection with any fault expanded by 1 s each side. Mean absolute
  errors were 3.99 vs 0.45 m (139 runs). Dropping the four prelisted
  suspect tags instead gave 3.91 vs 0.48 (132 runs). The tag screen
  excluded five runs on sw16_115b and sw16_134ad. We did not transplant
  coda offsets or fit clocks or scales. At sw15_061a the central 90%
  of mark residuals spans 3.20 m. Even a constant correction cannot put
  those residuals inside ±1.2 m at nominal sample times.
- For the post hoc mark check, flag absolute discrepancies above
  1 + 2/fs m, allowing the nearest pressure sample half a tick of travel
  at 4 m/s. There were 56,383 of 569,783 in 49 runs on 11 tags.
  The finite sensitivity adds max(0, largest discrepancy + 2/fs − 1)
  to the tolerance on the affected primary tag. The total-distrust
  sensitivity instead releases the two affected ranks. Both use the
  fixed roster. No correction is inferred from a residual alone.
- Other post hoc diagnostics delete a date and refit all forecast folds,
  examine the worst single deletion of the bound, and independently swap
  adjacent pairs with probability 1/2, 49,999 draws per offset, seed
  20261224. The pair test assumes exchangeable orientations given each
  pair. It is sensitive to the starting offset. The [planned](plan.md)
  checks include trend refitting, date grouping and the pressure panel.
