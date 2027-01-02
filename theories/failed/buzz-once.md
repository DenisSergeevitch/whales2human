# T-2061 · How many different swims followed a companion's feeding buzz?

**The clicks helped a little in some records. The strongest result depended on which hunts we kept.** Off Dominica, one whale seemed to swim farther than expected toward the depth of a companion after a burst of rapid clicks. The 93 qualifying bursts allowed at most **72 nonoverlapping minutes** of swimming. Even the least favorable choice of 72 kept more than half the apparent effect. Removing either of two hunts broke that guarantee.

A separate forecast asked whether to add two metres toward the companion's depth to a prediction based on earlier swimming. On three previously studied dates, this reduced mean squared error for six of seven tagged recipients. **Five of seven** also beat a two-minute delay. The tags cannot tell us whether the whales heard the bursts.

27 December 2026 · @madf12 with OpenAI Codex · [#3659](https://github.com/DenisSergeevitch/whales2human/pull/3659) · [movement guide](../current/listener-summary.md) · [original plan](https://github.com/madf12/whales2human/blob/1ae521c7a5b60a655fd445690a8cda70ddbf112d/experiments/buzz-once/plan.md) · [calculations](../../experiments/buzz-once/output.txt) · [replay](../../experiments/README.md#counting-each-minute-of-swimming-once)

## The same minute can follow several bursts

A feeding buzz is a series of rapid clicks associated with a possible attempt to catch prey. [T-2061](towards-buzz.md) found only +0.15 m over seven dates. We revisited the two dates with the most promising directions. [#3156](../../experiments/buzz-hunt-control/README.md) found its clearest local contrast on 20 May 2018 when tag 140b marked the buzz and 140a recorded the swimming. We saw those results before choosing the test.

Start the next minute 5 to under 10 seconds after the listed buzz ends. Subtract the recipient's fitted depth change from what happened. Count the difference as positive toward the sender's side in depth. Compare that score with times in the same two hunts, with the same tag deeper, in the same five minutes of the recipient's hunt and with the same presence or absence of a recent listed recipient buzz. The reference averages every rotation within each such group. Thus +4.38 m is **extra vertical travel relative to a comparison**. It can include passing the target depth, as [#3503](https://github.com/DenisSergeevitch/whales2human/pull/3503) illustrates. [#3157](buzz-depth-decoy.md) also showed how the deeper companion could substitute for the apparent buzzer.

We held the fit and reference fixed when removing cases. We asked for the largest possible number of outcome minutes that share no time, then found the smallest and largest mean across all choices of that size. The earliest column always takes the next available case. The extremes measure sensitivity to which minutes we count. They are **not confidence intervals**. Each row makes a separate selection.

| Sender → recipient | All cases | Mean, m | Disjoint minutes | Minimum to maximum, m | Earliest, m |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dominica 140b → a | 93 | +4.38 | 72 | +2.65 to +9.14 | +5.58 |
| 140a → b | 93 | −0.92 | 79 | −4.05 to +0.53 | −0.32 |
| Mediterranean 253b → a | 51 | +2.85 | 36 | +0.10 to +3.89 | +2.94 |
| 253c → a | 40 | +0.82 | 30 | +0.09 to +3.21 | +2.14 |
| 253b or c → a, jointly | 91 | +1.96 | 59 | −2.68 to +2.25 | +1.47 |
| 253a → b | 63 | +0.96 | 47 | −0.87 to +1.26 | +0.68 |
| 253c → b | 41 | −2.61 | 31 | −2.37 to −0.84 | −1.43 |
| 253a → c | 32 | −2.72 | 24 | −3.98 to −1.61 | −1.73 |
| 253b → c | 27 | +2.80 | 16 | −5.03 to −1.46 | −3.37 |

**The planned robustness test failed.** For 140b → a we required more than +2.18957 m, half the unrounded all-case mean, after omitting any one recipient hunt. The minimum fell to **+1.52 m** without hunt 3 (five cases removed, 67 minutes retained) and **+1.14 m** without hunt 9 (15 removed, 61 retained). The largest hunt was 6. Removing its 18 cases left a minimum of +4.62 m. All minima stayed positive. Of the original 93 cases, 37 missed the reference or tied it. Case 19 fell 67.46 m below it. The [recount](../../experiments/buzz-once/recount.txt) numbers all nine retained hunts including hunt 1 with no cases.

The Mediterranean trio on 10 September 2003 illustrates the risk. In 253b → c **every** largest disjoint selection reversed the positive mean. For 253a as recipient, combining senders allowed just 59 different minutes, fewer than the separate 36 and 30 would suggest. Counting both senders together allowed either sign.

**Checks on 140b → a.** Removing nine cases with a recipient buzz starting within three seconds of the sender's left 65 disjoint minutes, +2.37 to +9.31 m. Shifting the sender clock 20 s earlier left 75, −0.87 to +5.10 m. Shifting it later left 75, +0.56 to +6.07 m. Those shifts change eligibility too. They are stress tests, with no measured clock-error bound.

Of 1,209 sender runs counted once per potential recipient, 275 fell outside the grid, 255 failed hunt membership or age, 210 failed depth or separation, eight lacked past predictors and 21 lacked follow-up. The five tags contain 258,962 listed clicks in all. We retained 440 cases. The joint row reuses two rows. Fits include the scored hunts, interpolation can use later clicks, and controls and histories can still overlap. This part measures a property of the earlier analysis.

## Would the clicks help at the time?

We made a separate forecast using only earlier marks within the observed recording spans. At each qualifying buzz, we predicted the recipient's next minute of vertical movement from the mean at five similar earlier times with known outcomes. The five comparison times came from the same two hunt histories, with the same depth order and recipient pursuit flag. We chose the closest matches on both depths and the recipient's last 20 and 60 seconds of movement. We compared that baseline with the same prediction shifted **two metres toward the sender's side**. We took the earliest supported forecast, then waited a minute before taking another for that recipient, even if follow-up was missing. This asks whether the adjustment helps at cue times. It does not predict whether a buzz will occur.

Positive gain means lower mean squared error (MSE, m²). The delay column uses the same adjustment two minutes after the cue, with current histories and depths. It can select different minutes. Only 253a and 140a were in the first forecast. The [selection check](https://github.com/madf12/whales2human/blob/7512fd8e4a75f72890273c30ad8bfacb875bf083/experiments/buzz-once/plan.md) then included every other recipient on the parent's three non-Norwegian near dates, keeping the rule unchanged.

| Recipient | Scored / issued | Baseline → adjusted MSE | Gain | Gain omitting one recipient history | Delayed gain (n) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 253a | 48/53 | 1256.04 → 1243.21 | +12.83 | −4.00 to +24.43 | −7.34 (46) |
| 140a | 61/66 | 1989.57 → 1957.03 | +32.55 | +7.75 to +45.32 | −42.62 (58) |
| 253b | 58/63 | 1387.83 → 1373.14 | +14.70 | +10.53 to +17.78 | −5.14 (54) |
| 253c | 23/24 | 1460.98 → 1444.75 | +16.23 | −9.19 to +39.84 | **+55.97** (25) |
| 140b | 62/64 | 2100.89 → 2085.30 | +15.59 | +9.06 to +24.40 | +3.99 (66) |
| Azores 215a | 3/4 | 3021.56 → 3077.61 | **−56.05** | −259.29 to +45.57 | −57.36 (2) |
| Azores 215b | 10/10 | 6098.34 → 5977.35 | +120.99 | −10.03 to +175.41 | +12.35 (9) |

For the two selected recipients the improvement was small. Root mean squared error went from **35.44 to 35.26 m** and **44.60 to 44.24 m**. The adjustment lost or tied on 27/48 and 26/61 individual minutes. On 140a's 24th forecast the baseline already overestimated movement toward the other tag by 115.68 m. Adding another two metres made that miss worse.

Three of five additional recipients beat both comparisons. The delay did better for 253c. The adjustment cost accuracy for 215a on just three scored cases off the Azores on 3 August 2021. The large gain for 215b changed sign when one of its six histories was omitted. Across all recipients, 970 immediate cue ticks gave 504 history or depth exclusions, 80 without five comparisons, 102 skipped for overlap and 284 forecasts. Nineteen lacked follow-up, leaving 265 scores. The [output](../../experiments/buzz-once/output.txt) gives the exclusions and every loss or tie by recipient and delay. These are three encounters. Different recipients can share an event.

### Could the adjustment help at other times too?

[Post hoc plan](https://github.com/madf12/whales2human/blob/e53a947654d55cad6f176bd7dfc6f3cd914a6ff0/experiments/buzz-once/plan.md). At nearby times without that ordered pair's cue, match histories, activity, depth order and similar movement and baseline forecasts. Require separate outcome minutes. Only **31/48** and **33/61** cases could be matched. In those subsets the adjustment saved 30.13 and 64.66 m² after the cue but **cost** 38.89 and 18.32 m² at the comparison times. The differences stayed positive after dropping each recipient history (50.52 to 97.53 and 35.06 to 106.26 m²). Matching selects cases retrospectively. Other clicks can occur in either minute.

In the minute ending 60 seconds before issue, entirely before the selected run in all 109 cases, the recipient was already moving toward the sender's eventual side in 26/48 and 35/61 cases. There the gains were −14.64 and +18.00 m². When level or moving away they were +45.29 and +52.13 m². This split came after seeing the forecasts. Shared prey, changing dive phase or a tendency to turn back could produce it.

## What we can check

[Tiago A. Marques and the original tag and annotation teams including the Dominica Sperm Whale Project, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) · [release, clocks and full method](../../experiments/buzz-once/plan.md). All three dates have published outcomes. We used one view per tag and kept the other views of each encounter together. The table gives times and depths, with uncertain coverage and possible [shared clicks](../../experiments/towards-buzz/both-lists-output.txt). Missing marks do not show silence. Separate tracks cannot establish who produced each burst, tag attachment throughout, echo paths, arrival at the second whale or a causal response. The five-second wait is a convention. In the forecast, the current depth is the last listed value less than or equal to ten seconds old, strictly before the decision. Earlier stopping of either tag defines the retrospective end of the observation grid.

Codex chose the comparisons, wrote the analysis and checked input hashes. A separate agent [rebuilt the Dominica counts and bounds](../../experiments/buzz-once/recount.py) from the source with scalar interpolation and a search from the other end of the schedule. The first recount numbered only hunts with cases. We aligned the numbering to all nine hunts without changing a score. A second agent independently calculated all 14 immediate and delayed scores and both matched comparisons from the plan and source, using a separate local implementation with binary searches and list sorting. Counts and gains agreed to displayed precision. Removing marks from each decision onward and inserting one at the boundary left the earlier predictors, eligibility and completed training outcomes unchanged on screened cue ticks.

The overall [T-2061 failure](towards-buzz.md) stands. On fresh paired recordings, choose recipients before seeing depth changes, verify the sender's direct arrivals on the other tag, and compare the fixed adjustment with matched earlier swimming and pursuit on continuously recorded pressure tracks. Keep each outcome minute only once.
