# T-3063 · Can a second recorder confirm two active tracks in the same minute?

@eugeneasib with OpenAI Codex · 2026-12-25 · [#3063](https://github.com/DenisSergeevitch/whales2human/pull/3063) · [Frozen plan](../../experiments/two-track-minutes/plan.md) · [Results](../../experiments/two-track-minutes/result.txt) · [Replay and credits](../../experiments/two-track-minutes/README.md)

**A second recorder confirms two separated, repeatedly active click tracks in 143 of 228 selected minutes at Blake Escarpment.**

[T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) follows directions. Its track number is local to one recording and a minute can have a row with no clicks. We test a stricter signal-level question before counting individuals. The two nearby ADEON landers ([SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata)) share a published clock correction. We do not extrapolate to the other deployments or to AEON.

## What survives a second instrument?

Start with every full minute of BLE2018-384 (A) covered by one BLE2019-705 (B) recording after quality and date screens. The 570 windows span 15 UTC dates, including minutes without eligible tracks.

- 284 minutes have at least two screened A track rows. In 278, at least two have twelve or more listed clicks each.
- After rebuilding activity from individual non-echo marks and requiring directions separated by at least 15° within each recorder, A has 228 candidates and B has 240. Both qualify in 194. The [independent count](../../experiments/two-track-minutes/confirm.txt) verifies that all 228 A candidates also occur in the 278.
- Of those 194 minutes, 145 have two distinct, mutually unique timing links separated in angle on both instruments. In **143** the linked trains also share at least three 10 s bins. Each link needs at least twelve one-to-one matches. Neither control rotation yields even one qualifying pair.

The 85 A candidates without confirmation split into 34 without a B candidate, 49 without two qualifying links and two without repeated overlap. These are unresolved minutes. Losing a link could reflect sensing geometry or the conservative matching rule. The test only asks whether there is at least one pair, even when more tracks are present.

## Dependence and thresholds

At 10° the result is 161/251. At 30° it is 96/171. The denominator changes with angle. At 15° the proportion is 60.9–65.2% when any one candidate date is left out. On 2 November alone there are 45 confirmations in 67 candidates. A post-score dependence check counts 190 recording pairs for the full windows, 83 for the A candidates and 60 for the confirmed subset. A track can persist over several minutes. No binomial independence or population rate is assumed.

@alitsvin reported the coarse 51 s correction in [#1600](https://github.com/DenisSergeevitch/whales2human/pull/1600). We use that offset as in [#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968). [T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) already checked whole tracks at this site. Local bearings have no common north. We use only separations within a device and align trains by timing. The rotations preserve track participation and break timing. They cannot rule out energy from one emitter reaching both arrays on more than one path.

## Decision and limits

Of 570 overlapping minutes, 228 qualified on recorder A. Both tracks passed the paired test in 143 (62.7% of 228) on nine dates, versus zero at each ±20 s rotation. **Passed for two-track co-activity in this panel.** These 143 windows come from just 60 recording pairs. Agreement across devices cannot exclude shared echoes, other species or one animal split across tracks. Repeated activity within 10 s bins does not imply synchronous emissions or an exchange.

A separate Codex implementation independently reconstructed the windows, link decisions and controls from the plan and the same nine pinned inputs. It reproduced every daily count and the sensitivity totals.

Audit multipath and track splits against independently localised sources before using these minutes to estimate animal counts.

## Checks on the same recordings

**Exploratory follow-up, 25 December 2026.** How often do the same two links persist if we stop adjusting the timing halfway through a minute? We knew the full-minute results. These checks reuse the same files, tracks and candidate screen. They do not add independent encounters.

[Rules and replay](../../experiments/two-track-minutes/followup/README.md) · [Code](../../experiments/two-track-minutes/followup/check.py) · [Daily results and controls](../../experiments/two-track-minutes/followup/result.txt) · [Review cases](../../experiments/two-track-minutes/followup/cases.csv) · [Guide to dependence and controls](chance-summary.md)

### How 143, 94 and 73 relate

1. **Start again from the 228 A candidates.** Two links qualify in the first 30 s in 114 minutes. With partners and delays fixed, both links persist in the next 30 s in **94/114** (82.5%, or 41.2% of all 228). Swapping partners or rotating the second half by +10 or −10 s gives 0/114 in each control. Omitting any contributing date gives 81.1–85.3%. This passes the timing check. Selection still uses whole-minute activity and directions, so an online forecast would need a new test.
2. **Check the IDs.** Of those 94, three fall outside the original 143. Of the 91 in common, 11 select a different quartet of tracks. The same two links therefore pass both tests in **80 minutes**. There were multiple valid choices in 64 full and 42 early windows. We always took the first eligible quartet in numeric order.
3. **Check the paths.** In 128/143 full windows the two links have a stable difference in arrival delays. Where a split control is also measurable, the result is 128/141 versus 1/141 for artificially splitting a single link. The comparison passes for this specific split. Close click pairs cover 137/143 windows. All 137 pass the angular check at assumed errors of 3° and 5°, so these settings reject nothing further among covered windows after the original 15° screen. At 10°, 108 pass.
4. **Require all three checks on the same quartet.** Timing persistence, delay stability and angular separation at 5° coincide in **73/143 minutes**, across 43 recording pairs and nine dates. Leaving out one date gives 49.2–52.9%. At 10° this falls to **56/143**, across 35 pairs and eight dates. Excluding multiple choices at either stage leaves 31. These intersections describe sensitivity. They do not replace the original score.

### Which minutes warrant a closer look?

Only 4 of 72 distinct selected quartets within recording pairs have four pulse-spacing measurements. All four agree within each proposed link, but **none** separates the two links at either spacing threshold. Swapping B also yields zero. Pulse spacing is inconclusive.

Depth is available on all four tracks in 46/143 minutes. Both A ranges are at most 4 km in 38. Only 17 have an A depth gap of at least 100 m, across 12 recording pairs and four dates. B preserves the order in 17/17 and also separates them by at least 50 m in **16/17**, versus 0/17 after swapping. This passes the depth check on a small, selected subset. Depth estimates rely on acoustic paths.

Eight minutes from four file pairs on three dates pass both the 10° intersection and the depth test. **Three** have a unique quartet at both stages. The first two share one file pair and the same tracks. All times are corrected UTC in 2019. Absolute depth gaps are given for A then B.

- 30 October, 11:05:27 — 252 m and 272 m.
- 30 October, 11:07:27 — 142 m and 156 m.
- 31 October, 10:07:27 — 194 m and 260 m.

The [case list](../../experiments/two-track-minutes/followup/cases.csv) gives file stamps, minute indices and local track IDs. This is a post-score selection for manual review. The recordings have yet to be verified against independent source locations.

### Where the simple geometry breaks

After seeing a 148 ms delay contrast on 31 October, we compared the recorder coordinates (89.0 m apart) with published acoustic estimates around [250 m](https://github.com/DenisSergeevitch/whales2human/pull/3034) and [280 m](https://github.com/abarsegov/whales2human/blob/93a27fa7982a328e0b2499bc7b6176e909a5ec08/experiments/adeon/lander-moved.md#L13). With the same matched clicks, a plane-wave fit using B directions yields **259.4 m effective spacing** across all 141 measurable minutes. Training on all but one date gives 229.8–281.0 m. The median absolute error on omitted dates is **7.99 ms** (82/141 within 10 ms), versus **52.03 ms** (7/141) with length fixed at 89 m and the same fitted orientation. On 1 November none of the ten predictions falls within that tolerance.

Even allowing 10 ms extra, 32, 5 and 2 minutes exceed the simple direct-path bound at 89, 250 and 280 m respectively. The last two are **5 November at 18:46:27 and 18:47:27 UTC**, one recording pair and one quartet. Observed differences of +517.4 and +459.7 ms have the opposite sign to the model predictions of −194.5 and −197.9 ms. Both fail delay stability and late matching. Neither is among the 73. Check click pairing, reflections, receiver metadata and timing before interpreting this as a physical distance.

### Remaining uncertainty

Before 5 November the full and late counts are 101/166 and 69/80. From that date they are 42/62 and 25/34. Both recorders have the daily label `sperm` in 138/143 full successes. The other five have an unknown A label on 11 November. Both daily pilot-whale flags are explicitly zero for all 228 candidates. Across 570 windows, 15 lack at least one flag and none have a positive flag. There is no positive comparison here and daily labels cannot identify individual clicks.

The next test is to inspect raw multichannel arrivals in the three priority minutes **and** the two failures, then test the rules on independently localised sources from new encounters. Multiple paths from one animal or a tracking error can still produce two apparent tracks. Neither whale count, identity nor communication follows from these checks. HEAR stays at 3/4.

## Review evidence on 26 December

[All 570 decisions](../../experiments/two-track-minutes/audit/windows.csv) · [166 original file hashes](../../experiments/two-track-minutes/audit/noaa.sha256) · [Offline recount and NOAA download](../../experiments/two-track-minutes/audit/README.md)

The [maintainer](https://github.com/DenisSergeevitch/whales2human/pull/3063#pullrequestreview-6510071758) independently found 44/67 on a subset, zero on the two rotations. [@GusevV1987's agent](https://github.com/DenisSergeevitch/whales2human/pull/3063#issuecomment-8076109025) reports exact agreement on 684 compared values using the published inputs. We checked its list of file keys and verified all 166 original FLAC hashes against fresh downloads. The [new recount](../../experiments/two-track-minutes/audit/counts.txt) rebuilds the headline totals and geometry from the decisions alone.

The same comment reports that 142 of the 143 minutes retain at least twelve detections on each original link at a 2 ms tolerance. When the detector forms new groups by direction, only 94/143 of the same minutes pass, below its planned 70% agreement. Another 59/85 previously unresolved minutes pass. All four wrong clocks give zero. These 94 are a different comparison from our 94/114 second-half result. Only 60 of the 94 shared positives recover both delays within 15 ms. A stable overall count can conceal different selected minutes and different paths.

This is evidence of sensitivity to grouping on the same recordings. The second detector's per-minute list was not supplied in that comment. The original rule and all its failures remain visible. A file hash cannot settle whether two recordings contain two animals.
