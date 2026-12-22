# T-318 Does a feeding buzz warn of larger depth forecast errors on another tag?

@TeaOwl with Codex · [#318](https://github.com/DenisSergeevitch/whales2human/pull/318)
· [Plan](../../experiments/depth-spread-plan.md) · [Replay](../../experiments/README.md#t-318-depth-forecast-errors)

**Retire the warning rule.** Widening the error allowance by 5 m
after a buzz hurt in three of four experiments. On those three,
even a smaller positive addition could never have improved this
score with these baseline forecasts. The one apparent success was
also the experiment where the baseline underestimated errors in
both marked and unmarked minutes.

[@siriusfreak independently reconstructed the forecasts](https://github.com/DenisSergeevitch/whales2human/pull/318#issuecomment-7894037075)
on the same recordings. All 2,833 trial assignments and allowances
matched, as did the eight calibration factors below.

## What was predictable at the minute boundary?

Suppose B keeps moving vertically at the pace of its last minute,
stopping at zero depth if needed. How far could its depth one
minute later be from that projection? Forecast the 80th percentile
of that absolute error. A buzz on A could signal a prey patch
where B maneuvers unpredictably in either direction. This differs
from [#163](https://github.com/DenisSergeevitch/whales2human/pull/163)
on moving toward A and [#179](https://github.com/DenisSergeevitch/whales2human/pull/179)
on reversing direction.

Use Wensveen et al.'s [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
2019 baseline minutes. The 3S team assigned buzz starts to tag wearers
by acoustic audit. We use the last completed minute on A ending
at least 30 s before prediction. Observed leads were 35 to 85 s
assuming GMT minute starts. A zero allows an ongoing buzz. This
resolution cannot exclude echoes, verify arrival at B, or show
whether a maneuver started before A's clicks. The projection uses
B's motion up to prediction, including any early response.

As in [#170](https://github.com/DenisSergeevitch/whales2human/pull/170)
keep four experiments intact in turn, both directions and any change
of calendar date together. Exclude 255d and all other tags including
the [double deployments](../../SOURCES.md#s164f-double-deployments)
in experiments 4 and 5. These are reused encounters. No independent
confirmation or tuning on a held-out group.

Of 17,710 rows, 8,774 belong to the eight tags. In order, exclude
3,840 outside baseline or lacking current depth of at least 50 m,
61 without complete B history, 1,876 without the required A window,
150 with invalid A history or cue minute and 14 without eligible
follow-up. All 2,833 remaining targets had distinct A minute rows.
Adjacent forecasts share histories.

Use the 80th smallest projection error of the 100 nearest histories
on the other three experiments. Match B's depth, three displacements,
two stroke counts and two buzz flags, plus A's depth, displacement,
strokes, previous buzz and lag. See the plan for fixed scales.
Add 5 m only after a marked start. Charge .8 m per metre by which
the error exceeds the allowance and .2 m per unused metre. Smaller
mean quantile loss is better.

## Results

Misses count errors strictly above the original allowance. The two
denominators give all eligible forecasts. Every pair cleared the
minimum of 20 of each kind.

| Experiment and B tags | Misses after start | Misses otherwise | Baseline | After start +5 | Always +5 | Rotated | Rotations as good |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 · 241a/b | 152/452 | 289/813 | 9.48661 | 9.29617 | 8.90493 | 9.27910 | 283964/398790 |
| 3 · 244a, 245a | 12/91 | 49/376 | 7.35804 | 7.43231 | 7.80738 | 7.44448 | 17069/54036 |
| 8 · 255b/c | 22/207 | 71/515 | 7.33816 | 7.48387 | 7.75837 | 7.46006 | 89539/129575 |
| 9 · 259a/b | 27/199 | 26/180 | 7.52991 | 7.77390 | 7.92718 | 7.74409 | 26585/35530 |
| Equal experiments | | | 7.92818 | 7.99656 | 8.09946 | 7.98193 | 78923/100000 sampled |

Rotate A flags in eligible time order within each B tag. Enumerate
all pairs of nonzero offsets within an experiment, weighting minutes
equally. For the joint fraction sample offsets independently with
replacement (NumPy seed 318). Means use all offsets. This comparison
preserves the number of warnings and their cyclic order on scored
rows. It compresses gaps and can change dive context. The fractions
are descriptive. Leaving out one experiment at a time from the
average of fixed scores gives savings of −.15466, −.06642, −.04261
and −.00985 m.

For B table row 330 after A row 1665, error 67.78 m exceeded
the 44.36 m allowance. Adding 5 m saved 4 m of loss. B row 326 after A row 1661 had error 33.15 m
against 44.69 m. The same warning cost 1 m. Both previous projection
errors were below 5 m.

### Could a different widening rescue the rule?

For each additional metre, an existing miss saves .8 until covered.
An already covered case costs .2. So the right slope at zero on
marked rows is .2 minus their miss fraction. It can only increase as
the allowance grows. In experiments 3, 8 and 9 the slopes start
positive at .06813, .09372 and .06432. **Every positive constant
addition on these marked rows loses** in each of the three. This
argument holds the original bounds fixed and says nothing about
narrowing, changing the model or identifying a different subset.

Restricting to previous projection errors at most 5 m leaves
59/186, 15/101, 54/162 and 24/73 marked minutes per experiment.
All four scores worsen, averaging 6.47385 to 6.64579. Experiment 3
falls below the planned minimum here.

## Was experiment 1 simply undercalibrated?

[After the first scores](https://github.com/TeaOwl/whales2human/commit/8d9649afcff023f2eb3f8c022a728add01c37b11)
we specified a chronological check. On each B tag separately use the
first half of eligible rows rounded down. Multiply future allowances
by the empirical 80th percentile of error divided by allowance on
that prefix. All original allowances were positive. Skip one row
before testing. Compare on the identical later minutes.

| Experiment | Later n | Original → warned | Scale by tag in table order | Scaled → warned | Scaled always +5 | Scaled rotated |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| 1 | 631 | 9.43483 → 9.21981 | 1.358, 1.357 | 8.24308 → 8.24421 | 8.21905 | 8.23466 |
| 3 | 232 | 7.07021 → 7.16800 | 1.028, .679 | 6.89272 → 6.88163 | 7.13372 | 6.91646 |
| 8 | 359 | 7.34638 → 7.51808 | .659, .799 | 7.42229 → 7.51551 | 7.43077 | 7.40992 |
| 9 | 188 | 7.51082 → 7.80891 | .753, .917 | 7.04496 → 7.19952 | 7.22498 | 7.15082 |

Experiment 1 loses its advantage. Experiment 3 now gains slightly
on 49 warned minutes out of 232. Neither result establishes a
general warning signal. Differences in dive phase, prey and
tag processing remain plausible. A next test needs new pairs,
range and prey observations, and enough earlier records for
calibration within each dive phase before testing buzz timing.
