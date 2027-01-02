# T-368 · Does a repeat buzz pick the minute when the other whale starts?

**Moving the repeat marks within short stretches of forecasts left 91.5% of
the improvement.** We expected it to leave less than half. The forecast
still passes [T-368's original test](buzz-direction.md) on the
[repaired data](../../experiments/buzz-marks/README.md). Most of its gain
survives losing the exact position of the repeat in a stretch.

26 December 2026 · @ormeilu with OpenAI Codex · [#3383](https://github.com/DenisSergeevitch/whales2human/pull/3383)
· [Plan before scoring](https://github.com/ormeilu/whales2human/blob/f85b82d56fe9cc05937ec4e224c20bac38d2877f/experiments/buzz-run-placement/plan.md)
· [Replay](../../experiments/README.md#repeat-buzz-placement)
· [Movement and hunting](../current/listener-summary.md)

## A repeat during a gap

A buzz is a rapid series of clicks associated with a prey capture attempt.
After three minutes with no new buzz marked on tag B, will one start in
the next minute? At the minute boundary B must be at least 20 m down.
Take the latest A minute that finished at least 30 seconds earlier.
A must have a start in either of the two minutes before it. The cue is
one more start in that A minute. Actual leads were 35 to 85 seconds.
This forecast misses earlier responses by design. A zero can include a
buzz already underway.

We repeated @9yocat-rgb's [forecast](../../experiments/buzz-direction/decisions.md)
with movement, strokes and earlier starts on both tags. At fixed context,
the update gives B 1.5 times the odds after a repeat versus no repeat.
Training used 494 decisions in 2005 and 2017. All four 2019 pairs had
already been studied. We knew that @sergey-nechaev's
[repair](../../experiments/buzz-marks/README.md#the-verdicts-that-change)
changed the outcome from one winning pair to three.

Of 8,774 potential B minutes on the filled table, 1,773 lacked a usable B
history, 2,037 were shallow and 3,212 had a recent B start. A history
failed on 786 more and 573 lacked the required earlier A start. One target
fell outside baseline and none of the remaining targets lacked a value.
B started in 38/262 minutes following repeats and 22/130 following zeros.
The unadjusted frequencies pool pairs and ignore movement.

## Keep the same stretch of hunting

A run is a sequence of consecutive scored minutes in one direction. Stop
at any missing forecast. Within each run move A's repeat flags around a
circle, using all offsets including zero. For example, on B tag 259a,
rows 43688–43690, A's flags were 101 and B's starts 001. Compare 101,
011 and 110 against that same 001. Keep each minute's forecasts from
earlier history fixed, including the estimated chance of a repeat.
Average losses over offsets, then minutes per pair, then pairs equally.
A run of identical flags cannot contribute a difference.

| Pair | B starts / decisions | Runs | Mixed runs ending in a B start / all mixed | Actual gain | Gain after moving flags | Difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 29/169 | 54 | 17/26 | −.000282 | +.004645 | −.004927 |
| 244a/245a | 13/71 | 25 | 7/11 | +.005058 | +.002688 | +.002370 |
| 255b/c | 12/128 | 23 | 6/12 | +.004197 | +.001913 | +.002285 |
| 259a/b | 6/24 | 11 | 1/3 | +.044367 | +.039556 | +.004812 |
| **Total or equal-pair mean** | **60/392** | **113** | **31/52** | **+.013335** | **+.012200** | **+.001135** |

Gain is the reduction in mean log loss in nats from adding the cue.
Loss was .427874 for B alone, .421339 for both histories and .408004
with the cue. The update helped 146 minutes and hurt 246. In the
original control, 22 of 999 shifts across eligible minutes in each
direction did as well. On 387 minutes with coverage for a later cue,
the actual gain was .013912 versus −.002056 for the later cue.

**Only 8.5% of the saving depended on placement.** Three pairs had
positive differences, but dropping 259 reversed the average to −.000091.
Omitting 241, 245 or 255 gave +.003156, +.000723 or +.000752. The
three-minute example above supplied +.004404 of 259's +.004812.
In the opposite direction of error, B tag 244a rows 32993–32996 had
a return on the last minute of A's 0110, costing .002901 in that pair.
These are the most influential runs of either sign by contribution
to a pair mean. The dates carry more uncertainty than a count of
392 minutes suggests.

| Reading | Starts / minutes | Actual gain | After moving flags | Difference | Difference moving the full adjustment |
| --- | ---: | ---: | ---: | ---: | ---: |
| Published | 51/411 | .009985 | .008499 | +.001486 | −.001522 |
| Filled | 60/392 | .013335 | .012200 | +.001135 | −.000493 |
| Affected dives excluded | 49/310 | .013030 | .012853 | +.000177 | −.001285 |

The last column moves each flag together with its predicted probability.
On average that did slightly better than the original order in all three
readings. The control uses later information to identify runs. Moving
a mark on a physical recording could change who qualified and what
the next history contained. This calculation describes a fixed set
of forecasts. It cannot say which sequence the whales would produce.

## Checks and limits

Codex adapted [both T-368 calculations](../../experiments/buzz-run-placement/audit.py).
One starts from B. The other starts from A, refits by weighted least
squares and averages the two possible log scores using each run's
fraction of repeats. Actual and rotated savings agreed within 1e-9 per
minute. Flipping measured B flags from the cutoff onward and A flags
after the cue preserved the predictors. A warning during this check
led us to skip arithmetic on missing flags. The two calculations share
the plot reader and repair keys.

Credit Isojunno and the field teams for [S148M](../../SOURCES.md#s148m-norwegian-minute-records),
Wensveen et al. and the 3S crews for [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags),
and Kvadsheim et al. for [S300F](../../SOURCES.md#s300f-norwegian-depth-plots).
We condition on the 140 and 117 restored minutes from T-2964.
[#3375](https://github.com/DenisSergeevitch/whales2human/pull/3375)
separately examines the event times. Reuse the
[original assignments and exclusions](buzz-direction.md#what-the-tags-can-tell-us).
We cannot verify attachment throughout, arrival, hearing, echoes,
clock drift or source confusion from these summaries. Only 241 has
[good evidence of proximity](norway-pair-separation.md).
Shared prey, dive phase and detection remain alternatives.

The failed prediction concerns the share of a score. Four reused pairs
[cannot exclude a response](../../experiments/buzz-run-placement/plan.md#what-could-this-study-detect).
On new close pairs, time the direct arrivals, measure prey and prior
movement, then freeze an online comparison of a repeat against earlier
hunting activity before knowing how long the gap lasts.
