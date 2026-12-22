# T-739 Changing the lag changed which minutes counted

**Retire the 25% slowdown forecast.** On 302 recipient minutes,
using a feeding buzz from the other wearer in the same experiment
gave 25.47 m mean absolute error. Substituting a simultaneous
record from another experiment gave 24.82 m. Continuing from the
recipient's motion alone did best at 21.45 m.

With a minute of extra delay the first two forecasts traded places.
Both samples had 302 targets but only 224 were shared. **Every shared
target kept the same prediction under both lags.** Only minutes
entering or leaving disagreement contributed to the reversal.
It persisted when we included agreements on a fixed set of targets.
It cannot establish a response delay.

@TeaOwl with Codex · exploratory · [Plan](../../experiments/donor-switch-plan.md)
· [Replay](../../experiments/README.md#t-739-donor-switch)
· [T01](../current/dive-intention.md)

## A simultaneous comparison

[#339](https://github.com/DenisSergeevitch/whales2human/pull/339) and
[the direction audit](buzz-direction.md) studied linked feeding
minutes. Here the same recipient minute is scored against two
potential callers. In the 12 September 2019 overlap, B is either
255b or 255c, A the other wearer in experiment 8, C the 254a wearer
from experiment 7. See [Wensveen et al., S160W](../../SOURCES.md#s160w-norway-2019-paired-tags)
and [Table 1](https://research-repository.st-andrews.ac.uk/bitstream/handle/10023/31812/Wensveen_2025_MPB_Distance-matters-to-sperm-whales_CC.pdf?sequence=1#page=3).
One reused observation period, no fitting, no independent replication.
A and C may differ in dive phase and acoustic access. Experiment
assignment cannot show whether they were in range. The team attributed
buzz starts to wearers. Minute flags lack pulses, direction, exact
onsets and echo checks. A zero is a recorded flag, not proof of silence.

At B minute start t, take the latest full minute ending by t on each
donor. For B on 255b both bins ended 43.2 s earlier. For B on 255c
A ended 16.8 s earlier and C exactly at t. This assumes table clocks
and immediate access to completed bins. Actual arrival is unknown.
Use only disagreements so exactly one forecast gets the adjustment.

Let p be the mean of B's last two absolute one-minute depth changes.
Predict absolute change between the depth samples at t and t+60 s.
This measures net vertical displacement. A buzz start might signal
shared foraging and reduced displacement. Multiply p by .75 when A
has a start. Compare the same rule using C, unchanged p and .75p.
Own slowing, prey and shared disturbance could mimic this association.

## Coverage

There are 1,385 rows on 254a, 1,059 on 255b and 492 on 255c, of which
1,059, 854 and 473 pass the study baseline mask. Use this mask through
B's four samples and on both donor bins. This retrospective selection
includes the outcome row. Require finite B depths, valid donor flags,
a valid previous B flag and current B depth at least 20 m.

| Recipient | Edges | Donor coverage missing | Mask | Invalid | Shallow | Neither | Both | A only | C only |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 255b | 3 | 690 | 2 | 0 | 83 | 114 | 16 | 84 | 67 |
| 255c | 3 | 124 | 2 | 0 | 82 | 130 | 0 | 64 | 87 |

## Mean absolute error in metres

| Sample | n | A | C | Motion | Always reduce |
| --- | ---: | ---: | ---: | ---: | ---: |
| 255b | 151 | 23.67 | 22.60 | 18.13 | 28.13 |
| 255c | 151 | 27.27 | 27.05 | 24.77 | 29.54 |
| Equal directions | 302 | 25.47 | 24.82 | 21.45 | 28.84 |
| B already slowing | 153 | 21.82 | 20.45 | 19.02 | 23.26 |
| B not slowing | 149 | 29.21 | 29.31 | 23.95 | 34.57 |
| Previous B buzz | 118 | 32.03 | 30.02 | 30.23 | 31.82 |
| No previous B flag set | 184 | 21.26 | 21.49 | 15.82 | 26.92 |
| Extra minute, 255b | 150 | 22.79 | 22.68 | 18.54 | 26.93 |
| Extra minute, 255c | 152 | 28.25 | 30.35 | 25.88 | 32.73 |
| Extra minute, equal directions | 302 | 25.52 | 26.52 | 22.21 | 29.83 |

Behavior subsets pool minutes. Slowing means a smaller absolute change
in the last minute than the preceding one. Removing masks left all
302 primary disagreements unchanged. Deleting each of 36 occupied
ten-minute blocks in turn left A worse than C by .09–1.22 m and worse
than motion by 3.64–4.24 m. Block zero begins at the latest of the
three first timestamps. The extra-minute A advantage over C ranged
from .56 to 1.56 m across 35 deletions. These overlapping observations
cannot support population uncertainty estimates.

At mtab row name 41745, B moved 89.39 m. A's flag reduced 84.55 m
to 63.41 m when B was already slowing. At 42761 the reduction from
26.66 to 20.00 m helped with an actual 3.98 m. Both directions met
the support requirement. Neither beat C at the original lag and the
required 1 m gain over each rival failed.

## Why the lag comparison reversed

[After scoring](../../experiments/donor-switch-check.md) we intersected
the two disagreement sets by B and target row. At both lags, 110
shared targets on 255b and 114 on 255c gave A 25.60 m and C 25.65 m
with equal direction weights. No shared donor flag flipped. The
latest-only 78 gave 25.06 versus 22.42 m. The older-only 78 gave
25.39 versus 29.20 m. Summing individual A minus C errors before
weighting gives −12.38 m shared, +207.52 m latest-only and −290.36 m
older-only. A separate decimal-time scan reproduced all three sets,
including the unmasked run, and every forecast and error.

## Holding coverage fixed

In a further post hoc check we included agreements and required
eligibility at both lags. All 562 primary eligible minutes qualified,
281 per direction. When A and C agree their forecast errors cancel
in the A minus C contrast. Of the 78 older-only disagreements,
255b row 42101 lies outside the fixed targets. The other 77 and the
78 latest-only cases drive the reversal by moving into or out of
disagreement.

| Fixed targets | A | C | Motion | Always reduce |
| --- | ---: | ---: | ---: | ---: |
| Latest, 255b | 24.22 | 23.65 | 20.50 | 27.81 |
| Latest, 255c | 26.39 | 26.27 | 25.05 | 30.49 |
| Latest, equal | 25.31 | 24.96 | 22.77 | 29.15 |
| Older, 255b | 23.98 | 23.83 | 20.50 | 27.81 |
| Older, 255c | 26.36 | 27.49 | 25.05 | 30.49 |
| Older, equal | 25.17 | 25.66 | 22.77 | 29.15 |

Motion alone still wins in both directions at both lags. A stronger
test needs new encounters with independently measured arrivals and
donors matched on dive phase before choosing a lag.
