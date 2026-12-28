# What happens to the forecast on the same later tracks?

[T-3784](README.md) · post hoc on the same observations.
[Forecast rules](forecast-note.md) were recorded after seeing the
depth correlations. The [partner-count check](thinning-note.md)
was added after seeing the forecast loss. Neither changes the original
planned test. All numbers here are reductions in squared error relative
to forecasting zero for a standardized depth. Negative values mean
worse error.

**Changing the earlier partners of the same 362 later tracks takes
the gain from 12.37% to 1.73%.** The change is −10.65 percentage
points (95% by deployment-date −14.71 to −1.92). That could reflect
changed distances, time gaps, noise, shared prey, the loss of repeated
observations of one whale, or several of these. The distance rule
cannot distinguish those explanations.

**After review.** [@abarsegov's alternative check](review.md#a-different-way-to-remove-returns)
lets each track participate in at most one return, even across
its two roles. The smallest numerical gain is then 5.589% on
the 362 common targets but 0.019% on all 634. That restriction
and dropping every partner lacking a distance guarantee answer
different questions.

## Keep the later track fixed

Follow [@abarsegov’s forecast](../depth-ahead/ahead.py).
The predictor is the mean standardized depth of all eligible earlier
tracks, multiplied by a single coefficient fitted on the two
development deployments. Hold that coefficient fixed on the other ten.
Use the [recalibrated table](../lander-moved/tables/whales.csv)
and the [own-recorder adjustment](../own-recorder/README.md).
The coefficient is 0.410856. These comparisons use full deployment
depth fits and need a later track's estimated location even to
choose predictors. No claim of a forecast usable at its first click.

| Choice of targets and earlier partners | Later tracks | Gain, % (95% by date) |
|---|---:|---:|
| Original selection | 634 | 12.32 (5.71, 19.64) |
| Targets losing every partner, original prediction | 272 | 12.23 (2.42, 21.11) |
| Common targets, original prediction | 362 | 12.37 (3.99, 21.39) |
| Same targets, partners passing the duration rule | 362 | 1.73 (−7.60, 18.75) |
| Same partners, coefficient refitted on development | 362 | 3.13 (−4.81, 18.07) |
| Frozen coefficient, predict zero for lost targets | 634 | 1.06 (−4.03, 10.44) |

The change uses the two predictions **together in each draw** and
unrounded values. This paired comparison differs from inspecting
whether two individual intervals overlap. Each interval uses 4,000
draws of the contributing later deployment-dates. All were defined.
**Date concentration, post hoc.** Of 362 targets only 275 lose
any partner, across 17 of 35 deployment-dates. Fully 234 of those
275 belong to the two busy dates. Give each deployment-date equal
total weight by dividing both sums of squares by its number of targets
before adding across dates. With the same resamples the change is
−4.45 points (−10.85 to +0.27). The track-weighted loss may not
generalize to a typical date.

| Subset on common targets | Tracks | Gain before / after, % | Paired change in percentage points (95%) |
|---|---:|---:|---:|
| Different files | 203 | 9.13 / −7.38 | −16.50 (−22.12, −2.35) |
| Gap under 12 min | 325 | 12.50 / 3.29 | −9.21 (−12.81, −0.88) |
| Gap at least 12 min | 116 | 6.85 / 0.24 | −6.61 (−16.66, +0.58) |
| Without both heavy dates | 100 | 10.38 / 2.46 | −7.91 (−14.19, −1.09) |

Restrict pairs before computing means. Targets can occur on both
sides of the 12-minute split. These are descriptive subgroups on
selected targets, not a set of independent tests. With the earlier
development release, b = 0.357964 and the common-target change is
−8.75 points (−12.29, −1.22). [All scores](forecast.txt).

## Could a different coefficient remove the loss?

An additional **post hoc** check after the scores. On the same targets,
write the gain as 2bC − b²V, with C = sum(xy)/sum(y²) and
V = sum(x²)/sum(y²). Changing the partner list lowers C by 0.07274
and raises V by 0.27653. It therefore loses for **every common positive
coefficient** on this sample. Even choosing a separate coefficient on
the test outcomes themselves gives at most C²/V, or 4.31% for the
duration screen versus 12.71% for the original list. These ceilings
use the outcomes and are not prospective estimates. With the fixed
development coefficient, dropping any one date gives a change between
−12.86 and −5.08 points. A different predictor or weighting could
behave differently.

## Does having fewer earlier tracks suffice?

For a later track with n original partners and k retained, choose
exactly k uniformly without replacement. This is a hypothetical
reference. It does not assume the screen is actually random.
If the original values have mean m and population variance V,
the new mean has expectation m and variance V(n−k)/(k(n−1)),
zero when n = 1. Thus expected squared error is
(y−bm)² plus b² times that variance.

We also preserved the retained counts in four cells per later track,
crossing same versus different file with gaps below versus at least
12 minutes. Within a cell, use the same calculation and weight its mean
by its fraction of the retained partners. Add the cell variances with
the **squared** fractions, assuming independent draws across cells.
Zero-retention cells contribute zero. We validated these moments by
enumerating all nonempty masks on examples of size two through seven.

| On the 362 common targets | Expected gain, % | Observed minus expected, percentage points (95%) |
|---|---:|---:|
| Same count per target | 8.88 | −7.15 (−10.52, −0.05) |
| Same counts by file relation and gap | 8.69 | −6.97 (−10.18, +0.08) |

These intervals resample deployment-dates, comparing the observed
score with the **exact expectation** in each draw. They are not tails
of a randomization distribution. The second interval reaches zero.
With the earlier table both reach zero. A smaller pool by itself costs
some accuracy on average. The remaining difference is sensitive to
the reference and to the dates.

## Why does the project page say 13%?

Using the historical site adjustment in [whales.py](../depth-ahead/whales.py)
instead, with the corrected tilt, reproduces 12.75% on 634 tracks,
rounding to 13%. On the common 362 it gives 13.55% before and 2.54%
after the duration rule. The change is −11.02 points (−15.24, −1.86).
The historical and own-recorder fits answer slightly different questions.
[Independent QR calculation and count checks](thinning.txt).
The original score remains attached to its original selection.

From the project root, Python 3.12 and NumPy 2.3.5:

```sh
d=experiments/track-gap
python3 -I "$d/forecast.py" | diff -u "$d/forecast.txt" -
python3 -I "$d/thinning.py" | diff -u "$d/thinning.txt" -
```

The second script reads both files separately, works with complex
horizontal coordinates and QR projections, and reproduces the original
and common-target point estimates and the paired limits under both
table versions. Both use the same recordings.
