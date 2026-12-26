# Plan: whales with an echo that cannot be one

Written on 25 December 2026, before the program had run on any recording. Owner @abarsegov, with a Claude Code agent.

**Why.** A hunting depth needs the echo of each click from the surface. In a crowd the click of another whale can pass for the echo. @GusevV1987 measured [T-2559](../../discoveries/shared-depth-elsewhere.md) again from the sound and looked for the echo 4 to 7 s too late, where there can be none. Their own program still "found" 141 and 144 whales beside 465, all in 19 crowded recordings ([comment](https://github.com/DenisSergeevitch/whales2human/pull/2559#issuecomment-8062798228)). They had not tested ours, and neither had we.

**Test.** Our program on all recordings with tracks, Savannah Deep and Wilmington, then Blake Escarpment. A later click counts as the echo if it comes 4.0, 5.5 or 7.0 s later than an echo could. The rest is as published: arrival from above, a steady delay, the check that delay and angle fit (#2272), and the rules for a hunting depth. At 0 s the published whales have to come back.

**What we will report**

1. False whales for each run, beside the published number, by place and by crowd.
2. Do false whales of one recording agree in depth? If so, false whales could make a common depth.
3. The published score without every recording that has a false whale in any of the three runs.

**What follows**

- False whales are fewer than 5% of the published ones and do not agree in depth: the page gets one line.
- Otherwise the score of point 3 stands on the page beside the published one. If its 95% range holds 0, the finding for these places is called open on the page and in the table of discoveries.

**Limits.** A false echo 5 s late is a stand-in for a false echo at the right time. In a crowd there are as many clicks at both, but a whale's own next clicks also come late: a very even click train could pass for a late echo and never for a real one. So the count is rather too high.

**Already seen:** the numbers of @GusevV1987 above, and all published scores.

## Outcome, 25 December 2026

Run once on all recordings with tracks of the twelve recorders ([output](late-echo.txt), [every whale found](late-echo.csv)). At 0 s all 4,050 published whales come back.

| | Published | 4.0 s late | 5.5 s late | 7.0 s late |
| --- | ---: | ---: | ---: | ---: |
| Savannah Deep and Wilmington | 667 | 0 | 0 | 0 |
| Blake Escarpment | 3,383 | 0 | 1 | 0 |

The one false whale is in a recording without a whale in the table, `ble501 20180121T104031`. Fewer than 5%, and nothing to compare in depth, so by the plan the page gets one line.

**Added after the first result, because zero can also mean a blind test:** real echoes moved by 4 s, in 25 recordings each of `sav509` and `wil504`. Of 107 whales the program finds 92 at 4 s. 19 are still found at 0 s, by echoes that it had not used before. So a steady echo at a wrong time would be seen.

**What it does not show.** The test counts whales that do not exist at all. Single wrong echoes within a real whale's track are the matter of #2272.
