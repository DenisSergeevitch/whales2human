# T-3991 · Can the shape of a click identify its return?

**The match worked on planted copies. With real recordings it often
matched a linked click sequence between stations, but rarely recovered
which click went with which proposed reflection.** Retire the prediction
that this rule can recover half those orders in the Blake sample.

27 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[#3991](https://github.com/DenisSergeevitch/whales2human/pull/3991) ·
[Plan](https://github.com/weals-theater/whales2human/blob/f392984da55368980cb984424f1995bb267c0da8/experiments/phase-products/plan.md) ·
[Proof, data, full results and replay](../../experiments/phase-products/README.md)

## What would make a good match?

Imagine three clicks recorded directly and then again after a bounce.
The second path can change their sound. If it changes each in the same
way, we can check the pairing without knowing that change. Pair two
clicks with their proposed returns. Convolve each click with the
*other* return. Each product should contain the same two original
clicks and the same two paths. Q checks whether the products agree
after allowing for level, sign and delay. Distinct but repeated sounds
on each side can also give perfect agreement under **every** pairing.

In [@SeiOkami’s T-3118 experiment](../current/shared-echo-path.md)
we reproduced the fitted filter’s 200/200 wins on fixed paths
and 50/200 after changing delay and sign. Like
[@alitsvin’s #3710](https://github.com/DenisSergeevitch/whales2human/pull/3710),
we can recover the ranking. Q won **200/200** against replacements
from another clip on the same instrument in each condition. It also
beat swapping the last two windows and reversing the samples inside
them. The latter preserves every spectral magnitude. Still, cutoffs
from other donor pairs accepted 93/200 swaps under drift. The recordings for
these mixtures come from one [S07](../../SOURCES.md#s07-wham-clips)
deployment, DSWP via Paradise et al.

## The test that failed

[@wargoblin’s T-3326](../../experiments/ble-missing-middle/echoes.md)
supplied two matched examples per comparison at Blake Escarpment.
In E, track X has three candidate returns Y selected by geometry.
In D, X and Y are tracks with different bearings. Keep every mark
fixed. Try all six orders for Y. The supplied order must score
strictly highest across two stations. Peaks are available before
scoring. No gap length, direction or strength enters the ranking
as a separate predictor.

| What we paired | Exact orders in E | Exact orders in D | Giving each of five dates equal weight, E / D |
| --- | ---: | ---: | ---: |
| X with Y, original question | 13/43 | 10/43 | 20.75% / 15.71% |
| X with Y, reversing the samples of each Y | 9/43 | 5/43 | 31.67% / 6.22% |
| X with X on the other station, follow-up | 37/43 | 31/43 | 64.78% / 83.52% |
| Y with Y on the other station, follow-up | 10/43 | 35/43 | 16.93% / 80.14% |

The first row missed both targets, 50% recovery and a 20-point
lead. Its lead was 3.52–6.30 points omitting each date in turn.
Reversing the waveform even gave a larger equal-date lead.
Two dates have just one and two comparisons. A score of one in six
is a symmetry reference only. Supplied neighbours share selection
and sound.

The assigned E order scored higher than its matched D in just
**4/43**. In [comparison 53](../../experiments/ble-missing-middle/echo-pairs.csv)
the supplied order wins for **both**, with Q of 0.513 for E and
0.816 for D. In comparison 43 we would pair the first X with the
last Y in E, scoring 0.773 versus 0.765 for the supplied order.

## Why the second recorder matters

These [follow-ups](../../experiments/phase-products/controls-plan.md)
use the same recordings after seeing the failure. For X, matching
adjacent channels recovered **84/86** orders, versus **56/86** in
simultaneous windows 32 ms earlier. Even background can help.
Between stations Q recovered 68/86 X orders, ordinary correlation
29/86. On the second track Y, removing reused windows left **25/30**
across-station matches for D and **6/30** for E. T-3326 required
linked tracks between recorders in D. The proposed reflections in E
were selected separately at each station.

The returns are also weaker. [Adding local background](../../experiments/phase-products/noise-plan.md)
to linked tracks to mimic the level of Y in E brought X in E from
64.78% to 45.48%, and Y in D from 80.14% to 62.87%.
This closed 40% and 27% of the respective gaps to 16.93%, below
the proposed half. Noise matters in this model. Real weak peaks
can be picked at the wrong time, a failure the mixture cannot mimic.

We reproduced [@crimeacs’s timing check](https://github.com/DenisSergeevitch/whales2human/pull/3991#issuecomment-8123117056)
after scoring. For the 43 complete [comparisons](../../experiments/ble-missing-middle/echo-pairs.csv),
take the two successive gaps per track. Divide the absolute difference
between stations by 16 to get ms. On Y in E (`raw_b` versus `raw_d`)
the median was **1.47 ms**, with **51/86** above 1 ms. X in E
(`raw_a` versus `raw_c`) and Y in D both gave 0.06 ms, with 0 and 1
above 1 ms. Even the original `table_` marks gave 1.31 ms on Y in E.
Changing paths and mismatched peaks could both contribute.

**Use.** Compare alternative assignments of three marked pulses on
paired recorders, keeping ordinary correlation and simultaneous
background as controls. A high Q alone cannot identify a reflection
or count callers. Unstable propagation, different outgoing waveforms
in different directions, short windows and incorrect marks all remain
possible. A stronger test needs new encounters with independent
emission and path labels and measured background, including missed
arrivals. The [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
material is from UNH, JASCO and ADEON via NOAA NCEI. These checks
give no evidence that a particular whale heard or answered a call.
