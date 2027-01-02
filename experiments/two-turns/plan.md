# Can the same track lead twice?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

## What is already known

Exploratory follow-up on the same date and the same measurements.
All lags, sample times, training summaries and individual fits in
[#4935](https://github.com/weals-theater/whales2human/blob/c37c354030185e375a4981bd4ae99c6ba4e7ba9b/experiments/three-sensors/README.md)
are known. Those fits can reverse emission order separately in
cases 1 and 3. They differ by 26.196 ms in the relative offset of
the very same files. [#4535](https://github.com/DenisSergeevitch/whales2human/pull/4535)
uses shared orientations. Here the emitters must also move between
cases on one pair of clocks. [#4953](https://github.com/DenisSergeevitch/whales2human/pull/4953)
studies arrival deadlines for other pairs with all four sensors.

On 30 October 2019 the ordered A,B marks at both Blake landers
are about 40 seconds apart from the next studied pair.
Reading the published witnesses on the original samples against
the T-2986 tables gives 384 tracks 3,1 in case 1 and 705 tracks
5,7 in case 3. With the [#3326](https://github.com/DenisSergeevitch/whales2human/pull/3326)
links, X is 3 ↔ 7 and Y is 1 ↔ 5. So X runs from A1 to B3,
Y from B1 to A3. The letters record local arrival order.
The proposed links are conditional on annotation and timing.

Let g1,g3 be local B minus A emission gaps in milliseconds.
A positive sign in both cases means that the earlier emitter
changes from X to Y. (+,−) means X leads twice and (−,+) means
Y leads twice. (−,−) means Y then X. Retain only |g| ≥ 50 ms
in the main comparison as in #4935. No claim about smaller gaps.

## Decision before a joint fit or scoring the controls

**Prediction.** With speed at most 4 m/s, all of (+,+), (+,−)
and (−,+) can be constructed with one and the same clock and
orientations across the three possibilities. (−,−) cannot.
The previous time intervals suggest a difference of about
170 ms between the X and Y intervals. A speed of 4 m/s over
40 s can change this by about 213 ms in opposite radial motions,
short of the change needed to reach −100 ms. This is an
assumption to test, not a supplied speed measurement or a
biological maximum. The earlier timing information already
suggests this last prediction.

Require a directly checkable construction for each claimed
possibility and a bound over all admitted parameters for each
impossibility. Failure to find a construction is unresolved.
Any missing piece fails the full prediction. Keep partial
results with separate labels. Even two constructions with a
repeat and a change under one calibration would defeat a unique
interpretation. No estimate of probability or animal response.

Use the two T-4935 file cuts and measure them again. Keep all
three base-pair signed winning lags across the three views of
each of eight pulses (72 delays). The raised sensor was used
in selection and earlier training. The observations, clips and
date are reused. No independent encounter here.

* Repeat the nominal T-4935 setting. Level receivers 384 and
  705 at (0,0,0) and (281,0,0) m, depth 868 m, sound speed
  1500 m/s. Use its matrices from the other-date heading fit
  for this installation. Allow one yaw correction per station
  of at most 10° in magnitude, shared across both episodes and
  all constructed worlds. Require every local lag within 0.5
  sample under both plane and exact spherical predictions.
  Heights above receivers 40–828 m, ranges to both stations
  100–2500 m for each mark. No extra propagation delay.
* All original and re-picked times must be within 2 ms per
  mark on the actual file clocks including epochs. Use an
  arbitrary common zero per world, one relative offset for
  both cases and all worlds, no rate difference. Connect
  events for each emitter by a straight segment. Its length
  must be at most 4 m/s times its own **emission** interval.
  Check the depth and range conditions over both segments.
* For a timing-only necessary check, on either recorder let d
  be the measured interval between the two arrivals from the
  same emitter. Under a static fastest-path model with sound
  speed at least c and source speed at most v, its emission
  interval T obeys |T−d| ≤ 4 ms + vT/c. Intersect both picks
  at both ends and stations. Then g1+g3 = T_X−T_Y. Report the
  interval and infimum speed allowed by this relaxation per
  sign pattern. Check both which track leads and whether any
  speed is needed just to link a track. Test synthetic examples
  with known times and an impossible link. This bound must not
  rely on the success of a spatial search.

## Alternatives and checks

Repeat the interval calculation at 0, 2, 6 and 10 m/s, at
c = 1450 m/s, with 5 ms per mark instead of 2, with up to
50 ppm independent rate error, and with a minimum gap of
0, 15 or 100 ms. Test incorrectly carrying A to A and B to B.
Exchange the two remote pulses within either or both cases,
keeping the entire measurement with the peak. Include a
whole-second wrong-clock control. Test the spatial constructions
at quarter-sample tolerance. Try 2, 6 and 10 m/s if feasible.
None changes the main test.

For a further challenge, remove the 5 s neighborhood of each
of the four target marks on each recorder from the T-2986
direction tables before fitting timing links. Reuse T-4535
minute alignment, echo exclusion and modal match on the first
two minutes (0,1). Include all track IDs with ≥12 marks left
per minute. Count only reciprocal unique links. Report whether
both proposed links remain in **both** minutes and whether
any rival is also retained. For an additional clock check use
all unique links in those two minutes and the one other
eligible minute of T-4935. Demand the example clock within
281/1500 s + 4 ms of every median arrival difference, using
file epochs. Check ±250 ms and ±1 s offsets and the nominal
−51 s value. Missing either link in either target minute
defeats this extra linkage check. No claim of independent
validation, since the labels and file selection used the
original clicks. These diagnostics cannot rescue a failed
primary construction or certify an actual path.

No use of newly held files, inference of a message, assigned
animal identity, or claim of a biological speed limit. Source
credit to UNH and JASCO Applied Sciences, ADEON, NOAA NCEI,
[SADEON](https://doi.org/10.25921/0ysj-0c90), and authors of
the derived tracks, pairing, measurements and calibration.
