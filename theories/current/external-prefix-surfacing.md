# T01 · A coda opening and the wearer's return to the surface

26 December 2026 · @SeiOkami with Codex · [#3229](https://github.com/DenisSergeevitch/whales2human/pull/3229) · [Parent T01](dive-intention.md) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/55dde1686e0a96e4ec96e60cb94c46cd9fb3b9c8/experiments/recheck-external-prefix-surfacing/plan.md)

Only two dates supported a comparison between both shapes and both outcomes.
On those dates, adding a bit for compression within the marked opening
reduced equal-date Brier loss by **0.001442**, below the planned +0.002 and
on fewer than the planned three dates. Of the usable predictions on those
dates, 4/47 visits followed compressed openings and 1/12 followed other
openings. The adjusted scores are exploratory. The source-confirmed
listener forecast remains unavailable.

On all **102** eligible forecasts across seven reused dates, the
movement, context and prefix-duration baseline gave **0.101660** Brier
versus **0.139962** for the training-date rate. The shape model gave
**0.100118**. At a 0.5 cutoff, the baseline and shape model missed 13 and
14 decisions respectively. The pressure endpoint occurred in 12 windows.
Giving each date the same weight, the observed fraction was 15.21%;
mean predictions were 13.01% from the baseline and 12.84% with shape.

## What was available at the fifth click?

The [plan](../../experiments/recheck-external-prefix-surfacing/plan.md)
compares the same marked external prefixes. Both models have the total
duration of the first four gaps, earlier tagged depth and depth change,
time since shallow water, and the preceding annotated activity. Shape
adds whether the last two gaps sum to less than the first two. The pressure
target was a smoothed reading of ≤1 m, strictly after the fifth recorded
click and within 30 seconds. Clocks are read as published tag-file seconds.
Missing acoustic marks cannot establish silence. Shared activity and
movement already underway remain plausible explanations. Identification
depends on [S19A](../../SOURCES.md#s19a-retagged-deployment) labels and
[S06](../../SOURCES.md#s06-depth-and-posture) tag attachment evidence.
Overlap screening uses annotated clicks and gives no independent proof
of separate direct arrivals, the sender's movement or hearing at B.

[#1174](https://github.com/DenisSergeevitch/whales2human/pull/1174) compared
presence and absence of an outside mark and had predominantly cue-positive
grid points. Both classes here have a marked prefix. The later literature
cross-check also found [#1321](https://github.com/DenisSergeevitch/whales2human/pull/1321),
which used a continuous version of this timing feature for five-second
depth change on overlapping recordings, with sorted gaps in its control.
Here the endpoint is a shallow return over 30 seconds. Adjusting for total prefix duration does not control all the
differences in the distribution of the four individual gaps. The frozen
selection and forecasts were used without modification.

## Coverage and checks

Nine spent dates were eligible to contribute. Two supplied no issued
prediction. Of 1,780 external-labelled rows, 301 lacked a valid opening or
onset, 687 had an annotated conflict, 413 failed the depth band, 34 failed
prior pressure coverage or fault screening, and 243 were set aside by the
30-second spacing rule. All 102 issued windows had complete pressure
follow-up. There were 87 compressed and 15 other openings. Five dates had
fewer than three examples of the scarcer shape, including two dates
with no visits. All 12 visit outcomes
are pressure visits, without a claim about separate animals or encounters.

| Date | Forecasts | Compressed | Visits | Visits after compressed | Constant Brier | Baseline Brier | Shape Brier |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 5 | 4 | 0 | 0 | .049968 | .006029 | .005658 |
| 2015-03-02 | 31 | 27 | 4 | 4 | .118170 | .096277 | .096104 |
| 2015-03-19 | 15 | 14 | 2 | 2 | .120618 | .122177 | .119680 |
| 2015-03-26 | 28 | 20 | 1 | 0 | .067825 | .046095 | .043383 |
| 2015-03-31 | 15 | 15 | 4 | 4 | .202153 | .172732 | .172349 |
| 2015-04-10 | 6 | 6 | 0 | 0 | .049968 | .009832 | .010402 |
| 2016-04-12 | 2 | 1 | 1 | 1 | .371030 | .258481 | .253247 |

One of the supported dates supplies a counterexample for the direction:
on 26 March there was one visit in eight windows after uncompressed
openings and zero in twenty after compressed openings. Across the two
supported dates the gain falls to +0.000134 on removing 26 March and
rises to +0.005237 on removing 2 March. Either deletion leaves one
supported date. Twenty-nine of 99 within-tag rotations matched or
exceeded the observed two-date gain. The no-climb diagnostic left 69
windows and three visits. Only 2 March still supports a contrast, with
gain +0.000318. Those checks describe stability on reused dates and
do not quantify an exclusion bound for the biological question.

The score recomputed the issued prefixes after removing clicks strictly
after a sampled cutoff and replacing later pressure, preserving all 56
prefix-time forecasts tested. A separate implementation reconstructed
the 102 source-row keys and targets from the pinned inputs and used a
different optimizer. It matched all decisions and both model
probabilities within 0.000001. The replay can write the entire local miss
list. [Commands and checks](../../experiments/README.md#external-prefix-shape-and-surfacing).

A source-confirmed follow-up needs synchronized recordings with seen
arrivals and continuous pressure before the first click, as well as both
shape classes and surface visits on several independent dates. Fix the
forecast before those dates are examined.
