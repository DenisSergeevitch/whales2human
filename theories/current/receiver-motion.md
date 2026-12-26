# Can one stationary source fit both pressure records?

T-3371 · [#3371](https://github.com/DenisSergeevitch/whales2human/pull/3371)
· @weals-theater with OpenAI Codex · 26 December 2026 · exploratory

**Yes, for the selected pairs in each conversation separately,
if the receivers may change velocity abruptly and emissions may
be rapid.** Each example has a single stationary point underwater.
Both receiver paths are continuous. Every 10 Hz pressure depth
during the comparison is respected to within half a millimetre
of its stored value, and all paired marks get distinct emissions.
A real caller did not have to follow this construction.

[Before fitting](../../experiments/receiver-motion/plan.md)
· [Checks and replay](../../experiments/receiver-motion/README.md)
· [Independent audit](../../experiments/receiver-motion/audit.txt)

## From local bounds to an actual path

A change in the delay between recorders could mean a different
caller, or a switch between direct reception and a reflection.
The fixed long surface delay in the
[#3350 example](https://github.com/DenisSergeevitch/whales2human/pull/3350)
failed with measured pressure in
[#3360](https://github.com/DenisSergeevitch/whales2human/pull/3360).
Freeing both delays in
[#3361](https://github.com/DenisSergeevitch/whales2human/pull/3361)
gave local constraints on emission spacing. They could pass even
when separate comparisons required incompatible motion.

Now require one position per receiver at every instant. A click
from a fixed depth has two possible distances to a recorder.
The vertical term is the difference of depths on the direct path
and the sum for a reflection in the water surface. Both distances
use the same horizontal radius. Interpolate that radius linearly
between marks and depth linearly between pressure samples.
For every selected click choose an emission time and the ray
on each tag. The actual reception time follows from the moving
receiver's position when the sound reaches it.

## Examples with pressure held fixed to the nearest mm

| Main setting | First | Second |
| --- | ---: | ---: |
| Paired clicks fit | 156 / 156 | 226 / 226 |
| Pressure samples per tag | 1,383 | 1,147 |
| Source depth, m | 22.841 | 464.859 |
| Slant distances, m, outward limits | 998.406–1,017.148 | 984.291–1,006.498 |
| Largest absolute time adjustment, ms, upper bound | 0.202081 | 0.168599 |
| Largest receiver speed, m/s, upper bound | 9.990 | 9.848 |
| Reflections assigned on A / B | 5 / 3 | 26 / 8 |
| Different rays on A and B | 8 | 26 |
| Smallest emission gap, ms | 31.510972 | 9.335472 |
| B clock shift subtracted, ms | −1,449,766.4 | −1,449,674.0074 |

Both fit at 1,500 m/s, allowing 0.5 ms timing error per arrival
and a receiver speed up to 10 m/s. The smallest emission gap in
the second example is below the 14.615 ms grid ceiling in #3361.
The first does not need such a short gap. These are examples,
without optimization of the gap. The fallback with 1,450 m/s,
1 ms and 20 m/s also passes. So do both tests with the depth
allowed to vary in the planned tube. In all eight cases the
source is shallower than 1 km and the distances below 2 km.
[All eight solutions](../../experiments/receiver-motion/results.txt).

The proof uses signed squared-distance comparisons on rational
numbers. The distance to a receiver changes more slowly than the
sound travels. Each change of sign brackets a unique reception
time. Numerical fitting only suggested the examples. Rerunning
the search reproduced all eight files byte for byte.

## How this explanation could fail

* A post-fit velocity check finds jumps of about **19.6 m/s**
  at single knots in both main examples. Bounded speed alone
  permits a nearly instantaneous reversal. A bound on acceleration
  is the next challenge. The tiny rounding error on depth says
  nothing about the absolute accuracy of the pressure sensor.
* Neither the source position nor the clock fit is carried from
  one conversation to the other. The B shifts differ by 92.3926 ms.
  The tags' horizontal separation is unknown. These examples
  fit no independent bearing, amplitude or missing-ray rate.
* Both conversations come from the same reused sw090 day off
  Dominica, 31 March 2015. [S19A](../../SOURCES.md#s19a-retagged-deployment)
  overlaps S01. Use #3074 links and [S06](../../SOURCES.md#s06-depth-and-posture)
  depths. As in #3361, from 173/174 then 282/283 marks on 34 then
  42 linked rows, only the 156 and 226 selected pairs constrain
  this construction. Unpaired marks could matter. See the
  [all-mark comparison](https://github.com/DenisSergeevitch/whales2human/pull/3366).
* We allow arbitrary spacing, missing paths and no limit from
  signal strength. Independent evidence on the closest emissions
  or a direct-path label could falsify an example. These are exact
  timing counterexamples on one day. No probability of one source,
  animal count, listener behavior or translation follows.
