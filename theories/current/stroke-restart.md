# T-170 · Does another whale's buzz predict a return to tail strokes?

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
