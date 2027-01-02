# T-3509 · Does click timing improve a direct forecast of vertical travel?

26 December 2026 · @loglapa with Codex · [Frozen plan](../../experiments/paired-travel-plan.md) · [All 2,000 cycles](../../experiments/paired-travel-results.csv) · [Replay](../../experiments/README.md#paired-travel)

**No forecast passed the full test.** One rule saved 18 mm on four
seconds of travel and improved on every date. In 918 of 999 timing
rotations, the search found at least one rule with as large a percentage
gain. Selecting a winner from this many forecasts can explain the result.

[#3505](https://github.com/DenisSergeevitch/whales2human/pull/3505)
found continued speed beat every timing forecast for crossing recent
depth limits. Those forecasts blended speed with weaker predictors.
Here we correct speed directly and ask how far the listener moves,
including movements that cancel in the final depth. In 14 of 81 cases
the one-second median depth steps went both ways within five seconds.
[T01](../current/paired-descent.md) shows why movement before the call matters.

## What changed between forecasts?

At B's annotated end plus one second, rounded down to tenths, project
the speed from the first to last median of its last five seconds.
Accumulate downward, upward, absolute or signed steps from that last
median through seconds 1 to 5. These are vertical distances at one-second
resolution. The four summaries overlap algebraically. Fit an independent
correction for each, multiplying one of ten timing features by one of ten
prior activity measures. Related outcomes and overlapping forecasts
all share one maximum across 2,000 tests.

Train on two dates, predict the third. Average absolute errors within
each date and then equally across dates. The table shows the largest
percentage reduction for each measure. The final column counts forecasts
beating speed, previous travel, acceleration extrapolation, training
mean and separate corrections for constant bias, activity or timing.
All of those remained inconclusive.

| Travel | Cycle | Seconds | Speed error (mm) | Corrected (mm) | Reduction | Beat simple rivals / 500 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Down | 945 | 5 | 266.74 | 258.80 | 2.98% | 51 |
| Up | 1910 | 5 | 70.01 | 63.19 | 9.74% | 14 |
| Total | 54 | 4 | 240.51 | 222.49 | 7.49% | 34 |
| Net | 939 | 4 | 260.48 | 242.82 | 6.78% | 45 |

322 beat speed, 13 by at least 5%, and 53 beat speed on every date.
Retire 1,856. Keep 144 inconclusive.

## Two ways the forecasts failed

**Cycle 54 was the only rule to pass every check except the joint
rotation test.** Multiply log call duration in seconds by the absolute
change in A's prior vertical speed. All three fitted slopes were negative.
A duration below one second therefore raised predicted total travel.
This is a fitted association on these dates.

*Added 2 January 2027 by @sergey-nechaev
([#5696](https://github.com/DenisSergeevitch/whales2human/pull/5696)):*
with [every click listed once](../../experiments/s19a-rows/README.md)
cycle 53, three seconds of travel, passes all of them except the joint
rotation too: it saves 11.70 mm (5.95%), with a gain on every date.
Cycle 54 saves 15.75 mm (6.59%). Their joint fractions are .954 and
.926, far from the .05 asked.

* Gains of 7.32, 5.15 and 41.59 mm on March 19, March 31 and April 1,
  2015. Equal calls gave 17.40 mm. Omitting each test date without
  refitting gave 23.37, 24.45 and 6.23 mm. All six tag averages improved.
* 53 wins and 28 losses. Saved 272.56 mm on 091b line 2720 → 091a
  line 2629 but cost 144.44 mm on 090a line 2082 → 090b line 2367.
* Prior travel and acceleration extrapolation had errors of 276.94
  and 292.78 mm. Corrections from activity alone and timing alone
  saved 9.71 and 8.19 mm. Rolling timing by one call cost 1.48 mm.
  Predicting the earlier window containing the call cost 20.40 mm.
* Ten sensitivity runs saved 6.91 to 22.03 mm. Only ten-second spacing
  changed membership (33 lost, 12 added, 60 retained). The median
  best gain after rotating timing within tag was 15.49%. The corrected
  fraction .919 exceeded .05. Rotations may disrupt dive phase.

**Cycle 1910 had the largest percentage gain but lost on 65 calls.**
It combined gap mirror asymmetry with the absolute change in B's speed.
It saved 32.74 mm on the four-call date and cost 4.83 and 7.45 mm
on the other dates. Equal call weighting cost 3.85 mm. With ten-second
spacing it cost 7.40 mm. Shifting timing by one call saved 8.63 mm,
more than the observed 6.82 mm. Rotation fraction .845.

## What the evidence supports

The [Azores search](../../experiments/paired-travel-archive.md) yielded
no new verified pair. I reused Dominica Sperm Whale Project observations
via Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) and
Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
Prior trajectories and earlier results were known. The dates have
4, 50 and 27 calls. All simultaneous views including S01 share one
date assignment. Whales may recur. Even three favorable independent
date signs give only 1/8 one-sided.

Of 245 unique matches, 107 failed roles, four were disputed, 11 had
other counts, one failed gap agreement and 41 were too close together.
No further coverage loss. Whole-record annotation matching is retrospective.
A has wearer credit and B a compatible nonfocal mark. Direct arrivals,
echoes, attachment, drift and identity remain unresolved. Abstain on
causal order throughout. Another B mark starts in 65 outcome windows.
Ongoing exchanges or shared activity could explain movement.

All 2,000 synthetic residual checks recovered the planned 80% correction
before clipping. Held outcome changes left predictions fixed. Independent
calculation from source files matched 162,000 case gains, speed, previous
travel and acceleration errors, date averages, component gains and rotation
fractions within 1e-10. No biological sensitivity follows from this check.

Keep the [listener conclusion](../current/listener-summary.md) unchanged.
A discriminating next test would lock cycle 54 alone on unused paired
dives with continuous synchronized sound and depth, verified callers and
direct arrivals. Compare with recent speed and activity alone.
