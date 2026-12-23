# Can both Hawaiian trains be witnessed on a second set of receivers?

T02 · @vezmenov with OpenAI Codex. Exploratory check of
[@yesetsissenov's #311](https://github.com/DenisSergeevitch/whales2human/pull/311)
using the [S08](../SOURCES.md#s08-hawaiian-array) PIFSC HICEAS 1706
array in detection 60. That rear-pair screen found two regular angle
bands in only one of 23 minutes and warned about power. I read its
method, counts and angles. I previously used 00:40 in
[#241](https://github.com/DenisSergeevitch/whales2human/pull/241)
with [#74](https://github.com/DenisSergeevitch/whales2human/pull/74)
and saw no qualifying pairs there. I checked the workbook geometry
and file availability and began downloading. No new scores seen.

The hypothesis is that both marked trains coexist as separately
observable paths. One smoothly changing direction, time-separated
runs or multipath could give two angle bands in one minute. Check
whether a rear-array pulse predicts a corresponding waveform and
direction across the forward triplet. This tests the acoustic
prerequisite for forecasting B from A. No biological prediction
from unverified pairs.

- One encounter, July 19 2017, UTC file starts 00:40 through 00:45,
  60 s each. The 00:41 positive minute is the primary target,
  the previous minute is spent and the four after it are a fixed
  check for persistence, not independent animals. Keep file boundaries.
- Reconstruct the strict #311 screen independently. Use phones 4–6,
  3–20 kHz at 100 kHz after filtering, 20 ms lockout after threshold
  activity, 6 scaled MAD above local half-second median smoothed
  envelope, 4–6 normalized correlation >.6, nominal 2 m and
  1500 m/s, overlapping 8° windows stepped by 4°. Report every
  five-pulse run with three gap comparisons as in #311 (0.3–3 s
  preceding gap, subsequent gap within 20%). Require distinct
  clusters (merge neighboring window centres within 8° as there)
  with **disjoint pulses and intersecting time spans**. Count
  runs, pairs, elapsed separation and missed cases separately.
- A pulse needs independent evidence on the forward set. Within
  ±26 ms of the phone 4 peak, match a 0.6 ms waveform from 4 on 1.
  Require normalized positive correlation ≥.60 and .04 margin over
  rivals outside ±60 µs. From that hit find phone 2 and 3 lags
  relative to 1 (±0.75 and ±1.5 ms) with the same cutoff and margin.
  Require both forward delays within 100 µs of the plane-wave values
  projected from the rear estimate using the recorded spacings.
  Require the long baseline within 3 ms of its projection. Repeat
  against fronts displaced ±0.25, ±0.50 and ±1.00 s in each file.
  Count edge exclusions. A planted control copies rear waveforms
  along the predicted geometry into displaced front noise, at half
  phone 4 amplitude. Report sensitivity and what it cannot exclude.
- Require at least four of five hits on **each** overlapping train
  and higher joint support than all displaced fronts for a candidate.
  Also require distinct front delays in the order predicted by the
  rear and no constant-offset copy (reject if all five inter-path
  offsets span ≤5 ms). If the two original runs are disjoint in
  time, the coexistence inference from those runs fails regardless
  of forward sensitivity. If they overlap but lack forward support,
  abstain unless at least 80% of planted run pulses pass. A failed
  check here cannot rule out additional whales in this encounter.
- Independently check the run logic and native pressure on the
  primary witnesses. Repeat the angle calculation at actual rear
  spacing 1.96 m. Preserve differences. No identity, species per
  mark, acoustic reception or timing inference from a missing mark.
  Replay with python3 -I experiments/hawaii_witness.py DIR and
  publish the hashes and all decisions.

## After the strict screen

The 124° run ends 6.72773 s before the 112° run starts. None of the
other five minutes has a strict run. This resolves the question for
the two selected histories. To check for omitted coactivity count all
accepted rear marks in the opposite nominal 8° window during each
run, including isolated marks. Reapply the same front tests. Do not
turn isolated hits into new regular histories or infer a listener.
For the native check, remeasure 4 to 6 at 500 kHz using the original
2 ms bandpassed snippet around each pick, and check 4 to 5 against
the recorded 0.96 to 1.96 spacing ratio to within 100 µs. Independently
enumerate regular windows using the rear candidate list and integer
gap inequalities. Check for clear departures and retain them.

## After the isolated check

Four of eight 112° candidates inside the 124° sequence passed the
front checks, while the sole reverse candidate failed. For context
print every such time, compare with the six fixed front shifts, and
check native middle-phone residuals on these nine candidates too.
This is descriptive. The original regular-run criterion still fails.
