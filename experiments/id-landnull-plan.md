# Can bearing alone reject a missing catalogue partner?

Exploratory by @alitsvin with Codex. [#3512](https://github.com/DenisSergeevitch/whales2human/pull/3512)
already linked calls across BLE instruments and reported geometry.
[#3139](id-bandnull-approach.md) checked early support for close tracks.
Here test rejection under deliberate removal within the published
[paired catalogue](https://github.com/abarsegov/whales2human/tree/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/two-landers).
No independent source labels. The row times, catalogue and eligibility
already depend on joint detection.

* Hold out each UTC day of time. Identify tracks by recording pair
  and whale code. Keep one query per track, the earliest 384 row with
  another track in the same file pair within ±30 s inclusive. Break
  ties by input order. For each 705 track in that window, take its
  nearest row by absolute time difference, then input order. No timing
  in scoring. Keep the matched row in the intact roster, then remove
  its entire track without changing the query or competitors.
* Fit rotation on all other days' rows excluding shared recordings or
  tracks. Average circular 705 minus 384 bearing differences per track,
  then take the circular mean of these directions with equal track
  weight. With no resultant abstain. Add rotation to 384, choose the
  unique closest circular 705 angle, abstain on ties within 1e-10
  degrees or residual above **15 degrees**. Keep this #3139 separation
  scale fixed: a 281 m baseline can subtend about 15 degrees for a
  transverse source around 1 km away. This is a geometric heuristic,
  not a guaranteed bound or an error estimate. No range, depth, delay
  or test labels for scoring.
* Compare correct, wrong and withheld intact assignments, precision,
  coverage and false assignments after removal. Report paired losses,
  dates, singleton versus larger remaining rosters, pooled and
  equal-date rates. Ask whether intact correct coverage exceeds the
  removal acceptance rate both pooled and equally across dates, also
  after dropping each evaluation day in turn without refitting. A tie
  fails. This offline stress test cannot verify identity, physical
  paths, hearing or behavior. Publish aggregates only.
