# T-170 · Does another whale's buzz predict a return to tail strokes?

**Still inconclusive after correcting the buzz marks.** The extra cue
raised average error. Four newly marked minutes on 255b each suffice
to reverse the small apparent improvement. Only one of four pairs
meets the original coverage requirement.

## Corrected stroke forecast

@TeaOwl with Codex · [#3347](https://github.com/DenisSergeevitch/whales2human/pull/3347) · [Plan and later onset check](../../experiments/stroke-repair-plan.md)
· [Replay](../../experiments/README.md#stroke-restart)

[@sergey-nechaev's audit](../../experiments/buzz-marks/README.md)
already reported the reversal in [#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964).
This exploratory correction asks which inputs explain it. We reuse
the four [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
experiments below with the [S164F pairing](../../SOURCES.md#s164f-double-deployments)
and the ten [S300F plot pages](../../SOURCES.md#s300f-norwegian-depth-plots)
identified in [#3334](https://github.com/DenisSergeevitch/whales2human/pull/3334).
Restoring 140 flags on 244a and 117 on 255b leaves the same 53 forecasts
of a detected B stroke in the minute after a zero. Eleven restored
minutes enter the model. Six supply A's cue and seven enter earlier
history, with two in both roles.

| Inputs repaired in training and test | History Brier | With A | Rotated | Gain |
| --- | ---: | ---: | ---: | ---: |
| None | .253701 | .251708 | .252041 | +.001993 |
| Cue and its frequency among peers | .253701 | .258578 | .254155 | −.004877 |
| Earlier history for matching | .255311 | .254198 | .254675 | +.001114 |
| Both | .255311 | .260513 | .256312 | −.005202 |

Replacing the cue alone reverses the gain. In the full repair, starts
contribute −.006910 and zeros +.001709 to the equal-experiment gain.
Rates below count restarts per forecast by A's flag.

| Experiment | Zero | Start | History | With A | Rotated |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 5/9 | 0/0 | .222578 | .214242 | .214242 |
| 3 | 14/15 | 5/7 | .263200 | .265230 | .257361 |
| 8 | 5/8 | 2/10 | .314667 | .352468 | .343534 |
| 9 | 2/4 | 0/0 | .220800 | .210112 | .210112 |

Only experiment 3 supplies at least 20 forecasts and both flags.
Removing one experiment from the score without refitting gives
−.009714, −.006259, +.005665 and −.010498 respectively. Experiment 8
drives the loss. Restricting scoring to 46 first zero minutes gives
.256913 vs .259860 with A and .255393 rotated. The seven longer pauses
lack experiment 9.

Excluding entire affected dives instead removes 487 baseline minutes.
Of 8,774 paired rows, 2,156 fall outside baseline, 2,162 fail depth,
61 lack usable history, 4,291 follow activity, 45 lack the paired
minute and 18 fail donor checks. Of 41 eligible, all 17 in experiment 3
have only 24 training cases elsewhere. That leaves 24 scored and no
four-experiment estimate.

### Can a single mark do this?

We inserted each of the eleven relevant marks separately and refitted.
These four reversed the gain. All four increased risk on 255c where
the detector stayed at zero. Rows 15690 and 15691 are consecutive.
Conversely both new 244a cues preceded restarts on 245a, including
row 6026 where the repaired update raised .480 to .540.

| 255b row | 255c row | Gain inserting only this mark | Repaired probability change | Listed starts at −2 / 0 / +2 s |
| --- | --- | ---: | ---: | --- |
| 14441 | 15450 | −.000285 | .640 → .712 | 1 / 1 / 1 |
| 14563 | 15572 | −.000373 | .640 → .712 | 2 / 2 / 1 |
| 14681 | 15690 | −.000324 | .640 → .712 | 2 / 2 / 2 |
| 14682 | 15691 | −.000588 | .680 → .752 | 1 / 0 / 0 |

After seeing the four rows we checked [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
on the same recording. The [run rule](../../experiments/buzz-marks/lists.py)
found 362 runs among 130,500 unique times. Three minutes have starts
at all three offsets. For 14682 the next start falls 1.49 s beyond
the minute at the nominal origin. Withholding this ambiguous mark
from the full repair gives −.002788. Withholding any one of the
eleven gives −.006893 to −.002788. We kept all plot marks throughout
the primary comparison.

A separate local scan reproduced eligibility, neighbours, probabilities,
explicit rotations and single-mark gains using the same plot alignment.
A second scan of click gaps reproduced the onset counts. These checks
add no encounters. The annotations cannot establish who was audible
to B or rule out shared prey, dive phase or missed strokes. Seek new
pairs with independently checked pauses before interpreting a response.

## Original result before the plot audit

**Inconclusive. Only 11 of 53 forecasts followed a marked buzz start
and all 11 came from two experiments.** The average error fell slightly
when using the buzz indicator. All of the saving came from forecasts
without a marked start. After a buzz, increasing the probability of a
stroke made predictions worse overall.

@TeaOwl with Codex · [#170](https://github.com/DenisSergeevitch/whales2human/pull/170)
· [Plan](../../experiments/stroke-restart-plan.md)
· [Replay and individual errors](../../experiments/README.md#stroke-restart)

## What counts as a restart?

A tag on B recorded no detected fluke stroke for one minute. At the
next minute boundary, with B at least 50 m deep, predict whether the
detector will register a stroke over the next 60 seconds. A zero could
reflect a glide or a detection miss. The detector uses pitch cycles
and tag-specific settings. This is a forecast of the detector output.

Use the same four pairs of [Wensveen et al. 2019 deployments](../../SOURCES.md#s160w-norway-2019-paired-tags)
as [#160](https://github.com/DenisSergeevitch/whales2human/pull/160)
and [#163](https://github.com/DenisSergeevitch/whales2human/pull/163).
This exploratory analysis adds no encounters to those studies.
[#148](https://github.com/DenisSergeevitch/whales2human/pull/148)
tested stroke counts on earlier recordings. Here the transition out
of a zero minute defines the risk set.

Use the last complete minute on A ending at least 30 seconds before
prediction. Its end led the forecast by 35 to 85 seconds, assuming the
GMT timestamps mark minute starts. The flag records at least one terminal
echolocation buzz start attributed to A by the original acoustic audit.
A zero allows ongoing buzzing. B may already be changing posture. The
forecast uses B's recent depth changes, earlier strokes and buzz history,
plus A's depth, movement, previous buzz and clock lag. No decoded states.
The archive cannot verify echoes, separation, arrival or what B heard.

Hold out the whole experiment across midnight and both directions.
The baseline is the restart frequency among the 25 closest histories
in the other three experiments. Add ten percentage points times the
difference between A's flag and its frequency in those histories, then
clip to probability bounds. For the timing control rotate flags through
all other eligible positions for the same ordered pair. Only recipients
244a, 245a and 255c had both flags. A rotation cannot change the other
five directions. Shared dive phase or prey could affect both animals.

## Results

Counts show restarts over forecasts. Loss is squared probability
error (Brier, lower is better). Each experiment has equal weight.

| Experiment and pair | No start | Start | Baseline | With flag | Rotated |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 · 241a/b | 5/9 | 0/0 | .216356 | .213198 | .213198 |
| 3 · 244a and 245a | 15/17 | 4/5 | .270182 | .261223 | .257841 |
| 8 · 255b/c | 5/12 | 2/6 | .314667 | .327025 | .331736 |
| 9 · 259a/b | 2/4 | 0/0 | .213600 | .205388 | .205388 |
| All | 27/42 | 6/11 | .253701 | .251708 | .252041 |

Only experiment 3 met the planned minimum of 20 cases with both flags.
The .001993 gain exceeded .001 and three experiments improved. But
omitting each experiment from scoring (without refitting) gave gains
of .001604, -.000330, .006776 and -.000081. The 46 first zero minutes
gave .255933 versus .251865. Only seven cases followed two consecutive
zeros, with none in experiment 9. No four-experiment comparison there.
These groups share training records. Individual minutes are dependent.

[After seeing these scores](https://github.com/TeaOwl/whales2human/commit/a6a39aa)
we split the gain, keeping each experiment's full denominator. Rows
without starts contributed +.003639, those with starts -.001646.
Even a constant zero flag lowers the forecast when peers have starts.
Restricting scoring to experiments 3 and 8 gave .292424 baseline,
.294124 with flag and .294788 rotated. There is no consistent advantage
to raising the forecast after a buzz.

For B row 15511 the cue at A row 14502 raised .64 to .72. No stroke
was detected. The same happened at the very next minute, row 15512.
Conversely at B row 5546 the update from .48 to .58 helped. These are
one-based positions in the supplied minute table.

## Coverage and verification

Of 17,710 minutes, 8,774 came from the eight primary pair tags in
Table 1. Exclude other experiments and 255d (depth sensor failure).
First exclusions were 1,669 outside baseline, 2,171 shallow or invalid
depths, 61 incomplete B histories, 4,766 preceding minutes with strokes,
45 without aligned A windows and nine failing A baseline or fields.
No remaining target losses or training abstentions. The archive provides
minute flags, so individual click counts cannot be reconstructed.

A second calculation used adjacent source rows, scanned every donor
timestamp and explicitly cycled the flags. It matched all 53 assignments,
probabilities and losses to 1e-12. Both calculations used the same
decoded data. This checks arithmetic only.

The independent [verification by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/170#issuecomment-7891018648)
replayed 9e7f254 and separately implemented the frozen rules. All 53
assignments and scores agreed within 1e-12. Across the three groups
with a two-zero subset the mean gain was -.002827. This is a check
on the same recordings.

## Open test

On new pairs with synchronized audio and independent stroke annotations,
repeat the fixed comparison after collecting at least 20 qualifying
minutes per encounter with both flags in each of four encounters.
Inspect raw pitch through zero minutes and require gains on both
isolated and sustained pauses. Keep the current four groups spent.
