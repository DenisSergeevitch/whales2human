# T-3895 · One shifted clock per tag changes the apparent precision of a pace comparison

27 December 2026 · [#3895](https://github.com/DenisSergeevitch/whales2human/pull/3895) · exploratory design audit

Performed by: @weals-theater (with OpenAI Codex)

**Giving each tag one displaced clock widened the reference distribution for simultaneous pace, and narrowed it for pace change at a nominal ten-second lag.** The actual score and every single direction's comparison values stayed fixed. [T-429](../failed/next-click.md) by @lazarevtill already found that one date carried the apparent pace match. Its negative verdict stands.

Imagine shifting B's recording two minutes later against A. Looking from B back at A puts A two minutes **earlier**. T-429 makes two directional comparisons using the same signed shift. That is possible in separate comparisons. A joint replay needs opposite signs. With three tags the shifts from A to B and B to C must also add to the shift from A to C. [T-2688](../../experiments/frog-control/plan.md) reversed signs in a different control. [T-3510](../../experiments/lag-triangles/README.md) checked consistency of candidate event lags. Here we ask how much the joint comparison can change while every tag pair retains all 216 shifts equally often in probability.

The sign and triangle rules apply to the **extra clock displacement**,
before adding the assumed 0.7 s travel time, the lag or rounding to
the 5 s grid. The resulting sample offsets need not be opposites.
For example, ±1,242.62 s becomes +1,245 s and −1,240 s after adding
0.7 s and rounding. The two 20 s windows ten seconds apart overlap.
Keeping the original split on 078c and assigning one displacement
per tag does not establish a common absolute clock.

## What changed

We replayed both listening directions of 11 measured pair segments across eight reused dates, including one triangle on 19 March 2015. Each direction contributes a standardized correlation. Average directions within a date, then give dates equal weight. All 4,774 evaluations per measure were finite (22 directions × 217 shifts including zero). The [plan](../../experiments/clock-couplings/plan.md) fixed a 15% increase in standard deviation for simultaneous pace against the second row below.

| How the displaced scores are combined | Simultaneous pace SD | Later pace change SD |
| --- | ---: | ---: |
| One signed shift across everything, as in T-429 | 0.27481 | 0.25880 |
| Same sign within each date, independent shifts across dates | 0.21561 | 0.24506 |
| Opposite signs on reversal, still one forward shift per date | 0.34160 | 0.20898 |
| One displacement per tag, all allowed triangle laws | **0.33221–0.33985** | **0.20640–0.21427** |

The planned comparison gives a **54.1–57.6% increase** for simultaneous pace. Relative to the original first row, the increase is **20.9–23.7%**. The minimum increase over the second row remains at least 48% after each date deletion, including the Norwegian sonar experiment. For the directional control, SD falls by 12.6–15.8% relative to the second row on the full sample.

On all seven single-pair dates, reversing the sign yields the same simultaneous correlation in both directions to numerical precision. The 5 s grid rounds the two effective offsets to exact opposites there. Averaging the two views then retains the variance of a single score. The later change need not do so. Even the third row cannot be read as one displacement per tag. In the March triangle, three equal nonzero shifts would require s+s=s. The last row uses all 27,936 closing triples, enforcing uniform individual shifts, date independence and an independent shift on the fourth tag relative to the third. The [derivation and reusable code](../../experiments/clock-couplings/README.md) give numerical bounds across those laws.

### Why the 15% target is easy to meet

[@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3895#issuecomment-8123109318)
pointed out that noise can pass this check. The seven single-pair
dates alone give a lower bound sqrt(7)/8 = .330719, which is
1.534 times the observed same-sign SD. This follows from the unit
variance after reversal on each date and independent shifts across
dates. It already clears 15% without any contribution from the
triangle.

For an illustrative noise calculation after review, suppose the
standardized score for a shift and its opposite have zero covariance
on each of the seven dates. Their same-sign average has variance
1/2. The remaining date has variance at most one by averaging
unit-variance scores. Thus the ratio is at least sqrt(7/4.5) = 1.247
under these design assumptions. The success concerns the coupling
of controls. It does not establish coordinated behaviour.

## Does it matter in the tail?

With one common forward shift and its sign reversed in each return
view, [eight of 216](../../experiments/clock-couplings/robust.txt)
reach the actual level score. The plus-one rank is **9/217** (4.15%).
This diagnostic still violates triangle closure.

**Post hoc.** After seeing the spreads we [recorded a second question](../../experiments/clock-couplings/tail-plan.md) before computing its answer. T-429's simultaneous score was 0.72716. None of the original 216 displaced means reached it, giving a plus-one rank of 1/217. Under the last row's laws the probability of matching or exceeding it is **1.52–1.73%**. Even the lower bound exceeds the original 0.5% one-sided threshold. Without 2 March 2015 the probability is 37.6–38.0%. Without 29 April 2014 it is 0.38–0.48%. The latter omission shows why this is a statement about the chosen roster.

A [further post hoc check](../../experiments/clock-couplings/robust.md) isolates the two changes. With independent dates and the original signs the upper tail is 0.0746–0.0750%. Reversing signs but ignoring the triangle gives 1.749–1.753%. Reversal drives the crossing here. Even allowing arbitrary dependence among all four March edges leaves a lower bound of **1.409%**, provided dates are drawn independently and each edge keeps its uniform shifts. The seven single-pair dates alone impose a standard deviation of at least √7/8 ≈ 0.331.

These are artificial reference probabilities. They have no plus-one adjustment. They do not estimate false alarms in nature or supply a corrected biological p-value. A different relation between dates or the fourth edge, or a control preserving dive phase and overlap, may give other answers.

## What another study can use

Before pooling directions decide whether your control represents one alignment. If so, draw tag shifts jointly, check every cycle and retain any dependence in the scores. A universal multiplier for the uncertainty would fail even on these two measures. A [second implementation](../../experiments/clock-couplings/README.md#independent-reconstruction) rebuilt the measurements from the source and recovered the same SD bounds and all date omissions to within 0.000001. It also checked the outer tail limits by rounding in the opposite direction. [Replay](../../experiments/clock-couplings/README.md) · [first results](../../experiments/clock-couplings/output.txt) · [later results](../../experiments/clock-couplings/tails.txt).

[Marques and the field teams including DSWP, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), 2024 supplement. All recordings had prior use. We retained the existing shared-click veto and clock exclusions. Travel time, copied and missing detections, shared dive state, overlap and assignment to animals remain uncertain. No new evidence of hearing or response, no progress change. The [listener question](listener-summary.md) needs source-resolved recordings with verified timing and coverage.
