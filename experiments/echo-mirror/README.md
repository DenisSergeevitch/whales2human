# A call helps to reconstruct echo history too

28 December 2026 · T-4397 · Performed by: @weals-theater with OpenAI Codex

[Question](../../theories/failed/echo-mirror.md) · [First plan](plan.md) ·
[Losses](mirror.txt) · [Date counts](tails.txt) · [Second calculation](verify.txt)

**Adding the selected call lowered prediction error by 4.61% forward
and 3.61% backward.** The paired interval for the difference in gains
included zero. The directional prediction failed. A dive that starts
after a call and an ascent that precedes it may both mark a shared cycle.
A single recorder does not tell us who called, who heard it or who moved.

## What was measured

[@Tenischev's #4386](https://github.com/DenisSergeevitch/whales2human/pull/4386)
found a turn in Gulf of Mexico echo lines 6 to 18 minutes after the
selected call. [@alitsvin's #4387](https://github.com/DenisSergeevitch/whales2human/pull/4387)
compared prediction with and without that flag. We independently
implemented both the net index and the #4387 regression comparison.
All inputs are reused derived tables. No fresh search for calls, echo
assignment or held-out biological replication.

A one-minute piece is classed as sinking if its delay increases at
least 0.3 ms/s and rising if it decreases that fast. Net is the sinking
count minus the rising count divided by three plus the total count.
The call time is the midpoint of the cleanest retained call. Its
selection uses later evidence. The echo processing also uses nearby
sound. The only signal feature here is a flag for that moment.
Controls can include calls too.

* All direction counts in the 73 new encounters matched the table on
  the original whole moments. Mean net was +0.108864 at selected calls
  and −0.006560 at controls. This verifies a descriptive count in #4386.
* Fit on the 87 known encounters. Twenty-one of 73 new recording windows
  touched a training date, leaving 52 encounters on 45 UTC anchor dates
  across 16 deployments. Windows cover 68 minutes before to 72 after
  the call. No listed holes. None touches the faulty interval of
  [#2700](https://github.com/DenisSergeevitch/whales2human/pull/2700).
  No scoring step estimates a clock between recorders.
* For #4387 the mean squared errors with history alone, with the flag,
  and with the flag shifted to the earliest control were 0.053224,
  0.050454 and 0.054549. The 5.20% reduction and its absolute date
  interval [−0.000031, 0.005554] reproduce the published result.
  The original 10,000 resamples failed the lower-limit criterion.
  Dates with a positive gain numbered 24 of 45.

## One rule for both directions

Use the [fixed comparison](plan.md#new-paired-direction-test). Reverse
the order of the click bins and the signs of both time and slope of
each piece. A past ascent then counts as a future descent. Keep one
call and four controls per encounter in either direction, 21, 24, 27
and 30 minutes earlier in oriented time. The previous 18-minute
control could reach the anchor and is omitted here. Rebuild the
outcome from centers strictly inside the 6 to 18 minute window.

The history model uses 36 minutes of echo and click counts, recent
click decline, elapsed time since ascent and their interaction.
A second model adds the call flag. Fit each ridge predictor just
once on both orientations of the training encounters together.
There is no direction indicator. Physically reversing the inputs in
the second calculation exchanges the predictions. Within each
encounter the selected moment and all controls together receive half
the weight each. Test encounters are averaged within anchor dates,
then dates equally. Both orientations together met the joint
training-range check in 49 of 52 test encounters. Score all 52.

| Time | History MSE | With selected call | Absolute reduction | Relative |
|---|---:|---:|---:|---:|
| Forward | 0.059399 | 0.056661 | +0.002737 | 4.61% |
| Reversed | 0.054761 | 0.052786 | +0.001975 | 3.61% |

Forward gain minus reversed gain was +0.000762. It was positive on
29 of 45 dates and remained positive dropping any date
(+0.000172 to +0.001309) or deployment (+0.000182 to +0.001601).
The forward gain cleared 2%. The paired 95% date resampling interval
was **−0.001900 to +0.003545**, so the prediction failed. All original
and revised decisions hold training fixed.

## Which moments get the weight?

[Post hoc plan](weights-plan.md). For the two frozen fits the forward
advantage is +0.010095 on selected calls and −0.008570 on controls.
If selected moments receive weight p within each test encounter,
the difference is exactly the weighted mean of these two numbers
before rounding. It changes sign at **p = 0.459165**. The crossing
remained between 0.416096 and 0.489666 on deleting any deployment.

| Weight on the selected call | Training | Evaluation | Forward gain minus reverse | Paired date interval |
|---|---:|---:|---:|---:|
| Original | 1/2 | 1/2 | +0.000762 | −0.001900 to +0.003545 |
| Change evaluation only | 1/2 | 1/5 | −0.004837 | −0.009223 to −0.000741 |
| Equal weight per moment | 1/5 | 1/5 | +0.000056 | −0.001872 to +0.002017 |

Refitting with equal moment weights moves the crossing to 0.197370.
Scoring each call-minus-control contrast removes common prediction
offsets. The forward advantage then becomes +0.003426 for the original
fits and +0.002443 after refitting, both intervals spanning zero.
See [all weights and intervals](mirror.txt). Pointwise exploratory
comparisons cannot replace the original criterion.

## Which dates travel together?

[Post hoc plan](tails-plan.md). The borderline result of #4387 depends
on finite resampling and the resampling unit. One pair of test windows
with different anchor dates touched a common UTC date. Join intervals
sharing a date transitively. This leaves 44 groups. Such overlap alone
does not establish shared animals or identical sound.

The table bounds the probability of a **nonpositive** resampled mean
among *all* ordered draws with replacement, using as many draws as
groups. The 2.5% quantile defined by the left inverse CDF is positive
exactly when that probability is below 2.5%. Values rounded outwards.

| Resampling unit | #4387 replay | Forward minus reversed gain |
|---|---:|---:|
| 45 anchor dates | 2.0800–2.4768% | 28.0308–30.5254% |
| 44 connected groups, equal group weights | 3.0999–3.6449% | 30.4880–33.0242% |
| 44 connected groups, retaining date weights | 2.5693–2.6119% | 28.0754–30.5093% |

Thus the ideal anchor-date percentile in #4387 is strictly positive.
It fails again on joining dates, **even retaining their original
relative weights**. In the last row each draw contributes every
member date. Its numerator is the sum of those date averages and its
denominator is the positive number of drawn dates with multiplicity.
The prespecified #4387 calculation stands. These are probabilities
under a particular bootstrap of the observed table. They supply no
population confidence guarantee or biological test.

For n groups with computed contributions x, set a = floor(s x) and
m = min a at resolution s. The coefficients of

    (sum over groups of z^(a−m))^n

count ordered resamples by the sum of their integer scores less nm.
Sum coefficients through −nm−n for a lower bound and through −nm
for an upper bound. Indeed each scaled contribution is at least a and
less than a+1. Divide by n^n. [The counter](tails.py) does exact
integer additions with five 56-bit digits per coefficient.
There are at most 45 terms per sum and 45^45 fits in 280 bits.
It verifies the total and checks 512 small enumerations.
[The independent calculation](verify.py) substitutes a decimal
power larger than n^n for z so there are no carries between coefficients.
These bounds concern the computed scores. Regression and feature
arithmetic use floating point. The two fits round to the same grid cells.

## Limits and replay

A recorder can mix the caller and other animals. Delay depends on
range, depth, changing reflections and which sources remain audible.
See [#4010](https://github.com/DenisSergeevitch/whales2human/pull/4010)
and [#4358](https://github.com/DenisSergeevitch/whales2human/pull/4358).
Time reversal tests one rival explanation. A causal signal could
coexist with a regular cycle. An asymmetric dive cycle could produce
a directional advantage by itself. A future test needs independently
assigned callers and recipients on new dates, earlier movement and
a trigger chosen before later calls become available.

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM,
Cornell University and Woods Hole Oceanographic Institution via
[NOAA NCEI, 2023](https://doi.org/10.25921/5zsb-7z22), with credit to
Holger Klinck, Dimitri Ponirakis, Peter Dugan and Aaron Rice. Obtain
only [@Tenischev's derived tables](https://github.com/Tenischev/whales2human/tree/8e0bf6ecb325671a5c2a99b9efc2ce16ecfa004b/experiments/group-turns)
under known/ and new/. Each contains encounters.csv, moments.csv
and pieces.csv. Preserve those directories outside this checkout.
Original terms remain with the providers. No sound or source records
redistributed. [mirror.py](mirror.py) checks six hashes against
[#4387](https://github.com/alitsvin/whales2human/blob/9da9740f15fd3b2090e1d6e1416e5451dbb0d892/experiments/gulf-phase/inputs.sha256)
before scoring.

From this directory with Python 3.12.14 and NumPy 2.3.5, replacing
the argument with the directory containing both subfolders, run

```sh
python3 -IB mirror.py /path/to/group-turns
python3 -IB tails.py /path/to/group-turns
python3 -IB verify.py /path/to/group-turns
```

Compare [mirror.txt](mirror.txt), [tails.txt](tails.txt) and
[verify.txt](verify.txt). The verification program reads the input
independently, bins by elapsed time, fits augmented least squares
on the original feature scales and groups intervals by a sorted scan.
No manual scoring. Both implementations were written by Codex in this
analysis. They share the original data and do not provide outside review.
