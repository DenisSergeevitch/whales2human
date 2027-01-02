# T-4225 · Can the measured starting phases distinguish a turn from a change of rhythm?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Yes for ideal waves on these inputs. The same cutoff fails on real
movement before the sound.** If the fitted wave would otherwise
continue exactly, even irregular starting phases can distinguish a
specific change of rhythm from any common rotation of that wave.
At seven seconds before the mark, real pitch already violates the
test in 852 of 853 comparable pairs. A violation alone cannot show
a response, nor can this test establish an absence of response.

This is an exploratory continuation of [T-4008](https://github.com/DenisSergeevitch/whales2human/pull/4008).
I reused its histories and knew the earlier regression result.
@abarsegov [compared starts at the same frequency](https://github.com/DenisSergeevitch/whales2human/pull/4008#issuecomment-8122944105).
@lwroo [contrasted four angles](https://github.com/DenisSergeevitch/whales2human/pull/4008#issuecomment-8127169277)
on a regular phase grid. Here each pair can start at **any** two
measured phases and amplitudes within a recording and frequency.
The [plan](plan.md) fixed the score and controls before measurement.

## What rotations can do

Picture two moments of a continued wave with angles x and x′.
Represent each by a direction on the **same great circle with the
same reference**. Their angular distance is at most |x−x′|. A common
3D rotation preserves that distance. Elevation is 90° minus angular
distance to the pole, so its difference cannot exceed |x−x′|, even
at a pole. A common offset cancels. Different reference directions,
different baselines inside a rotation or trial-specific turns need
not obey this bound. A corrected pitch reading by itself cannot
establish a common reference.

Allow **every** function h satisfying |h(x)−h(x′)| ≤ |x−x′|.
It can change between samples and cells. For a finite set of
observations the smallest uniform error allowing such a shared
function is

    R = max(0, max over i,j of |y_i−y_j| − |x_i−x_j|) / 2.

Indeed, uniform errors at most r imply |y_i−y_j| ≤ |x_i−x_j|+2r.
For sufficiency take h(x)=max_j(y_j−R−|x−x_j|). Each term is
nonexpanding, so their maximum is too. At x_i the i term gives
at least y_i−R and the pair inequalities bound all terms by y_i+R.
This handles tied inputs. A singleton requires zero error. A small
R allows a map in this larger class, which can still be physically
impossible for a rotation.

For **fixed inputs**, if both models may each miss any one output by
0.095°, their possible observation sets meet exactly when R ≤ 0.19°.
Take the midpoint of the two clean predictions for sufficiency.
These tolerances describe a hypothetical instrument and exact
continuation, with no claim about tag precision or real motion.

## What the starting angles permit

As in [T-4008](https://github.com/weals-theater/whales2human/blob/81c6d51d3a27b88bfaac747de97ce5626e261574/experiments/phase-attraction/model.md),
take the fitted coefficient z=A exp(iθ) at the issue. Over the 60
samples from 1.0 to 6.9 s, with p=2πft, compare

    x=A cos(p+θ)
    y=A cos(p+θ+arcsin(d sin(φ−θ))) / (1+d),   d=0.5.

Here φ is one unknown preferred phase. For each φ take the
largest R over time and cells within each linked group. Then take
the **fourth largest** of six groups, and minimize over φ. A lower
bound above 0.19° means separation in at least four groups for
every φ, without relying on the same pair throughout. This gives
each group one score even though one contributes 633 of 903 pairs.

The derivative of the phase change with respect to φ has absolute
value at most d, since |cos u| ≤ √(1−d² sin²u). Each output then
changes by at most A d/(1+d) degrees per radian. Half a pairwise
difference, extrema and order statistics preserve the largest such
bound. The nearest grid point is at most π/4096 radians away.
The largest measured amplitude was 10.78102°. The grid minimum
plus 1e−8 and that minimum minus the variation bound and 1e−8
give the enclosure. A second calculation checks numerical agreement.
There is no formal proof of machine rounding.

| Test | Minimum fourth-group score in degrees, rounded outwards |
|---|---:|
| Measured starting waves, ideal outputs | 0.50166 to 0.50442 |
| Require two pairs using four different windows per group | 0.43520 to 0.43796 |
| Alternative can also change the prior readings, frequency fixed | 0.37767 to 0.38044 |
| Set all amplitudes to 2° | 0.23886 to 0.23938 |
| Merge groups 3 and 5 across consecutive dates | 0.43980 to 0.44257 |

The primary grid witness is point 96 counted from zero, φ=8.4375°.
Group radii there are 0.43749, 1.34668, 0.50442, 0.83388, 1.32922
and 0.49133°. Group 1 has one pair and can give zero at other phases.
Each group omission keeps the four-group lower bound above 0.43980°.
The two-pair calculation sorts all eligible edges by decreasing
maximum radius over samples. The first edge disjoint from any
earlier edge attains the largest possible smaller radius. Edges
can belong to different cells. A pair always stays within one cell.

For uncertain prior readings, a row of the map from the 160 prior
samples to x is the post-time cosine and sine row times the two
harmonic rows of the fit pseudoinverse. Multiply its absolute sum by
0.095° to bound the possible change. Subtract the sum of both inputs'
allowances from the excess before halving. This gives a sufficient
lower bound conditional on fixed frequencies and an exact generator.
It allows each time to spend its own allowance.

**After the first test** I allowed input error in both mechanisms
and checked whether frequency selection itself was stable.
The [uncertainty analysis](uncertainty.md) certifies 183 histories
and keeps all original outputs above. A first conservative bound
fails to certify separation. The exact coefficient error box gives
a lower bound of 0.19656° on those same histories. It clears 0.19°
but loses the guarantee on five of six group omissions. The real
motion test below still fails.

## Why the real traces do not support this interpretation

[The extraction](panels.py) retained a unique putative other start
after a one-second gap in marks. The first role on the wearer's
recorder is granted retrospectively. Use a 16 s history of corrected
pitch ending immediately before the first 10 Hz sample at or after
the mark. Estimate a linear trend plus one wave. On real data y is
the observed pitch with that extrapolated line subtracted. Issue
also 7 and 30 s earlier, refitting and respacing from scratch.
All windows within one panel and date are disjoint. Windows across
panels may overlap and can contain other calls.

At onset, 1,393 candidate starts lose 24 to limits, 10 to faults,
207 to small amplitude and 104 to inadequate fit. Of 1,048 eligible
windows, 756 lose to spacing. All 12 dates pass the date rule.
There are 109 cells and 59 singletons. The [flow](panels.txt)
and [scores](distance.txt) include each date or group by its ordinal
in the [plan](plan.md), missing comparisons and each omission.

| Issue | Windows | Pairs above 0.19° / comparable pairs | Fourth group | Same anchors in all panels, pairs above | Same anchors, fourth group |
|---|---:|---:|---:|---:|---:|
| Mark | 292 | 903 / 903 | 15.237° | 104 / 104 | 9.019° |
| 7 s earlier | 292 | 852 / 853 | 17.372° | 119 / 119 | 10.224° |
| 30 s earlier | 291 | 973 / 974 | 11.938° | 143 / 144 | 8.380° |

The common subset keeps 147 windows in each panel. Its frequencies
and comparable pairs still change. Group 1 contributes no earlier
pair. Even after each group omission on this subset the earlier
fourth-group scores exceed 2.5°. Correlated maxima over 60 times
and shared windows are descriptive diagnostics. These fractions
cannot estimate a false-alarm probability in silence.

Movement need not keep its fitted frequency, amplitude, baseline
or orientation. Ordinary variation of these quantities is enough
to break the model. In particular a 16 s fit can extrapolate a
poor slope. A separate [amplitude-dependent gain and common wave](https://github.com/weals-theater/whales2human/blob/81c6d51d3a27b88bfaac747de97ce5626e261574/experiments/phase-attraction/model.md#an-exact-alternative)
can exactly mimic the planted traces even without observational
error. The common term scales with starting amplitude. This poses
a different problem from applying one function of instantaneous
angle. The [next test](../../theories/current/contraction-test.md)
requires independent evidence of stable continuation.

## Inputs and replay

Credit the Dominica Sperm Whale Project for field collection,
Jacobs et al. (2024) for [S06](../../SOURCES.md#s06-depth-and-posture)
[v2](https://doi.org/10.17632/msvscjgtfp.2) under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and
Assayag et al. (2026) for the [S19A retagging](../../SOURCES.md#s19a-retagged-deployment)
at aab40e2. S19A has no separate dataset licence identified.
Use original terms. No source rows are redistributed. Reuse all
12 recording dates as already seen. Keep other tags, S01, S429C
and reannotations in those dates. No independent encounter test.

The [fault list](../../tools/known-faults.md) and
[sensor reader](../../tools/s06.md) inform the checks in the
[plan](plan.md). Use its pressure, end, compass and posture repairs,
including @sergey-nechaev's [stays](../nose-axis/stays.csv).
Calibration can use later readings. Unknown shifts, merged voices,
shared clicks, echoes, recorder latency, role errors, annotation
gaps and common activity remain possible. No claim about identity,
direction of arrival or hearing. See the [listener guide](../../theories/current/listener-summary.md).

From a full checkout provide the unchanged
[earlier score.py](https://github.com/weals-theater/whales2human/blob/81c6d51d3a27b88bfaac747de97ce5626e261574/experiments/phase-attraction/score.py)
as a separate file. Its static tag list chooses the 12 S06 pitch
and depth files ending in `prh10.mat`. The program reads constants
from that script without executing it. Obtain those files from the
deposit and the unmodified retagged CSV from its source page.
Pass these three paths as shown. The programs use the
[input manifest](../same-call/inputs.sha256) and verify the pins
in the plan. Project text files use LF-normalized hashes. Use
`--root` with a separate full project checkout if necessary.

~~~sh
# Python 3.12.14, NumPy 2.3.5 and SciPy 1.16.2
cd experiments/contraction-test
python -IB panels.py   "$PRIOR" "$S19A" "$S06"
python -IB distance.py "$PRIOR" "$S19A" "$S06"
python -IB check.py    "$PRIOR" "$S19A" "$S06"
python -IB robust.py   "$PRIOR" "$S19A" "$S06"
python -IB box.py      "$PRIOR" "$S19A" "$S06"
~~~

Compare [the flow](panels.txt), [all results](distance.txt) and
[the verification](check.txt). The [second calculation](check.py)
shares extraction. It separately fits centered even and odd
components, evaluates the arcsine directly and sorts inputs at
each sample. For increasing x the maximum of y−x minus its
running minimum gives one direction of excess. Replacing y by
−y gives the other. The two calculations agree within 1e−9°
for all 4,096 grid points on the main, prior-error and fixed
amplitude curves. Observed pair radii agree to 1e−10°. Checks
include unchanged inputs, a polar fold, a tied input, the
constructive envelope, replacing all post-issue samples before
the fit, and exhaustive comparisons on 640 small matching examples.
This checks computation on the same records.
