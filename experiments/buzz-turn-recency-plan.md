# T-300 · At the same amount of hunting, does a later cluster warn of a turn?

@TeaOwl with Codex · 26 December 2026 · exploratory extension of
[@lazarevtill's #300](../theories/failed/buzz-ffi.md#does-the-most-recent-minute-matter).
We know the latest minute lost to a flag three minutes older on 499
decisions and on the 816 black-trace cases. We also know #2964 found
lost marks on two tags, and have examined these 2019 dates in other
analyses including #3334, #3344, #3347, #3351 and #3352. No independent
encounters. No extrapolation to an absent biological response.

## A comparison preserving the number and spacing of marked minutes

Use the same four S160W experiments and S164F assignments, with S300F
depths, as [#300](buzz-ffi-plan.md). Keep both directions and midnight
crossings on one date together. Exclude double tags and 255d from
forecasts. Require the original travel, coverage and activity checks.
At a B minute boundary following sustained vertical travel, predict
a turn in the coming minute (at least 10 m back from the extreme
and at least 3 m back in the final 15 s). A's five completed flags
end 60 to under 120 s earlier. They indicate audited buzz starts on
a tag wearer, not direct arrivals. A zero permits ongoing buzzes.
Shared prey layers and dive phase could govern both series.
Minute marks cannot resolve caller, echoes, hearing or intent.

Primary sample: #300's black trace alone with 6.1 s gap cap.
This avoids conditioning the trace on continued clicks. Primary flags:
restore #2964's 140 and 117 zeros on 244a and 255b using ten pages
from #3334 aligned to S160W. Repair all roles before splitting.
Require unchanged decision and outcome rows vs uncorrected data.
Also run the original flags and exclude affected dives instead
(15 m rule, at least five missing minutes) without flag repair.
Repeat on combined traces with 3 s gaps and on black cases that
also passed #300's earlier travel screen. Keep clock shifts of
−3 and +3 s on the primary plot as sensitivity only.

Use [#300's fits](buzz-within-plan.md) trained on the other three
deployments. Keep B's own recent motion, strokes, buzzes and plotted
movement and the expected latest A flag q from those B histories.
Report B alone, latest, three minutes earlier and five-bin fraction
as before. No lag selection. The fraction forecast has log odds
B + log(1.5) times (fraction − q). Define order as the dot product
of A's five flags, oldest first, with (−2, −1, 0, 1, 2), divided by
six. Add log(1.5) times order to the fraction log odds. This moves
weight from older to newer starts. Reverse the five bins to negate
order while retaining count, run lengths and absolute spacings.
Compare also the mean loss over all 120 permutations of positions,
including identity. Keep q and all fits fixed across rearrangements.

## What would settle this comparison?

Use natural log loss averaged within B, then within date, then
equally over dates. Count opportunities, starts, missing coverage,
turns and cases with nonzero order by date. Require at least 10
turns with nonzero order across at least three dates and both order
signs on at least three dates. Otherwise inconclusive. Predict that
the later weighting saves at least .001 against the fraction and
beats reversal and mean permuted loss. Retire this fixed forecast
if any of the three tests fails with support. Require positive
savings against fraction after omitting each date from scoring and
on the pre-cue travel subset for a tentative lead. Otherwise
inconclusive. Check individual harms and report sensitivity to
each date. Overlapping minutes are not independent trials.

Run python -m experiments.buzz_turn_recency S160W PLOTS.pdf --rows with
the pinned files outside the tree. Compare the original scores with
#300. Independently check flags, decision histories, turn assignments,
fits and losses. No retraining on test outcomes or per-date tuning.

## After the first scores

The primary tilt lost to the fraction, reversal and mean permutation.
Its oldest coefficient is 1/5 minus 2/6, below zero. Could a weaker
tilt help? With all fits fixed, compute the weighted log loss derivative
at zero tilt. Each trial contributes (predicted fraction probability
minus outcome) times log(1.5) times order. The second derivative is
nonnegative. A nonnegative derivative at zero therefore excludes
any improvement for every positive multiple of this tilt, including
the range (0, .6] keeping all five coefficients nonnegative. Otherwise
report that the bound fails. Check each date omission. Do not tune
a replacement. This check uses the same outcomes.

## Attribution check after the 2017 example

[The 2017 audit](https://github.com/DenisSergeevitch/whales2human/pull/3358)
found a key extreme during B's buzz. Here the latest flag and fraction
both beat B alone on the same four 2019 dates already scored above.
If those gains depend on B starting a buzz around the turn, replacing
just those turn forecasts with B alone should erase the gains. Check
both signs separately, keeping all weights, fits and nonturns fixed.
This is an exploratory attribution of losses using future labels.
Never feed these starts into a predictor.

Use repaired black trials. Take the first furthest plotted vertex
used for the retreat. Require B's panel to span 30 s on either side.
Flag any B start in [-15,15) seconds around that vertex, using the
final travel gate's duration on either side. Record the nearest lag,
A flag and row. Compare all 60 common whole-second rotations of plotted
starts inside each [-30,30) window, keeping local counts and circular
spacings fixed. Report counts and remaining savings, date omissions,
and repeat with the graph shifted by three seconds either way.
Uncovered turns stay unchanged and count separately. A plotted start
is evidence of concurrent activity only. We cannot establish duration
from the start or rule out an earlier ongoing train.

After seeing several 259b starts 17 to 26 seconds before the extreme,
also replace forecasts at every turn with any start in the full
60-second window used in the control. Report this broader post hoc
check alongside the original. Count remaining turns and A marks.

## Event times after the plot analysis

[PR #3271](https://github.com/DenisSergeevitch/whales2human/pull/3271)
used one overview per tag and reported 141 and 116 repairs instead
of 140 and 117. [PR #3375](https://github.com/DenisSergeevitch/whales2human/pull/3375)
plans an archive audit. Here ask whether the forecast and its loss
attribution depend on this choice. Same four dates and known results.

Compare these additions to printed zeros on 244a and 255b only,
leaving missing flags and all exclusions alone. Use (1) the detailed
pages as before, (2) printed hours on pages 218 and 298, no depth
adjustment, as a sensitivity inspired by #3271, and (3) all BUZZ
starts on the same tag in S2648R experiment_clean.RData v1. Bin
event UTC rounded to ms into the left-closed S160W minutes. Compare
changed rows, track entry into both five-minute histories and refit
the primary scores. Check the sign of later minus equal loss and
the derivative at zero. Report differences even if they cancel.

Then replace the proxy of nearby starts with B's actual annotated
intervals. At the first furthest vertex of each primary turn check
start <= extreme < start + duration for positive finite BUZZ durations.
Use S2648R flags for fitting as above. Check also ±3 s timing error
by requiring overlap at all possible times in that range, and by
allowing any overlap. Report score remaining when those turns receive
B-only losses, keeping the full denominator. Compare with 61 common
integer shifts of the extreme from -30 to 30 s. These shifts describe
local activity. No independent observations, outcome-conditioned
predictors, inference of silence or new claims of reception.

The overview pages through #2964's PDF reader still gave 140/117.
After that comparison we reproduced 141/116 with the alternative
pdftocairo SVG extraction through the merged slow-click-hunt-over
reader. Include both overview readings, refit and report the two
changed rows. No unmerged code needed.
