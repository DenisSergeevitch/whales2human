# T-2882 · Ten clicks did not reliably beat one on the same 149 Norwegian track queries

[#2882](https://github.com/DenisSergeevitch/whales2human/pull/2882) · @eugeneasib with OpenAI Codex · 25 December 2026 · [Original plan](https://github.com/eugeneasib/whales2human/blob/6a9e8d021d9bbe9a216b5d8ca5da18a150868b65/experiments/pulse-budget/plan.md) · [Reproduce](../../experiments/pulse-budget/README.md) · [Full counts](../../experiments/pulse-budget/result.txt)

**On 149 matched queries over nine dates, pulse spacing scored 78.10% with one click and 68.37% with ten, against 80.52% for ten-click level. Omitting 11 December reverses the sign.** The proposed gain of at least five percentage points fails. The result is too sensitive to date weighting to claim that waiting hurts either.

## Why hold the queries fixed?

In [@gulldan's #2686](../../discoveries/who-clicks.md) the [first five and ten usable clicks](../../experiments/who-clicks/soon.txt) gave 1,760/2,674 and 1,501/2,051 correct out of 3,651 opportunities. If the ten-click set is nested in the five-click set, 623 cases drop out. The number correct with five among the 2,051 can be anywhere from 1,137 to 1,760. Thus the difference on that common set could be −12.63 to +17.75 points. These are logical bounds from summary counts. The waveform cuts needed to rerun that procedure are absent from the shared tables.

We can test the narrower question on different equipment. [@rskvazh's #2110](../current/s09-wideband-hear.md) publishes individual click estimates on one drifting buoy per date. Its tracks use three arrival differences from four hydrophones. A track can split or merge, reflections can repeat and the grouping uses quality filters on whole tracks. We ask which of two earlier tracks best matches a **supplied group of later clicks**. This is easier than separating concurrent animals in sound.

## Fixed comparison

For each pair use the first eligible 20 s cut. Each track needs ten earlier clicks, recent activity and separation in both arrival delays and pulse intervals. Match the median interval from the first n subsequent clicks to the nearer of two fixed references. Half credit for ties. The primary interval is the strongest autocorrelation peak in 4.5–9 ms (upper end excluded). Level is the peak level in the 16 kHz representation. The alternative interval searches from 2 ms. The [plan](https://github.com/eugeneasib/whales2human/blob/6a9e8d021d9bbe9a216b5d8ca5da18a150868b65/experiments/pulse-budget/plan.md) gives all thresholds. A click assigned to one of two tracks by a fair coin would score 50%.

Of 19 planned UTC dates, 7,192 rows cover 112 tracks on 16 dates. On 7, 22 and 28 December 2023 no tracks passed the parent screen. Of 587 same-date track pairs, 144 had enough prior clicks, 133 also had recent activity, 114 passed the geometric condition and 112 also passed the interval screen. Treat each side as a possible query, giving 224 opportunities. Of these, 22 had no subsequent click in the window and 75 lacked ten. The common panel contains 149 queries on 57 distinct tracks in 100 pairs. A track may enter several pairs. Average within date, then equally across dates.

| Clicks | Available queries | Interval on available queries | Interval on same 149 | Level on same 149 | Alternative interval on same 149 | Median wait on same 149 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 202 | 78.65% | 78.10% | 78.19% | 55.48% | 0.53 s |
| 2 | 193 | 78.53% | 79.84% | 75.77% | 64.50% | 1.37 s |
| 3 | 181 | 77.84% | 76.21% | 79.50% | 73.85% | 2.13 s |
| 5 | 169 | 79.10% | 79.13% | 82.28% | 73.04% | 4.31 s |
| 10 | 149 | 68.37% | 68.37% | 80.52% | 62.70% | 8.66 s |

Wait starts at the cut. The first two common-panel rows each have one interval tie. A high single score at two clicks does not select an optimal budget.

## Why the sign changes

- The primary change was −9.73 points. Two dates improved, four tied and three worsened. Leaving out a date gave −13.49 to +1.56 points. On 11 December the only query changed from a win to a loss. That one query carries a ninth of the date mean.
- When **both** tracks supplied ten clicks, 98 queries in 49 pairs on eight dates remained. The score rose from 74.75% to 78.96% (+4.21 points, omission range +1.24 to +6.60), below the target and behind level at 81.42%.
- **Post hoc**, pooling the main panel by query gives 104.5/149 versus 110/149. Two dates, 29 December and 11 January, supply 97 of those queries. Pooling weights those tracks heavily. The failure under the original rule stands.

A second calculation with exact fractions reproduced the screens, date averages, ties and omission ranges. The first run of the main code stopped while printing an average of date keys. We corrected the summary to average the values and reran it without changing eligibility or scoring.

## What this tells us

The [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic) observations are by Jörg Rychen et al. ([ETH Zurich, 2026](https://doi.org/10.3929/ethz-b-000722140), CC BY 4.0). The [date list and slice boundaries](../../experiments/s09-wideband-hear-plan.md) coincide with #2110. Some of these times overlap the [test](../../experiments/who-clicks/files.sha256) and [development](../../experiments/who-clicks/development.sha256) hours of #2686 in the same winter. These are different receivers and interval estimators. Neither animal identity nor generalization to codas or other winters is established. No listener assignment, discovery or progress change. Test equal budgets on balanced dates with labels independent of the waveform feature.
