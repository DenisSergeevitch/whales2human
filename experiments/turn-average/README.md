# T-4235 · Can hidden turns explain both sensor readings?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

A turn within a sampling interval can make a vector look shorter.
With two sensors, the same mixture must also explain the angle
between the readings. **Two equally weighted rotations suffice
whenever any mixture works.** Over a longer series a violation can
always be witnessed on at most four samples. Sometimes four are
necessary. These claims assume the same nonnegative temporal
weights for both sensors and two fixed underlying vectors.

The [first plan](plan.md) follows @gulldan's
[T-2648](../../discoveries/click-imprint.md) and @EugenDeSavoyen's
[T-3557](../../theories/failed/clicks-without-direction.md).
We learned from the earlier single-vector example and reused all
nine dates. The [series plan](series-plan.md) was added after the
two-sample test. Both empirical predictions missed their criteria.
The [measurement question](../../theories/current/turn-average.md)
remains open.

## What the recordings show

Take the acceleration and magnetic field on a recording tag.
Suppose each is a local average of a vector that only rotates.
Ignore linear acceleration under this rival explanation. How
far from some central orientation must the contributing attitudes
have ranged? Give each sample its own center and allow any two
fixed field strengths and relative angle during the comparison.
The [geometric proof](geometry.md) obtains the exact minimum from
the two measured lengths and their dot product at each sample.
The result is the **minimum required spread within an average**,
distinct from a measured change in body orientation.

For each marked search click take the sample at or immediately
before its recorded time and the next sample. The median required
radius for these pairs averaged across dates is 5.58°. Using only
the stronger of the two single-channel bounds gives 4.12°.
The average of within-view median differences is 0.94°. These
are separate medians. Moving the magnetic channel by one sample
earlier or later gives 5.79° and 5.82°. Changing the alignment can
break the premise that the two averages are shared.

For each train of 48 marks one can require one pair of fields
to fit all 96 samples. The [series calculation](whole.md) shows
how to bound this optimum. The table gives equal-date averages
of medians by view. The nonzero error columns are conservative
lower bounds for hypothetical errors in each measured vector.

| Comparison | Exact readings | At most 0.1% error | At most 0.5% error |
|---|---:|---:|---:|
| At a mark, two samples | 5.58° | 1.28° | 0.00° |
| Whole 48-mark train | 23.65° | 23.01° | 20.25° |

The whole-train figure concerns the **largest** required spread
within a train. The maximum over all pairs alone gives 23.646°.
Only 81/2,445 trains require more than an additional 0.10° under
the full-series criterion, far short of the predicted majority.
This comparison is sensitive to extreme samples and duration.
A rapid turn, motion of the mounting, real acceleration, calibration
error, unequal filtering or filter weights of both signs can give
readings outside a narrow rotation model. We have no measured
duration, kernel or angular speed cap here. The calculation does
not identify which physical cause produced these values.

## Does this spread carry the recorded gap order?

From 268,425 unique listed marks on 12 deployments, 53,145 are
remainders after splitting into complete 48-mark blocks. Drop
18 blocks at wear boundaries and 17 around the midpoint. Fit
on 2,005 early blocks and compare 2,445 late ones. Every tag
passes the sample requirement. Blocks use disjoint marks but can
share context. Other tags or annotations from the same date
stay with it, including S01 and S19A. No independent test set.

Keep the first and last mark and reverse the 47 gaps. With the
same late sensor trace choose between the recorded order and that
alternative. Fit each signal's template on earlier blocks of its
own tag. Move both choices by ±17 s for the comparison. The
[plan](plan.md#scores-and-controls) specifies alignment at the
midpoint between sensor samples for pair scores, interpolation,
the five offsets, normalization and covariance. The baseline uses
the [T-2648 rule](../click-imprint/order-plan.md) on acceleration.

| Signal | Pooled correct / 2,445 | Equal dates | Shift mean | Dates ahead |
|---|---:|---:|---:|---:|
| Required joint radius | 1,233 | 51.75% | 49.09% | 7/9 |
| Larger separate bound | 1,228 | 50.99% | 51.34% | 5/9 |
| Joint minus separate | 1,234 | 50.08% | 49.31% | 5/9 |
| Magnetic sensor one sample earlier | 1,242 | 52.36% | 48.24% | 5/9 |
| Magnetic sensor one sample later | 1,264 | 51.44% | 50.35% | 6/9 |
| Original acceleration vector | 1,610 | 65.26% | 49.85% | 8/9 |

Only the original vector meets the 55% and five-point criteria.
For the joint radius, the equal-date advantage is 2.66 percentage
points. It spans 1.92 to 3.19 points on omitting one date. Joining
the consecutive dates still misses the thresholds. Under exchangeable
date signs, 13 of 512 flips are at least as favorable. This
sensitivity does not override the planned criteria. The
[aggregate results](score.txt) include the pooled flow, hits,
misses, ties, extrema and omission ranges.

**Reporting change after scoring.** The planned per-recording and
per-date calculations were completed locally. To avoid linking
derived measurements to a particular tag or date, the programs
and saved summaries report only pooled counts, aggregate rates,
column-wise extrema, omission ranges and decisions. No ordered
records, per-date tables or per-tag scores are included. The
input selection, original thresholds and scoring rules are unchanged.

This is a retrospective measurement comparison. A list can mix
animals, repeated marks or echoes. A recording tag need not be
on the emitter. Apparent timing could follow the same swimming
or searching pattern. Uncertain exposure, sound propagation,
filters and clocks prevent interpreting this as a reaction.
No claim of a missing response. See the [listener guide](../../theories/current/listener-summary.md).

## Inputs and replay

Use the [original files and hashes](plan.md#frozen-measurements).
Credit the Dominica Sperm Whale Project and field and annotation
teams. Jacobs et al. (2024) released
[S06](../../SOURCES.md#s06-depth-and-posture) [v2](https://doi.org/10.17632/msvscjgtfp.2),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Use the unchanged [S429C table](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
linked by Tiago A. Marques at f35af43, local analysis only,
no separate licence identified. [S1821W](../../SOURCES.md#s1821w-wear-estimates)
is @yesetsissenov's wear table from S06. The [reader](turn_inputs.py)
checks each input, reads the static list of views from the pinned
[T-2648 script](../click-imprint/order.py) and the sign-repair
list in the [S06 reader](../../tools/s06.py) without executing
either. Matched file suffixes and the repair list recover the
same recording choices and [sign repair](../../discoveries/compass-repair.md).
It uses raw tag coordinates, excluding depth and body-frame
quantities. See [known faults](../../tools/known-faults.md).
Recording, attachment and timing uncertainty remain.

Provide the path to the S429C file as `S429C` and the folder with
the 12 v2 MAT files named in the input list as `S06`. The working
tree must contain the pinned order list and both
[wear](../behaviour-labels/deployments.csv) and
[hash](../behaviour-labels/inputs.sha256) tables. A local Git
object suffices in a sparse checkout. Use `--root` to point to a
separate full project tree when necessary. No source rows are
included in this contribution.

~~~sh
# Python 3.12.14, NumPy 2.3.5 and SciPy 1.16.2
cd experiments/turn-average
python -IB turn_proof.py
python -IB four.py
python -IB turn_score.py "$S429C" "$S06"
python -IB verify.py "$S429C" "$S06"
python -IB series.py "$S429C" "$S06"
~~~

The first two programs require no data. Compare [geometry](proof.txt),
[four-sample example](four.txt), [order](score.txt),
[independent arithmetic](verify.txt) and [full series](series.txt).
The main [scorer](turn_score.py) uses the [two-channel formula](turn_geometry.py).
The independent implementation shares source extraction and
recalculates the radii, interpolation, reversed gaps and fitted
decisions. Its maximum radius discrepancy is 1.4×10⁻⁷° on
these data. All 44,010 decisions agree across the six signals,
three placements and 2,445 blocks. Solver endpoints can vary
slightly with numerical libraries. The [full-series method](whole.md#computing-an-interval-without-enumerating-quadruples)
includes separate lower and upper checks.
