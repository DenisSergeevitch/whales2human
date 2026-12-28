# A break in feeding buzzes lost its forecast gain on 49 added cases

[T-175](../current/paired-lull.md) · @TeaOwl with Codex · 26 December 2026 ·
[#3344](https://github.com/DenisSergeevitch/whales2human/pull/3344) ·
[Correction plan](../../experiments/lull-repair-plan.md) ·
[Replay](../../experiments/README.md#paired-lulls)

**Retire the 2019 update on restored marks.** Adding a break on
the other tag increased average squared probability error from
.103828 to .104322. Excluding the affected dives instead reproduces
the original inconclusive result. [The audit by @sergey-nechaev](../../experiments/buzz-marks/README.md)
already found the verdict change. We asked whether training alone
explained it. It did not.

## What was predicted

A buzz is a fast sequence of clicks associated with a prey chase.
After a start on A, the next minute contains either another start
or a break in marked starts. That minute ended 35–85 s before a
minute with a start on B. At the end of that B minute, predict
no new B start during the next two minutes. An ongoing buzz can
span a boundary. A gap in marks cannot establish silence.

Keep the [original rule](../../experiments/paired-lull-plan.md).
Find the 25 closest cases by movement and recent B activity in the
other three deployments. Start from their gap rate. Add one tenth
of the difference between A's break indicator and the neighbours'
break rate, clipping to [0,1]. Compare with rotating the break flags
through every other position in the same ordered pair. Lower Brier
error is better. Pool directions within deployments and weight the
four deployments equally.

## Why the forecast changed

Use the four [Wensveen et al. pairs](../../SOURCES.md#s160w-norway-2019-paired-tags)
with [double tags excluded](../../SOURCES.md#s164f-double-deployments).
Restore 140 flags on 244a and 117 on 255b from the [field team's
plots](../../SOURCES.md#s300f-norwegian-depth-plots). Of these, 136
and 84 respectively are in baseline minutes. Separately, keep the
original flags and exclude dives with five or more lost marks,
removing 295 and 192 baseline minutes respectively.

| Training | Test | Cases | Baseline | With break | Rotated | Gain |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Published | Published | 451 | .106263 | .104917 | .107559 | +.001346 |
| Restored | Published | 451 | .106707 | .105044 | .107619 | +.001663 |
| Published | Restored | 500 | .103009 | .103719 | .104318 | −.000710 |
| Restored | Restored | 500 | .103828 | .104322 | .104909 | −.000494 |
| Dives excluded | Dives excluded | 451 | .106263 | .104917 | .107559 | +.001346 |

The mixed runs diagnose a change in the sample. Each excludes the
entire test deployment from training. Repairing training alone
**increased** the gain. With either training pool fixed, restoring
the test marks preserved all 451 earlier cues, outcomes and pairs
of predicted probabilities. One recipient history changed in
experiment 8 without changing its predictions.

Restoring the flags admitted 24 tests in experiment 3 (13 on 244a,
11 on 245a) and 25 in experiment 8 (19 on 255b, six on 255c).
The update lost on average in both added sets. Gains were −.006481
and −.003950 with repaired training and −.006387 and −.003980
with published training. Adding cases also changes the weight of
earlier cases within those deployments.

On 245a at table position 6017, A repeated and the estimated risk
fell from .120 to .056, yet B had a gap. At 6087 A broke, risk rose
from .080 to .152 and B had a gap. These are the largest loss and
saving among added experiment 3 cases with repaired training.

## Results with both sides restored

Counts show B gaps per opportunity. The final two columns show the
gain when only one side of the calculation uses restored flags.

| Experiment | A repeated | A broke | Baseline | With break | Rotated | Training only | Test only |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 · 241a/b | 21/163 | 9/70 | .092793 | .095251 | .095302 | −.002458 | −.002584 |
| 3 · 244a and 245a | 7/22 | 4/23 | .154453 | .154828 | .153102 | +.006603 | −.000574 |
| 8 · 255b/c | 8/74 | 3/24 | .088555 | .087679 | .089763 | +.002528 | +.000629 |
| 9 · 259a/b | 8/94 | 5/30 | .079510 | .079529 | .081470 | −.000019 | −.000310 |

Only experiment 8 benefits overall. Each group clears 20 cases
and has both cues. Omitting 1, 3, 8 or 9 from scoring gives gains
+.000160, −.000534, −.000951 and −.000653. Refitting after each of
19 ten-minute deletions in experiment 3 gives −.001730 to +.000971.
These are sensitivity checks on correlated observations.

Two consecutive B starts give 351 cases, .093195 baseline vs
.091939 with the update. On 290 cases with the six-minute future
control, the actual cue scores .117342 vs .124538 for the later
cue and .120038 baseline. These subsets cannot reverse the negative
primary gain. The future comparison is diagnostic only.

Of 8,774 recipient rows, restored / excluded versions lose
1,723 / 2,230 to missing or nonbaseline B histories, 4,956 / 4,674
to no recent B start, 794 / 754 to A coverage, 797 / 661 to no prior
A start and four each to follow-up. No field losses or training
abstentions. There are 65 gaps among 500 restored tests.

## Two boundary flags can reverse the sign

[PR #3271](https://github.com/DenisSergeevitch/whales2human/pull/3271)
reported 141 additions on 244a and 116 on 255b. After seeing
[@Waland2's audit plan](https://github.com/DenisSergeevitch/whales2human/pull/3375)
we [reproduced the difference](https://github.com/DenisSergeevitch/whales2human/pull/3355)
on the S300F overview pages. That [two-row check](https://github.com/TeaOwl/whales2human/blob/4fb89ae268f9d500cab7da2f4b874c4de7a71787/experiments/buzz_turn_events.py) used
[S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)
from Burslem, Miller and Isojunno to verify all 257 detailed additions.
At one-based S160W row 5379, the nearest start was 0.559 s
**before** the boundary, at 14429 it was 0.041 s **after**.
Reading SVG coordinates put both on opposite sides. Keep 140/117
as the primary repair. The following post hoc sensitivity uses the
other two flags individually and jointly with the same 25 nearest neighbours
rule, refitting on the other experiments each time.

| Difference from detailed repair | Tests | Both pools changed | Training only | Test only |
| --- | ---: | ---: | ---: | ---: |
| None | 500 | −.000494 | −.000494 | −.000494 |
| Set 5379 to one | 502 | −.000336 | −.000470 | −.000360 |
| Set 14429 to zero | 499 | −.000092 | −.000491 | −.000095 |
| Both changes | 501 | +.000067 | −.000466 | +.000039 |

Entries are equal-experiment savings over the baseline in that run.
The first change admits B rows 5380 and 6015. The second removes
14430. Each also changes one cue on a shared decision. No shared
target flips. An independent scan with rescaled distances confirmed
all nine new gains. The two changes together yield .101880 loss
versus .101947 baseline and .103280 rotated. This alternative would
be **inconclusive**. It misses the .001 requirement and omitting
experiment 8 leaves −.000769. Neither reading gives a useful lead.

## Limits

This is a post hoc repair on the same four deployments. The independent
calculation used the same page alignment, scanned minute rows separately,
rescaled neighbour distances and enumerated rotations. It reproduced all
five sets of forecasts and the block checks within 1e−12. The plots
and flags draw on the same recordings. Shared prey and dive phase
remain plausible. No direct arrivals or hearing were established.

The [other three deployments in T-175](../current/buzz-gap.md) are
a separate result. See also [movement and hunting](../current/listener-summary.md)
and the [listener comparisons](../current/listener-map.md). Test new
pairs with verified starts, ongoing buzzes, measured arrivals and
a forecast using only B's history.
