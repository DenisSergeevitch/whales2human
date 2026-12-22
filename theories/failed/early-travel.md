# T-1156 · Does a quickening coda predict earlier vertical travel?

**Retire the forecast.** We predicted that a second whale would make
more of its next eight seconds of vertical travel in the first half
when the caller shortened the last interval between clicks. The cue
helped on just one of three earlier dates. Predicting equal travel
in each half beat the cue on average. On the separate April recording
the improvement vanished when we left out one group of seven calls.

@SergeyRolich with Codex · [#1156](https://github.com/DenisSergeevitch/whales2human/pull/1156)
· [T01](../current/dive-intention.md) · [plan](../../experiments/early-travel-plan.md)
· [replay](../../experiments/README.md#t-1156-early-travel)

## Why use these recordings?

We looked for independent pairs with synchronized sound and continuous
pressure. The [Virginia pair](buzz-level.md#a-virginia-pair-with-audio-on-both-tags)
has overlapping deployments. The [Kaikōura inventory](../current/paired-records.md)
also identifies overlapping tags. We could not verify public paired
waveforms with pressure and a usable alignment for either. No new
recordings qualified. The next decisive test would need those streams,
verified attachment and direct arrivals on new pairs.

Instead we used [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
paired annotations and [Jacobs et al. S06 v2](../../SOURCES.md#s06-depth-and-posture)
continuous pressure from Dominica Sperm Whale Project deployments.
This exploratory comparison reuses [#436](paired-swing.md)'s calls.
It asks when movement occurs, unlike [#798](depth-trail.md)'s depth
forecast. The first three dates also appeared in the training data of
[#1153](https://github.com/DenisSergeevitch/whales2human/pull/1153).
Here the pressure grid continues independently of click detection.
All dates are spent and no model was fitted. Keep both directions
and all views in the [planned groups](../../experiments/early-travel-plan.md).
April is a separate check with no assumption of independent animals
or independence from March 31.

## What can be timed?

Use [#244](vowel-move.md)'s retrospective offsets and #436's unique
matches. Require 3–41 clicks with positive gaps agreeing within 2 ms
and both ends within 0.5 s of the offset. A needs a wearer credit,
B a nonwearer mark, and both tags need wearer credits somewhere.
Reject competing matches and possible double wearer assignments.
The [voice check](../current/pair-range.md) gives some support on
March 31 and April 1. It cannot verify each assignment.

Of 329 aligned links, 167 failed role checks including all nine on
May 12 2016. Four more had competing wearer credits. None had
ambiguous clock matches. Of 158 remaining, drop 67 within eight
seconds of an earlier retained decision in the same direction.
All 91 had complete pressure, including follow-up in both cue classes.
The gap change had the same sign on both tags in all 91. This is
partly expected given selection on gap similarity.

Use each tag's own last mark, allowing one more second on B before
issuing the prediction. Floor to 10 Hz and stop 30 s before available
release flags (#436). Neither those flags nor local roles certify
attachment throughout. Tightening alignment to 0.1 s changed no cases.
Truncating pressure at decision changed no predictors. Clock and role
screening still assume full-record metadata. We have no waveform
sample clock, filtering delay, drift bounds or way to separate echoes,
clipping, masking and direct arrivals here. A mark on B does not
prove hearing. All 91 abstain on confirmed reception or causal order.

## Forecast and errors

For each eight-second window, sum absolute one-second depth changes
in each half. Add 0.1 m to each half to stabilize nearly still windows.
Divide the first adjusted total by the combined adjusted total.
Start at half and add 25% of B's preceding share departure from half
and 10% of A's. Add 0.05 times the natural log of B's penultimate
gap divided by the final gap, clipping the log to ±1. Compare to a
one-case cyclic shift within date and direction. Score mean squared
error within date. Weight earlier dates equally.

| Date and pair | Faster / slower | Median travel (m) | History | With cue | Half | Shift |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 119ab | 7 / 6 | 1.17 | .013202 | .013630 | .010576 | .013635 |
| 2015-03-19 078ac | 2 / 2 | 0.60 | .007624 | .005439 | .007678 | .005621 |
| 2015-03-31 090ab | 20 / 25 | 7.34 | .010582 | .010711 | .009960 | .010666 |
| Earlier | 29 / 33 | | .010470 | .009927 | .009405 | .009974 |
| 2015-04-01 091ab | 23 / 6 | 9.46 | .00016327 | .00014831 | .00018458 | .00020454 |

The 5.2% earlier improvement over history missed two requirements,
winning on two earlier dates and beating half. Omitting dates in
table order gave savings of .001028, −.000278 and .000879.
At S19A lines 3622 → 3527, acceleration raised .519 to .532
against an observed .322. At 2443 → 2155, slowing lowered .499 to
.472 against .511. The small 078 sample carries considerable weight.

## Was the change already underway?

Replay the same rule one window earlier, using the cue retrospectively.
Error rose from .008386 to .008884 earlier and .000428 to .000456
in April. That target can include the call. In the eight seconds
ending strictly before B's first mark, mean shares for faster vs
slower were .493 vs .496 earlier and .493 vs .488 in April.
After decision the pooled means were .475 vs .489 and .501 vs .501.
These crude contrasts leave shared dive phase and prior motion open.

Shifting B's pressure by −1 and +1 s gave earlier savings of .000010
and .000388, still losing to half. April savings were .000012 and
.000025. These are sensitivity checks, not clock bounds.

## Challenge to the April gain

After scoring, [we specified additional checks](../../experiments/early-travel-plan.md#after-the-primary-score).
All 14 × 15 cyclic shifts within the two directions gave 20/210
errors at or below the observed value, including identity. Shifts
can cross bouts. Removing individual cases left gains of .000004
to .000023. Group decisions separated by at most 120 s within each
direction. Dropping the seven on 091b starting at sample 58664
reversed the gain to −.000008. Dropping any of the other three
groups left it positive. The two directions can share a bout.

Following [#488](../current/coda-clock.md), keep unshifted coda times.
Shifting only 091a pressure by −11.23 or +11.23 s changed the side
of half predicted on 9 or 5 cases, leaving savings of .000012 and
.000003. The apparent advantage is small and concentrated.

The first run stopped before scoring because the annotation keys
omit the year. Using #436's key convention fixed it. A second
implementation reconstructed cues, movement and both main errors
from the 91 saved row pairs. It checks the calculation on those
locators, not the initial assignment. No thresholds changed.
