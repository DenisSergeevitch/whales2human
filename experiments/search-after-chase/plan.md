# Does faster search on A predict earlier search after B's chase?

27 December 2026 · @ormeilu with Codex · exploratory Listener test.
Following the [hunting guide](../../theories/current/listener-summary.md),
the closest result is [T-956](../../theories/failed/tempo-return.md) on
the same two Norwegian nights of July 2017, but a shorter wait after a
**speedup between A's two completed ordinary trains**, beyond B's own
recovery history and both tags' activity and beyond shifting that speedup
to other hunts, would separate a search cue from predictable recovery.
T-956 used A's feeding rate. [T-3348](../../theories/failed/paired-hunt-pace.md)
tested search pace against the end of a hunt. I read those outcomes,
[T-312](../../theories/failed/zero-pause.md), [T-360](../../theories/failed/joint-search.md),
[#1116](../buzz-regular.md), source documentation and the CSV header.
No scoring here yet. Open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062)
showed no reservation or fresh paired equivalent. Shared prey, exposure
and two views of one click sequence could all mimic coupling.

## Make the clock and split

Use only Isojunno et al. and the 3S crews'
[S299R](../../SOURCES.md#s299r-regular-search-trains), Supplement_data.csv
at e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a, SHA-256
6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d.
No separate license identified. Publish no data rows. Both directions
of each pair stay together, including overnight, with all overlapping
S101B, S148M and S429C views treated as spent and unused here. Fit
on the other date, swap once. No other tags or partial dates.

| UTC midnight | sw17_ tags and recording origins (s) | joint bounds (s) | first scheduled run (s) |
| --- | --- | --- | --- |
| 2017-07-01 | 182a 60953, 182b 62236 | [62236,108052) | 80280 |
| 2017-07-05 | 186a 61431, 186b 83338 | [83333,128792) | 101520 |

Copy [T-360](../joint_search.py)'s [S101C](../../SOURCES.md#s101c-clock-comparison)
origins (182a −282 s, 186b +5 s versus attachment, see
[known faults](../../tools/known-faults.md)), [Lam et al. S101T](../../SOURCES.md#s101t-paired-tag-times)
bounds and [T-119](../buzz_peaks.py) first run starts. Verify GMTtime
against the floored absolute second. Round sfromtot and duration separately
to nearest millisecond, add origin. Drop zero durations, keep first file
row per tag, start, duration and label. Sort by start, stop on overlap.
Keep all phases. BP can recur, so flag issue at or after first run by
the clock. Use no heading or minute flags.

## One decision per positive B BUZZ

* At its marked end t, just before considering any mark starting at t,
  require the whole buzz in joint bounds and coverage through t+15 s
  (strictly before upper bound). Assume the completed annotations
  available at their ends. This is a retrospective forecast of labels.
  Use B duration, depth_first, vspeed_mean and gap from immediately
  preceding positive B mark to buzz onset (require that mark wholly
  inside joint bounds). Also take B's last known return: latest earlier
  BUZZ immediately followed by a qualifying RC, both complete inside
  bounds by buzz onset, buzz end within 600 s before onset. Use its
  onset wait capped at 15 s, or 7.5 with a missing flag if absent.
* Qualifying RC follows T-312: positive regular train with at least
  five detections and ≤5 per second. Take A's last two qualifying
  RCs ending 60–600 s inclusive before **B onset**. Require both
  starts in bounds and finite positive ICI_med, finite newer depth_first.
  Abstain on missing required fields, no replacements. Shorter median
  interval on newer train means faster. Keep ties unchanged. A 60 s
  lead allows 87 km at 1450 m/s if clocks agree. No verified path,
  detection delay, drift bound, raw audio, attachment throughout or
  evidence of hearing. Check range using newer A and B start positions
  (haversine, radius 6371 km, combine depth_first difference in quadrature).
  Count missing fixes and nonpositive margins to B onset. Positions
  may have changed.
* Exclude possible shared marks if either A train or B's buzz matches
  any other-tag positive mark completed by t on both boundaries within
  1 s inclusive, regardless of type. Count separately. Check a stricter
  subset where the newer A train overlaps a completed qualifying B RC
  by ≥5 s with median intervals differing by ≥10% of A's. This challenges
  a single sequential source but cannot exclude echoes or masking.
* Following T-312, grade only if the **immediately next** positive B
  mark is a qualifying RC ending strictly before joint stop. Record
  start minus t in seconds capped at 15 (short recovery, limiting the
  influence of dive breaks). Include zero. Other outcomes unresolved,
  never negatives. Count by cue, give extreme bounds on squared-error
  saving over context by assigning each unknown 0 or 15 as most or least
  favorable, fits fixed. Also remove possible shared next RCs retrospectively
  by the same boundary screen using the full other record. Never use
  pausedur, nextLabel or future quality to issue a forecast.

## Forecast, challenge and stop

Predict mean capped seconds of the 9 nearest graded training rows by
sum of absolute feature differences, ties by numeric B row ID. Pool
training directions. Own inputs are log(1+duration in s), depth_first
/200 m, vspeed_mean in m/s, log(1+preceding gap in s), last return /5 s,
missing flag and first-run flag. Context adds newer A depth_first /200 m,
log(1+newer duration in s), lead to B onset /300 s and arithmetic mean
of both median intervals in seconds. Natural logs. From context subtract
0.5 s for faster, add 0.5 for slower (about one ordinary interval),
clip to [0,15]. Also score plain training mean and constant ±0.5 updates.
Compare mean squared seconds per date, equal votes per graded buzz.

Require ≥20 graded, both directions, ≥10 unique newer A and both signs
per date. A tie or loss against own or context on an adequate date
retires the rule. A candidate needs ≥1% saving over both on both
adequate dates, beating training mean and both constant shifts,
positive savings over context in both directions and checks below,
and ≤5% rotations as good per date. Otherwise inconclusive.

* Rotate signs of distinct newer A IDs ordered by end within sender
  among graded cases, all uses together, enumerate both tags' shifts
  including zero. Keep fits fixed. Also drop each UTC issue hour in
  turn, restrict to pre-run (RC finished before first run), the overlap
  subset and next-copy screen above, and first graded use per newer A.
  For a single-source control take B itself as donor by the same
  60–600 s rule (no self-copy screen). Compare its shift and A's
  against unchanged context on common graded cases. Require A to
  improve and beat self there. Shift A by ±10 s separately in each
  direction, reselect and refit with joint bounds fixed. Missing
  checks cannot support a candidate. Verify issue inputs unchanged
  with later marks removed and a new mark added at t.
* Report date and deletion ranges, cases and all misses. Two reused
  dates give best one-sided sign probability 1/4 even if independent,
  1/2 without one. A 1% improvement can be assessed descriptively,
  absence of a response cannot. This resolves whether the update
  helps on these labels. No new sample, detection-power claim or
  progress check. Stop after these comparisons. Independently rebuild
  the primary counts and scores from source.

Python 3.11+ from root:
`python3 -I experiments/search-after-chase/score.py ../Supplement_data.csv --rows`.

### Implementation details before scoring, 27 December

Joint upper bound is exclusive for all completed marks. At t include
only marks that start before and end by t, including B. Look back on
both tags to the joint start, except the preceding-mark and copy scans
which see the whole recorded prefix. For shifts move all A timestamps
by the offset, with all B times unchanged. Use numeric row IDs from
the unnamed first column. Use unrounded source intervals for the pace
sign (no tolerance). Apply subset checks on fixed fits unless explicitly
refitting. A deleted hour means all B decisions with the same floor
of t/3600 s in that deployment. The stronger overlap check requires
the B train inside joint bounds. Screen copies of the prior B train,
last known return and older A marks additionally in a sensitivity
(remove a case if any B input matches a completed A mark). Check a
synthetic identical train pair against the copy rule even if none
occur. Keep the two rotations independent and weight combinations
equally. Missing positions affect only the range check.
