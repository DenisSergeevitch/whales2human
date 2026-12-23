# Plan. Does a foraging sperm whale react to the clicks of a neighbour it can hear?

Written on 2026-12-21, before any file of the seven 2019-2020 deployments below was opened.
Owner @abarsegov, with a Claude Code agent. Track ID to follow the pull request number.

## Question

Whale A and whale B click at the same time during foraging dives. A click of A reaches B at a time we can compute,
because both whales are located. **Does that click, A's pace, or A's pause change what B does next,
beyond B's own previous clicks?** Every recipient test so far in this project used a few pairs of tagged
whales or annotated codas. Here the recipients are wild, untagged and numerous.

## Recordings

[ADEON](https://doi.org/10.25921/0ysj-0c90) seafloor landers off the south-eastern United States, four synchronous
hydrophones, 16 kHz. No pull request has used them (wrong, see the second change after the freeze). Development data are the 2018-2019 deployment
BLE AMAR384 only. The test uses the 2019-2020 deployments BLE AMAR705, SAV AMAR679, WIL AMAR532, HAT AMAR378,
CHB AMAR706, JAX AMAR495 and VAC AMAR510 (October 2019 on), other seasons of the same seafloor sites. Only their file names and
sizes have been listed.

## Method, fixed in this commit

- [`lander.py`](lander.py) detects clicks, calibrates the array on the recording itself, finds the vertical, and
  builds one click train per whale with range and depth from the direct path and its surface echo.
- [`scan.py`](scan.py) selects hours by the number of clicks in the first 45 s of one file, then processes every file of
  those hours. Selection never looks at timing between whales.
- [`neighbours.py`](neighbours.py) takes ordered pairs at least 5 degrees apart as seen from the lander. It drops pairs
  in which 25% of one whale's clicks repeat the other's at a constant lag. They are two echo paths of one whale.
- The null shifts one whale's record against the other's within the same file. It keeps both rhythms, the hour, the group and the noise.

| Test | Recipient's behaviour | What counts as no reaction |
| --- | --- | --- |
| 1 | Next interval, in % of the forecast from its own last three, by time since A's click **reached B** (10 bins, 0 to 0.5 s) | every bin's 95% interval inside ±1% |
| 1b | Same errors against the phase of A's clicks, for any constant delay, no positions used | power within 3 null sd |
| 2 | Correlation of slow changes of pace (2 s steps, 2 min trend removed) | 95% interval inside ±0.05 |
| 3 | Pauses of 4 to 60 s starting within 10 s after A's pause starts, observed / expected, resampled by station-day | 95% interval inside 0.80 to 1.25 |
| 4 | Metres gained in 60 s towards the spot where A paused, 400 to 1,000 m away | difference from null, 95% interval inside ±25 m |

## Decision

- **Independence held** if all five rows are met.
- **A reaction was found** if test 1 has chi-square p < 0.001 in the heard frame with a bin beyond 0.5%, or any other test lies
  more than 4 null sd (test 3: 95% interval excludes 1 and ratio beyond 1.1) from no relation. It then needs its own follow-up.
- Anything else is **no verdict** for that row.
- The run is valid only with at least 50,000 forecasts on 15 station-days, and only if `--inject` moves every test
  out of its band: +3% on the next interval within 0.15 s of the arrival, a pace coupling of 0.1, a copy of 5% of A's pauses, 20 m of approach.
  Test 1b is weaker. It moved by 2.7 sd in development, so its failure to respond is reported and does not void the run.
- A deployment enters if at least 90% of loud clicks lie on the calibration ellipsoid, the median echo-delay error is below 40 ms, and it has
  at least one eligible pair. All that enter are pooled. Each is also reported alone.

## Already seen (exploratory)

BLE AMAR384 gave 185,890 forecasts from 2,456 pairs on 38 days. Largest bin +0.25% (sd 0.11). Test 1b 1.155 against 1.151 (sd 0.023).
Pace r = -0.008 (sd 0.0065). Pauses 708 against 688.3, ratio 1.029 (0.991 to 1.081). Approach -2.0 m against -2.3 m (sd 5.0).

Three positive leads on the same data were artefacts. They shaped the method:

1. Six whales falling silent together, and later whales "starting to click at 94 m with a clicking neighbour and at
   143 m without" (n = 137, p = 0.0007). A 20 dB noise step at 340 to 416 s of many files masks every whale at once.
   Only 20 of the 137 starts had a truly quiet minute before them, and the difference was gone.
2. Whales locked to a neighbour's phase (10 null sd in test 1b). All of it came from 52 pairs that were two echo paths of one whale.
3. An interval that grows with depth. It was the delay of the surface echo.

## Limits known in advance

Tests cover usual clicks of foraging whales over seconds to a minute. They say nothing about codas, about surface behaviour, or
about minutes to hours. Whales closer than about 3 to 5 degrees are not separated, so the closest pairs are under-represented. Range errors blur test 1 by tens of
milliseconds, which is why test 1b does not use positions. A null result bounds an average response. A rare or individual one could remain.

## Changes after the freeze

- 2026-12-21, before any test recording gave a click table. The 45 s screen assumed 540 s files. The first file of the hour lasts 297 s in
  BLE AMAR705, so the request was cut short and 9,607 of 9,617 hours failed to decode. `load()` now reads the length from the file header.
  No threshold, selection rule or test changed.
- 2026-12-21, still before any test deployment gave a click table or a score. The recordings are not untouched by the project.
  [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060) by @rskvazh, published hours earlier, scored 26 ADEON files of nine minutes. It asked
  whether a listener's direction bends after a neighbour accelerates or pauses, and found no reliable bend. Of those files 15 belong to this
  test (seven of BLE AMAR705, eight of SAV AMAR679). A later reanalysis of the same files found no gain in forecasting the listener's click count.
  I learned of both after freezing this plan. No rule here came from them. The pooled result will also be reported without these 15 files,
  and #1060 has priority for the first recipient test on ADEON.
- 2026-12-21, before any test score. `detect()` crashed on 11 of 1,784 files of BLE AMAR705 whose last click lay within 4.5 ms of the end. The bound at the
  end of the file is now correct. Files that did not crash give the same clicks as before.
- 2026-12-21, **after I had seen the result of BLE AMAR705 alone**, before pooling and before any other test deployment was scored. The old and the
  new lander of a site recorded side by side for days: until 2019-11-16 at BLE, 10-26 at SAV, 10-24 at WIL, 10-23 at HAT. Those test dates hold whales already in the
  development data, so they are not independent. They are now dropped (`START` in [`neighbours.py`](neighbours.py)). The heaviest date of BLE AMAR705,
  2019-10-31, was one of them. The earlier result, with these dates, is kept in the report.

## Outcome, 2026-12-22

| Deployment | On the ellipsoid | Echo-delay error | Enters |
| --- | --- | --- | --- |
| BLE AMAR705 | 98.9% | 19 ms | yes |
| SAV AMAR679 | 98.0% | 28 ms | yes |
| WIL AMAR532 | 94.9% | 17 ms | yes |
| CHB AMAR706 | 96.3% | 7 ms, from three files | yes by the letter. Two estimates of the vertical disagree by 90 degrees, which the rule does not check |
| VAC AMAR510 | 83.4% | 12 ms | no |
| HAT AMAR378 | 71.8% | none | no |
| JAX AMAR495 | 92.9% | none, no whale with 100 surface echoes | no |

[Results and the fault in the plan](../../theories/failed/neighbour-clicks.md).

## Faults found after scoring, 2026-12-22

- **The run is inconclusive.** Its validity rule asks that every planted effect leave its band. The approach did not (20 m planted, band 25 m). We should not have called the run "scored as planned".
- **The planted effects were too kind.** `--inject` adds them to finished scores and assumes exact positions. Planted in the click times and tracks, with 15% range error ([`neighbours_checks.py`](neighbours_checks.py)), +3% on the next interval gives 0.4% and stays inside its band too.
- **Test 3 did not slide records.** It assumed a constant pause rate. With one record slid by 15 to 120 s: 418 against 434, ratio 0.96 (0.87 to 1.03).
- **Three planted effects stay inside their bands, not two.** The copy of 5% of pauses gives 1.05 to 1.24, inside 0.80 to 1.25.
- **Which landers were development data.** The note of 2026-12-21 on dropped dates speaks of development data at BLE, SAV and WIL. For this test only BLE AMAR384 was. We read SAV AMAR509 and WIL AMAR504 (2018-2019) one minute after freezing this plan, to develop the shared course, side by side and shared depth.
  No score of this test was ever computed on them. We dropped the overlapping dates at SAV and WIL all the same, because their whales had been seen in that work.
- The plan counted 15 files of #1060 among the test recordings. Only three are among the 183 recordings with pairs.
