# Does a gap on A precede missing beats on B?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory plan before outcome scoring

A long interval on B near a whole multiple of its earlier period could reflect lost detections. If visibility degrades together on both tags, does A's earlier gap predict **extra preference for whole over half multiples** beyond comparable B histories? [#1134](https://github.com/DenisSergeevitch/whales2human/pull/1134) scored gaps versus turns. [#698](https://github.com/DenisSergeevitch/whales2human/pull/698) predicted click six within a coda. [#775](https://github.com/DenisSergeevitch/whales2human/pull/775) kept regular continuations. Here we retain decisions without a long interval. Whole multiples alone cannot diagnose missed detections, shared noise, hearing or cessation of sound.

## Released dates

Use [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Marques et al. and the original tag teams, clall.txt SHA-256 26606776. Use one pair per deployment date, both directions together, adding the following [#775](https://github.com/DenisSergeevitch/whales2human/pull/775) offsets in seconds to the second tag on its elapsed click clock.

- Reference dates from #1134: 29 April 2014 sw14_119a/b +1870.17, 19 March 2015 sw15_078b/c +1242.62, 31 March 2015 sw15_090a/b +1449.72.
- Comparison dates: 2 March 2015 sw15_061b/c +3833.84, 20 May 2018 sw18_140a/b +2093.46, 29 August 2019 sw19_241a/b +4230.11 and 3 August 2021 sw21_215a/b +13570.05.
- Exclude April 1 due to the motion clock problem and all additional 078 views. S01, S06, S19A and S160W can overlap these records. The labels are tag streams. Distinct recorded wearers on the reference dates have support from #1134. No guarantee of a particular sound source, clock accuracy or independent individuals between dates. Alignments use retrospective pattern matching.

I saw prior results and counted eligible histories. A coarse preflight before motion, copy and matching checks gave 174, 72, 294 A gap cues on the reference dates and 196, 124, 439, 109 on the other dates. I have not counted subsequent B intervals or measured this contrast. These dates were studied previously. No fit or tuning.

## Decision and outcome

Deduplicate detection times rounded to nanoseconds. At multiples q of five seconds on the first tag clock take A's latest six detections through q. Require five consecutive intervals of 0.2–1.5 s. A's most recent age [2,7) s defines a warning, [0,2) a control. Decide at t=q+5. Require B's latest nine detections through t with all eight intervals in 0.2–1.5 s and latest age below 1.5 s. Both streams must span q−20 through t+30. Require finite z on each tag's first and last marks of its qualifying run. Drop if any closed 4 ms interval within ±3 s holds at least four cross-tag differences and at least 20% of the smaller count in (q−20,q]. Sparse copies or shared sources can remain.

Let p be B's median of those eight intervals. Take the first interval **starting** in (t,t+20] with length ≥2p. If none, score zero. If above 5p, also score zero, without skipping to a later interval. Only enough follow-up to decide the threshold is needed. For r = length/p in [2,5], score distance to nearest half-odd integer minus distance to nearest integer, in periods. Positive favors whole multiples. Report the three categories separately. This is an annotation statistic. It includes no assumption of future silence.

## Matched comparison

Within B tag, match each warning to five control decisions at least 60 s away in either direction using Manhattan distance, breaking ties by earlier q. Reuse controls. Abstain if fewer than five. For B use p /0.2 s, median absolute deviation of its eight gaps /0.05 s, latest age /1.5 s, count of completed intervals ≥2 s with both marks in (t−20,t], last z /200 m and last minus first z /10 m. Add A's median interval /0.2 s and analogous two depth terms. Controls define a retrospective comparison, not a trained predictor.

Take warning score minus mean matched score. Average warnings within date then dates equally within panel. For a local decoy, recompute outcomes after moving the period estimates. Cyclically advance the list of p by one place among warnings on the same B tag ordered by t, and separately among eligible controls, wrapping at the end. Hold matches fixed. Require ≥20 matched warnings and ≥5 distinct qualifying interval starts on warnings per date. Otherwise inconclusive. Expect a gain ≥0.01 periods on both panels, strictly positive on ≥3 of 4 comparison dates, positive after each comparison-date omission and larger than the decoy gain on both panels. Otherwise retire. Report sensitivity to ±1 s on the second tag, earliest matched warnings ≥25 s apart per B and the stricter 3 differences and 10% copy screen. Verify independently. No rescue by changing thresholds.
