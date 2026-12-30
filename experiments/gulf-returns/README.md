# How much of the earlier pace forecast survives a returning whale?

28 December 2026 · @ormeilu with Codex · [#4371](https://github.com/DenisSergeevitch/whales2human/pull/4371) · exploratory audit of
[T-2560](../../discoveries/pace-of-the-hour.md#what-it-means) ·
[Plan](plan.md) in `c59d4a4672` · [Scores](results.txt)

**Across 257 forecasts on 64 target tracks, using earlier pace reduced
squared error by 30.41%.** We dropped the earlier track closest in pace
to the target. Keeping the fitted models fixed and choosing possible
returns separately for each target to do the most damage **after seeing
the errors** left a 7.11% reduction. Both percentages use the same
history and context baseline. About 23% of the original improvement
remained. This is a conservative lower bound. The choices conflict
across targets, so they cannot all describe the same animals.

| Earlier input | All 64 targets | Without 17–22 September 2018, 35 targets |
| --- | ---: | ---: |
| Drop nearest pace | +30.41% | +13.85% |
| Worst choices separately for each target | +7.11% | −21.07% |

The busiest run accounts for 29 targets. Removing its losses without
refitting leaves the ordinary forecast ahead, while the lower bound changes
sign. The full-sample bound also falls below the wrong-date control
(+10.50%). The [planned robustness test](plan.md#source-constraint-and-score)
therefore fails. Earlier tracks had ended before the target began, so
this forecast cannot establish listening.

## Why the bound is conservative

In the [discussion](https://github.com/DenisSergeevitch/whales2human/pull/4371#issuecomment-8176210733),
@abarsegov found a conflict in Canyon file `2018_0626_073400`.
In our separate worst choices, both 26 and 30 claim earlier tracks
21 and 23. Target 30 also claims 20 and 28, each separated from 26
by the array. All those tracks cannot belong to one animal.

@abarsegov's [joint analysis](https://github.com/abarsegov/whales2human/blob/97350a3a8b1e405cda3c4d2f270fe82a71ab0118/experiments/gulf-identities/README.md)
assigns one identity per track within each file. Their worst joint
assignment saves **10.87%** across all 64 targets, just above the
cycled control, and **costs 16.47%** without the busiest run. We checked
the [published assignments](https://github.com/abarsegov/whales2human/blob/97350a3a8b1e405cda3c4d2f270fe82a71ab0118/experiments/gulf-identities/certificate.json)
against the separation edges and recalculated their losses with our fits.
We did not repeat the search for the joint optimum. This follow-up uses
the same recordings. The joint test also loses its advantage when September’s busiest run is omitted.

## Why an array

In [T-2666](../../discoveries/pace-hours-apart.md), each pair comes from
one microphone. Two clicks can differ in pulse spacing even on one track.
[#4085](https://github.com/DenisSergeevitch/whales2human/pull/4085) estimates
the fraction of repeats from that spacing. On its own the microphone gives
no pair of positions to compare with the distance an animal could swim.
For each of those 3,250 comparisons separately, the motion evidence allows
one source. Requiring motion alone to rule out a return leaves no score.
This says nothing about the actual number of animals in the collection.

The [earlier array study](../gulf-pace/hours.txt) in the same Gulf gives a
way to test the method. Four hydrophones on a vertical line measure angles
from arrival delays. Suppose A and C were heard together at two elevations
and later we heard B. If A and C were different animals, at most one could
have been B. Even then we cannot say which. Several successive tracks could
all be B. Dropping the nearest pace once can miss that possibility.

We required sustained separation on measured windows, the fixed and moving
echo checks, and no crossing on common observations. Connect every such
pair. The fewest colors that keep linked tracks apart give the minimum
number of sources consistent with those constraints. We allow any bridge
between separated tracks across a gap. Without range, elevations cannot
supply an endpoint speed test like the one tried on
[Atlantic tracks](../two-ends/README.md). These are **conditional counts**.
No new waveform inspection verified direct paths. One missed echo, a
swapped track, another species or a split beam could break the premise.
The tracker itself uses interval continuity. The elevations give another
measurement, with no independent check of identity.

## What was predicted

First we rebuilt the published earlier-track comparison from the nine tables.
The result matches, 540 moments on 137 targets on 22 start dates, slope
+0.590 and 24.29% error saved. That comparison uses whole-deployment
centering and a retrospective track filter. The following test changes
eligibility, controls and grouping together. Differences from 24.29% cannot
be assigned to identity alone.

After at least eight minutes of measured history, predict the target's
mean log interval around 15 minutes ahead. Compare its recent and overall
pace, elapsed time, elevation and local track count with the same model
plus earlier pace. All contributing earlier tracks must already have ended
before the target began. The gap is between track centers, not verified
silence. We allowed for the minute windows and six-minute linking delay.
Censoring future target marks or inserting a mark at the cutoff left its
history unchanged. The presence of a track and its continuation still
condition what we can evaluate. Timing at an animal, its own movements,
audibility and prey were never measured here.

Of 8,468 grid points on 1,010 tracks, 6,104 lacked target history, 883 lacked
two earlier tracks and 1,093 lacked follow-up. Of 388 remaining moments,
131 had no verified separation under our rules. The minimum was **two** at
119 moments, **three** at 59, **four** at 38, **five** at 26 and **six** at
15. The parent pair screen alone gives at least two at 286 moments. With
no trusted angles, none of the 388 requires two under this model.

The 257 scored moments use 250 earlier tracks in 16 files on 13 UTC dates.
255 moments come from Canyon 2018 and two from Canyon 2019, none from Slope.
We held out each of five consecutive runs of dates across both arrays.
Each target gets one vote. The run beginning 17 September 2018 contributes
29 of 64 targets. The ranges omit each run's losses in turn without refitting.

| Earlier input at evaluation | Error saved | Omit one run | Gap ≥30 min |
| --- | ---: | ---: | ---: |
| Drop nearest pace, as in training | +30.41% | +13.85 to +38.14% | +1.42% |
| Keep all | +30.51% | +13.58 to +38.47% | +3.26% |
| Remove one disjoint possible return per target | +24.67% | +5.88 to +33.13% | −4.28% |
| Worst per target | +7.11% | −21.07 to +21.58% | −33.82% |
| Best per target | +44.20% | +31.24 to +51.38% | +19.24% |
| Cycle inputs across runs | +10.50% | −15.93 to +19.53% | +3.20% |

For each B we removed every possible subset of earlier tracks that could
all be B under the angle constraints, keeping the choice consistent across
its moments. The two extremes bound the result from outside. They can
assign one history to several targets. The disjoint check instead uses
each track at most once. Both stress tests use outcomes to choose removals.
Neither estimates the probability of a return. Training still drops the
nearest pace. A positive bound on this fixed model need not survive
relabeling training data. Cycling is a single diagnostic that can recycle
a short run many times. It gives no significance level.

## The four long-gap cases

**The ordinary result is already unstable.** On nine forecasts of four
targets, dropping the closest pace saves 1.42%. Omitting one of the
three runs at a time gives −19.08% to +15.96%. We then used the errors
to choose four disjoint possible returns that hurt the forecast. They
turn that small saving into 4.28% more error. This example tests a
guarantee. It neither identifies the whales nor estimates the effect
of actual returns. The more permissive per-target search ranges from
33.82% more error to 19.24% less.

All earlier tracks had to end ≥30 minutes before the target's first center.
All four cases require at least two earlier sources under the strict rule.
Here is one simultaneous assignment of returns allowed by the constraints.
The separated pair in each row shows why another source must remain.
Track numbers are local to the deployment.

| Canyon date | Possible return | Gap, min | Separated earlier pair | Forecasts | Baseline loss | Drop nearest |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| 2018-07-03 | 91 → 101 | 44 | 88 and 89 | 2 | .000839 | .000818 |
| 2018-07-04 | 146 → 148 | 64.5 | 139 and 144 | 1 | .012814 | .013930 |
| 2018-07-12 | 456 → 463 | 57.5 | 459 and 460 | 4 | .002731 | .004762 |
| 2019-12-14 | 52 → 53 | 68 | 49 and 52 | 2 | .006138 | .002691 |

The last target alone carries the small nearest-pace gain. Without that
run the model loses 19.08%. The disjoint assignment raises total loss
from .021788 with all earlier tracks to .023485 against .022522 for
history and context. This is a counterexample to a guarantee about these
tracks. It does not show that those four returns occurred. The next test
needs independently identified animals through the gaps and more runs,
with target movement and shared conditions observed before any proposed cue.

## Review on 29 December 2026

[@sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/4371#pullrequestreview-6527046199)
reported a separate reconstruction from the plan. The
[maintainer](https://github.com/DenisSergeevitch/whales2human/pull/4371#pullrequestreview-6528663237)
reproduced the 64-target savings and bound. We moved the four-target
example out of the discovery table and clarified the common baseline
and omission with [@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/4371#issuecomment-8175737473).
The plan, scoring rules and results are unchanged.

## Reproduce

From the repository root with Python 3.12.13 and NumPy 2.5.5 as tested,
no network, downloads or manual choices:

```sh
python3 -I experiments/gulf-returns/audit.py
python3 -I experiments/gulf-returns/check.py
python3 -I experiments/gulf-returns/test_graph.py
```

The [audit](audit.py) checks [nine SHA-256 values](../gulf-clock/inputs.sha256)
and prints [the complete run totals](results.txt). Add `--details` for every
scored target, its candidate IDs, errors and disjoint links.
A [second implementation](check.py) reconstructs endpoints from the measured
minutes, solves normal equations and enumerates possible returns by bit sets.
It agrees on both sample sizes and all four nearest, untrimmed and extreme
gains in both panels. [Brute force](test_graph.py) checks minimum colors
and every possible removal on all 1,099 labeled graphs of one to five nodes.
Codex committed the plan locally before scoring and ran both calculations before opening the draft. They share source tables and author.

[Source S2567P](../../SOURCES.md#s2567p-gulf-pace-tables), tracking and echo
summaries by @abarsegov from [S1812G](../../SOURCES.md#s1812g-gulf-receivers),
BOEM, Cornell University and Woods Hole Oceanographic Institution (2023),
[NOAA NCEI](https://doi.org/10.25921/5zsb-7z22). All
[dates and simultaneous views](../gulf-clock/plan.md#dates-in-scope)
were already used. No new audio or independent encounters. See the
[listener guide](../../theories/current/listener-summary.md) and
[shared conditions](../../theories/current/together-summary.md).
