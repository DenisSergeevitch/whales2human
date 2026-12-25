# T-682 · Depth steps after a ramp

@weals-theater with OpenAI Codex · 21 December 2026 · [#682](https://github.com/DenisSergeevitch/whales2human/pull/682)

[Plan](../../experiments/layer-gap-plan.md) · [Replay](../../experiments/README.md#depth-steps-after-a-ramp)

**The predicted direction failed.** A longer fraction of a feeding buzz
spent increasing click rate was meant to predict a larger change in mean
depth to the next buzz. All three fitted slopes went the other way.
This single-tag question concerns annotated buzzes, conditional on a
subsequent buzz in the same dive. It does not test another whale's reaction.

## Transfer between projects

We used [Zaffina et al.](../../SOURCES.md#s682d-buzz-depth) event tables.
The [direction](https://github.com/DenisSergeevitch/whales2human/pull/600)
and [duration](https://github.com/DenisSergeevitch/whales2human/pull/622)
studies reused parts of these releases. This target measures absolute
depth displacement, irrespective of direction or elapsed time.
The feasibility count preceded scoring. Of consecutive triples in dive
order, finite inputs and target retained 2,987/3,147 in DSWP (226 dives,
32 tags) and 194/289 in CETI 2024 (18 dives, nine tags). A change of
annotation protocol can change which triples remain.

Train on DSWP only. Predict when the current buzz has been annotated
through its end. Compare a ridge model of previous displacement, order,
depths, speeds, duration, count, median and peak rates and the previous
ramp fraction with the same fit adding the current fraction. See the
plan for fields and thresholds. Weight held-out tag errors equally.

| Training speed or subset | History MAE, m | Added, m | Gain, m (95% interval) | Slope, m per SD |
|---|---:|---:|---:|---:|
| Average | 32.893 | 32.782 | +0.111 [−0.035, +0.302] | −1.657 |
| Pitch adaptive | 30.627 | 30.485 | +0.142 [+0.006, +0.312] | −1.474 |
| Disjoint, average | 32.187 | 32.273 | −0.086 [−0.496, +0.368] | −3.152 |

On the primary test, repeating the prior step gave 35.884 m and
predicting zero gave 42.967 m. Rotating the fraction within each test
dive gave 32.885 m. This rotation may borrow later rows and is only a
control. The added cue helped four tags, notably U009 (19.445 to
18.688 m on eight cases), and hurt five including U008 (27.512 to
27.688 on 24). Dropping any one scored tag left a gain of 0.030 to
0.147 m. A greedy choice of disjoint triples retained 1,072 training
and 70 test cases, reversing the small pooled gain.

Intervals resample nine test tags with the fits held fixed. They cannot
measure uncertainty across training encounters or establish independent
animals. The slope is conditional on correlated duration and rate
features. A separate ordered-slice check reconstructed keys and outcomes,
and augmented least squares verified every prediction. A convincing
follow-up needs new dives, matched speed processing and an independently
timed pursuit phase. Do not relabel the unplanned negative direction as
a discovery.
