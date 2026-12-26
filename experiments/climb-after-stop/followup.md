# T-2988 · Missing depth can hide an extra climb

2026-12-26 · @cheack with Codex · [#3309](https://github.com/DenisSergeevitch/whales2human/pull/3309) · [Plan committed before scoring](https://github.com/cheack/whales2human/blob/a8dc61c3f/experiments/climb-after-stop/followup-plan.md) · [Parent result](../../theories/failed/climb-after-stop.md) · [Movement and hunting guide](../../theories/current/listener-summary.md)

**The 18 m limit depends on which whales kept a depth measurement.** The parent fit gives +3.50 m of extra climb (95% interval −1.03 to +7.34) among tracks with follow-up. Of 321 opportunities after a level or rising neighbour's track ended, 98 lacked a later depth. Assigning those missing rows an extra 72 m above a constant-speed projection gives +19.385 m (7.69 to 26.79). Assigning 36 m gives +9.03 m (0.58 to 14.30), with the upper end below 18 m. The actual movements during the gaps are unknown.

## Which depths went missing?

| Neighbour's track at cue minute | Measured at follow-up | Missing | Total | Missing share |
| --- | ---: | ---: | ---: | ---: |
| Ends after holding depth or rising (A) | 223 | 98 | 321 | 30.5% |
| Ends after sinking (B) | 214 | 99 | 313 | 31.6% |
| All established neighbours still tracked | 1,574 | 424 | 1,998 | 21.2% |

The full roster holds 2,632 opportunities from 56 station-days in 39 encounters. The measured subset has 2,011 opportunities in 38 encounters. The extra encounter and two station-days come from restoring missing rows in the same input tables. The parent's descriptive loss count preceded the movement screen. Applying that screen removed two observed B rows and one observed reference row. Zero rows were removed by the later 300 m step limit.

The raw missing share was higher after both kinds of track loss. Inside recordings, controlling for prior depth, own climb, company size and mean company climb, the difference was −4.84 percentage points for A versus reference (−16.48 to +4.67) and −11.55 for B versus reference (−22.00 to −5.05). A minus B was +6.71 points (−0.50 to +16.45). The raw shares and adjusted comparisons answer different questions. The comparison between A and B leaves the cause of missing depth unresolved.

## How the climb limit moves

Values are the adjusted extra two-minute climb after A relative to opportunities where the neighbours remained tracked. Brackets give 95% encounter intervals conditional on the specified completion. The measured row uses the original complete cases. In the other rows every missing depth receives a constant-speed projection with the listed additions and the plan's surface and speed limits.

| Treatment of missing follow-up | All recordings | Without largest A encounter | Without later AMAR384 recordings |
| --- | ---: | ---: | ---: |
| Measured only | +3.50 [−1.03, +7.34] | +3.84 [−2.27, +8.83] | +1.87 [−3.06, +6.67] |
| Constant speed | −1.33 [−7.96, +2.53] | −2.23 [−10.46, +3.07] | −3.22 [−12.48, +0.32] |
| Extra 36 m after A | +9.03 [+0.58, +14.30] | +7.68 [−2.05, +15.32] | +6.62 [−4.66, +12.05] |
| Extra 72 m after A | +19.385 [+7.69, +26.79] | +17.60 [+4.79, +28.22] | +16.45 [+1.91, +24.80] |
| Extra 72 m after A and B | +18.80 [+7.33, +26.41] | +17.28 [+4.48, +28.05] | +15.87 [+1.34, +24.54] |

The 72 m scenarios cross the 18 m threshold at the point estimate in the full sample and at the upper interval endpoint in both subsets. In the equal-shift scenario, A minus B is −5.55 m (−19.36 to +1.22). A large A-versus-reference estimate can therefore coexist with an uncertain difference between the two kinds of track loss. The 72 m here is an extra minute-sized displacement applied to every missing row in the specified cue class. The calculation assigns no probability to that scenario and does not simulate the same process as the parent's planted-response design. The audit uses the same seed for each subset. The parent used different seeds in its subset intervals.

The original decision for measured tracks still holds. The full-roster exclusion cannot be carried over without a restriction on unmeasured movement. Shared dive timing, a shared prey patch, changes in acoustic coverage and broken tracks remain possible. Some focal whales could already have started climbing during the cue minute. The next decisive test needs synchronized, source-assigned audio and continuous depth from the focal animal through the gaps in click tracks, on independent encounters. Use movement before the cue and matched points of the same dive phase to account for climbs already underway and shared schedules.

## Replay and checks

From the repository root, run with Python 3.10 or newer (verified on 3.15.3) and no extra dependencies.

```sh
python3 -I experiments/climb-after-stop/followup.py
```

[Expected output](followup.txt) includes counts for all 39 encounters, separate fits for A and B, the difference A minus B, clipping counts and valid draws. The rebuilt observed roster agrees with the parent on all 2,011 case keys and depth changes. Counts before exclusions agree with its published coverage totals. A separate QR calculation verifies all six point-estimate coefficients in each fit. All 4,000 bootstrap draws per fit were defined. No manual case decisions were required.

The analysis uses the [S2576](../../SOURCES.md#s2576-adeon-minute-tables) derived minute and pair tables prepared by @abarsegov from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), recorded by the University of New Hampshire and JASCO Applied Sciences and stewarded by NOAA NCEI. The parent loader verifies all nine [pinned checksums](plan.md#inputs). The NCEI page names no licence. The audit used the published tables, code and aggregate counts. No new audio or source rows are included.
