# T-1103 · Is the other caller ahead?

[Plan before measuring](https://github.com/AlexVolkov31/whales2human/blob/61e123791ddfaa0b4ee622c7d8d0ef5194c828d6/experiments/partner-bearing-plan.md) · [Script](../../experiments/partner_bearing.py) · [Replay](../../experiments/README.md#t-1103) · [#1103](https://github.com/DenisSergeevitch/whales2human/pull/1103) · @AlexVolkov31 with OpenAI Codex

**An overlapping pair can travel in nearly the same direction.** In the one reconstructable exchange, B was ahead of A but A was almost directly behind B. A rule requiring both estimated courses to point into the other whale's half-plane fails here. We could not score who was addressed.

## What is new

[Schulz 2007, S272S](../../SOURCES.md#s272s-duet-transitions) already describes the likely 2.95 ms source overlapping with two different partners 33 seconds apart. [#162](../../experiments/lead-runs/search.md), [#249](https://github.com/DenisSergeevitch/whales2human/pull/249) and [#272](duet-history.md) screened Table 8.2. We use new measurements of the **angle to the other caller** from Figures 8.3, 9.4 and 9.6, plus a coverage audit of Table 8.1. No timing scores from Table 8.2 or Dominica role data. [#111](https://github.com/DenisSergeevitch/whales2human/pull/111) and [#1050](https://github.com/DenisSergeevitch/whales2human/pull/1050) tested next-role prediction.

The figures and table describe the same sessions. Times, IPI values and captions were seen before the plan. No training, reserved recordings or new field replication. Treat four hydrophones as one array and all views of a day as one observation.

| Sargasso Sea, UTC | Views and use | First to last listed coda | Exclusions |
| --- | --- | --- | --- |
| 14 May 2004, 051403 | Table 8.1 and Figs. 8.3–4, 9.4–6, R1–R4 | 23:27:19–23:28:05 in table, track through 23:28:12 | First pair for geometry only. Second pair unresolved. |
| 17 June 2004, 061703 | Table 8.1, R1–R4 | 13:10:48–58 | Coverage only, no matched course pair |

## Why no addressee score?

At the last click of A we wanted to compare the first new start by either of two possible partners within five seconds with the most recent caller. First give the data a generous screen. Treat pulse intervals differing by more than 0.05 ms as provisionally distinguishable, following the source's within-session tolerance. For each marked coda, require two earlier marks in the preceding 60 seconds with **all three** intervals mutually separated. Count each coda once, in the first applicable exclusion column.

| Session | Localized codas | No IPI | Fewer than two alternatives | Same second as another coda | Last mark without follow-up | Scorable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 051403 | 14 | 3 | 7 | 3 | 1 | 0 |
| 061703 | 8 | 1 | 4 | 3 | 0 | 0 |

The six tied marks are one at 23:27:52, both at 23:27:55, one at 13:10:53 and both at 13:10:58. The remaining mark is 23:28:05. Reversing the within-second order cannot give verified onsets. The 44.1 kHz recording rate does not recover timing lost in the printed table. No bounded last-click or arrival time at a listener, continuous call coverage, raw paths to check echoes, movement history of both alternatives or reliable evidence of who was listening. A missing mark cannot establish silence. Accuracy for both forecasts is **undefined**.

## One spatial test

At 23:27:19 the two sound sources are about 275 m apart. Using the horizontal line from each source to the other as zero, directly behind is 180°. The author estimated courses from successive localizations over 53 s for A and 29 s for B. Both estimates include future positions. They cannot forecast the next caller.

| Estimated offset | A toward B | B toward A |
| --- | ---: | ---: |
| Best fit | 12.3° | 173.8° |
| All fits within 5° per printed angle | 8.0–16.8° | 170.0–177.7° |
| Also vary partner bearing | 0–33.5° | 153.3–180° |
| Also allow 15° extra course error | 0–48.5° | 138.3–180° |

The mutual 45° and 90° requirements both fail because of B. A alone clears 90°, with 45° unresolved in the widest check. These are sensitivity ranges, not confidence limits. Position errors may be correlated and an individual could turn within a track. At 23:27:52 the two centres nearly coincide on Fig. 8.4. The 28.6 m stress radius overwhelms the separation and there is no comparable second partner course. Abstain. No inference about turning to a new partner.

## Read-offs and independent checks

- On printed p. 164 use **separate** x and y scales. Read A and B from the centres of the error bars in Fig. 8.3 and R1–R4 from the squares. Rounded local metres are in the script. Match the 2.47 ms estimate for B to the 2.49 ms track by time, location and the author's tolerance. Similar pulse intervals need not identify a unique whale.
- On pp. 183 and 185 read the unsigned angles by R label. Fit one planar course per whale, minimizing squared angular residuals on a 0.1° grid. Courses relative to plot +x are 7.3° and 1.2°. Largest residuals are 0.70° and 1.17°. Omitting each receiver gives 7.1–7.5° and 0.8–1.6°. To stress the line of sight, move each end by twice its reported localization RMS plus 5 m. The maximum angular change is arcsin(79/275), about 16.7°. This varies the bearing separately from course error.
- Independent arithmetic by the same agent used a second PDF parser and explicit prior triples, reproducing every exclusion. Fitting the cosines to unit receiver vectors with unrounded plot coordinates gave 12.3° and 174.4°. Direct arrow slopes corrected for axis scales gave about 10° and 176°. These checks share the original tracks.
- Post hoc geometric check independent of the fit. A lies inside the four-receiver polygon. All four receivers are at least 163° off B's estimated forward course. A convex rear sector covering those four receivers also contains A.

**Limit.** Either whale might be the initiator. Heading, head orientation, hearing and intended recipient are distinct. A parallel pass or shared travel also fits. A decisive test needs simultaneous source-resolved audio and tracks of A, B and C, with clock and path bounds, known coverage and repeated partner changes. Freeze the choice before a reply starts and compare with each candidate's previous activity and distance.
