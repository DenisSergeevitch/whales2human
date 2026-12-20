# T-88 · Can a late third click predict a late third click in another voice?

**Retire this timing rule.** Shifting the forecast by a quarter of the other voice’s timing deviation raised the average miss from **22.95 to 25.50 milliseconds**. Even choosing the most favorable single weight after seeing all 509 answers could save only **0.14 ms** of the planned 2 ms. On [four separate dates](#four-separate-dates), the adjustment helped by 0.56 ms but lost to repeating B’s first gap.

[@GusevV1987](https://github.com/GusevV1987) · [PR #88](https://github.com/DenisSergeevitch/whales2human/pull/88) · [Frozen plan](../../experiments/third-click-plan.md) · [Replay and all misses](../../experiments/README.md#third-click-forecast)

## What could be known at the time?

One voice, A, has already made three clicks. Another, B, has made two. Predict the time from B's second click to its third. Both voices might simply be keeping the pace of the same exchange.

Start with B's first gap, the first two gaps of its last marked call, the spacing between starts, recent activity and A's first gap. On the **other six dates**, find 15 examples with similar histories using the [fixed scales](../../experiments/third-click-plan.md). Take their median B second gap as the forecast. To test the extra information in A's third click, measure how much earlier or later it came than those same examples suggest for A. Add a quarter of this difference to B's forecast.

This asks a later question than [W03](../../discoveries/paired-starts.md) or [T02](../current/shared-rhythm.md). B has already begun. Even success here could not establish a forecast of entry. Related studies on overlapping data forecast the [next opening](https://github.com/DenisSergeevitch/whales2human/pull/8), a [break during overlap](https://github.com/DenisSergeevitch/whales2human/pull/11) and an [opening from another voice's change](https://github.com/DenisSergeevitch/whales2human/pull/61).

## Six dates got worse

Mean absolute errors in milliseconds. Each date counts equally in the last row. “Repeat” guesses that B's next gap equals its first. A win means the quarter adjustment reduced the miss against the history forecast. There were no ties.

| Date | Cases | History | With A3 | Repeat | Wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 22 | 8.78 | 18.90 | 11.29 | 9 |
| 2014-04-24 | 12 | 27.41 | 18.54 | 30.73 | 11 |
| 2014-04-29 | 5 | 17.86 | 22.86 | 12.02 | 1 |
| 2015-03-02 | 324 | 31.42 | 38.66 | 30.58 | 121 |
| 2015-03-19 | 50 | 29.07 | 30.58 | 38.24 | 22 |
| 2015-03-26 | 57 | 24.79 | 26.53 | 23.76 | 21 |
| 2015-03-31 | 39 | 21.32 | 22.44 | 20.76 | 17 |
| **Equal dates** | **509** | **22.95** | **25.50** | **23.91** | **202** |

- **A miss.** In [S01](../../SOURCES.md#s01-dominica-dialogues) rows 379/380/381 (previous B, A, B, counting the header as 1), the model expected 405.913 ms. A came 309.459 ms early relative to its peers. Following it cut the forecast to 328.548 ms. B actually took 448.264 ms. Error grew from 42.351 to 119.716 ms.
- **A win.** Rows 1712/1713/1714 went the other way. A's extra 178.394 ms moved the guess from 43.042 to 87.641 ms. B took 226.400 ms. The adjustment helped by 44.599 ms and still missed badly.

## What most challenges the failure?

Dropping each date from the score in turn left the adjusted forecast **1.29–4.45 ms worse**. Removing 2 March from both training and scoring changed the sign. The remaining 185 cases averaged 28.48 ms with A3 against 29.26 ms without. That 0.78 ms gain still missed the target, and simple repetition beat both at 22.80 ms. The result depends on what the model learns from a large day.

On 461 cases where we could rotate cues one step within recording and ordered role pair, true pairings beat shifted ones narrowly (26.95 vs 27.16 ms). History alone beat both at 24.82 ms. Removing cases with an intervening start or possible click collision left 426 cases, 25.10 vs 22.68 ms. This last check uses B3 retrospectively.

**Could the weight just be wrong?** For each case the absolute error is a straight line on either side of the weight that makes the prediction exact. The equal-date average can reach its minimum at one of those bends or at an endpoint. We checked all 159 possibilities in [0, 1]. Best weight 0.02938, error 22.807 ms. This ceiling applies to one shared, nonnegative weight up to full following with these fixed predictions. It says nothing about other features, nonlinear rules or new encounters.

### Exploratory checks after scoring

We [recorded these challenges](../../experiments/third-click-challenge.md) after seeing the primary failure. They do not change the decision.

- **Impossible guesses.** Four fell below 15 ms, including three negative waits (B rows 3139, 3141 and 3143). Clipping all predictions to the 15–600 ms window lowered error to 25.13 ms. Including the clipping points in the weight search left the 0.1445 ms ceiling unchanged.
- **The one promising day.** All 12 cases on 24 April came from one recording, `sw114b001_3534`, with two alternating labels. A was later than expected in all 12, and B in 11. Even the worst of 36 cyclic pairings within the two directions beat history (20.61 vs 27.41 ms). The true order tied for best with five alternatives at 18.54 ms. In one direction every rotation tied. A shared tendency to underestimate delays can reward the adjustment without requiring the right pairing. The shifted cues preserve that bias.
- **Hindsight by date.** Even a separate best weight on each date saved only 1.923 ms on average. April 24 alone contributed 12.211 ms before averaging. Omit that date from scoring and the best shared weight saves 0.029 ms.

## Coverage and limits

[Sharma et al. (2024)](https://doi.org/10.1038/s41467-024-47221-8), Project CETI and the Dominica Sperm Whale Project, [S01](../../SOURCES.md#s01-dominica-dialogues). Of 3,840 rows, 810 belong to already-used later dates and 539 to additional tag views. We kept 2,491 calls (13,973 clicks) on one tag per development date across 103 recording labels. First applicable exclusion in the [code](../../experiments/third_click.py) removed 953 without an adjacent different role, 106 without prior B, 12 with tied starts, 135 too far apart, 14 with unusable prefixes, 757 with insufficient lead and 5 possible copies. All 509 remaining cases had marked third clicks in range and enough training examples. They share 917 distinct calls (5,193 annotated clicks) in 50 recording labels. Dates, recordings, calls and cases overlap in what they represent. Seven dates give limited evidence about generalization.

We use only local annotations, with [disputed wearer credits](https://github.com/DenisSergeevitch/whales2human/pull/21) making identity unsafe. Requiring A3 to arrive at least 100 ms before B1 orders marks at the recorder. The table cannot verify a direct path, separate echoes, resolve all overlapping marks or determine when B heard A. Rounding to microseconds for comparisons does not establish measurement accuracy. Annotation can depend on later clicks, and unmarked intervals cannot establish silence.

**Independent reconstruction.** Grok rebuilt the forecast from the plan and the original CSV without the scoring code. It found exactly the same 509 triples and 202 wins. The plan specified the nearest microsecond but left exact halfway cases open. Python's default rounds ties to even. Grok rounded them up. This moved 25 baseline values, 24 deviations and 16 observed gaps by one microsecond each. Rerunning the scorer with ties up matched every field. Both methods give the same primary errors to three decimals and maximum saving to six. Keep ties to even for the main replay.

**Independent arithmetic.** Codex reconstructed the triples and neighbor search separately using SQLite window functions and joins. All 509 triples, history forecasts, A deviations and observed waits agreed. A second check of the bound uses a weighted median. If the baseline residual is `e = observed − forecast` and A's deviation is `s`, then `|e − w·s| = |s|·|e/s − w|` for nonzero `s`. Take the median of `e/s` weighted by `|s|` divided by that date's case count, constrained to [0, 1]. Zero deviations add a constant. Exact fractions give **4263/145105** (row 3233), the same optimum. These checks reuse the data. The linked Python replay reproduces the scores directly.

## Four separate dates

Could the original failure be peculiar to those seven dates? We committed the [transfer plan](../../experiments/third-click-transfer-plan.md) locally before scoring and kept all 509 development cases as the only reference set. The later recordings are separate from that set, although other studies have already examined these encounters. **The direction changed, but the rule still failed.** Its 0.56 ms saving missed the 2 ms floor and simply repeating B's first gap was better.

| Recording date | Cases | History (ms) | With A3 | Repeat | Wins over history |
| --- | ---: | ---: | ---: | ---: | ---: |
| [12 Apr 2016](../../SOURCES.md#s19a-retagged-deployment) | 22 | 36.56 | 35.86 | 18.62 | 10 |
| [20 May 2018](../../SOURCES.md#s04-may-recordings) | 51 | 64.27 | 65.39 | 68.88 | 23 |
| [23 May 2018](../../SOURCES.md#s04-may-recordings) | 33 | 24.46 | 25.18 | 31.63 | 14 |
| [8 Jul 2023](../../SOURCES.md#s05-birth-encounter) | 644 | 53.53 | 50.17 | 48.37 | 371 |
| **Equal dates** | **750** | **44.71** | **44.15** | **41.87** | **418** |

**One encounter changes the sign.** The birth supplied 644 cases on a single date. Without it, the adjustment raised error from 41.77 to 42.14 ms. Across the four date omissions, savings ranged from −0.38 to +1.11 ms. This is a sensitivity range, not a confidence interval. On 716 cases with a same-recording, same-direction shift, the real pairing missed by 42.63 ms and the displaced one by 41.80 ms. On the 643 cases clear of the specified collisions the adjustment saved 1.30 ms, still below target.

Using the development optimum unchanged gave 44.46 ms. Choosing a single weight with hindsight on these four dates could save at most **0.86 ms** (weight 0.184945), with or without clipping. This is a different bound from the original seven-date calculation.

### Does the audio support the pairing?

The May worksheets separate a focal mark from a pooled other role. We compared the shapes of the first two pulses in each call, without using B3. Of 84 primary triples, 37 had weak within-call similarity and 18 more failed to distinguish the two roles by the planned margin. On the **29 passing cases**, error went from 55.57 to 55.81 ms. On 20 May (20 passes) it grew from 87.31 to 90.11 ms. On 23 May (9 passes) it fell from 23.83 to 21.51 ms. Tag placement, orientation and echoes can all change the waveform. This check does not establish identity or reception.

- A contrary example on the better day is `sw143a_Coda_2`, rows 5/7/8. The audio screen passed. A was 50.634 ms late relative to the reference. B took 432.567 ms, **earlier** than the 441.816 ms forecast. Following A raised the miss from 9.249 to 21.908 ms.
- At the birth, `CETI23-292`, rows 4628/4630/4631, A was 155.072 ms early and the adjustment cut B's miss from 40.888 to 2.120 ms. Local roles cannot tell us which animals made those clicks.
- On all 44 May trials with B marked focal, adding A3 saved 0.53 ms. Replacing the 20 May tag with sw140a instead of counting two views together gave 20 alternate cases (39.52 → 46.04 ms, 7 waveform passes). The four-date saving reversed to a 0.79 ms loss.

### What entered the transfer?

We kept sw103a only in the Assayag archive (134 of 3,933 starts). Of 758 May rows in the launch sheets, we set aside 116 disputed, 243 with incomplete role coverage and 88 from the alternate tag. The 399 retained May rows, including the alternate view, had no internal blank time cells or click-count mismatches. All 5,731 birth rows entered under their own recording labels. Each row below shows the first reason for exclusion. “Early” means insufficient time between the relevant third click and the next start.

| Date | Starts | No adjacent other | No prior B | Tied | Too old | Invalid prefix | Early | Possible copy | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Apr 12 | 134 | 64 | 13 | 0 | 9 | 0 | 26 | 0 | 22 |
| May 20 | 171 | 60 | 4 | 0 | 7 | 2 | 47 | 0 | 51 |
| May 23 | 140 | 74 | 5 | 0 | 5 | 3 | 20 | 0 | 33 |
| Jul 8 | 5,731 | 2,726 | 86 | 310 | 264 | 48 | 1,641 | 12 | 644 |

No further case lacked a marked B3 in range or training support. The 750 cases reuse 1,573 calls across 33 recording labels. The [replay](../../experiments/README.md#third-click-on-four-other-dates) outputs the case locators, exclusions and all 332 losses. The two May days and birth use materially different labeling schemes. This tests an annotation-level prediction on four dates, with no verified new population or listener behavior.

**Independent checks.** From the two plans and original files, a second Grok implementation recovered every primary and alternate triple, baseline, A deviation and observed gap, and all primary collision and rotation assignments. It checked some exclusions in a different order (for example, time window before tied starts), changing reason counts but no scored rows. It rounded each final forecast to whole microseconds. The main calculation leaves quarters of a microsecond intact (44.147948 vs 44.147943 ms when rounded). A separate FFmpeg decode with direct lagged dot products agreed on all 104 May waveform screens, including the alternate view. Removing B3 and all later marks from the selected target calls before computing predictions left both forecasts and screens unchanged. This checks calculation after eligibility, not the labeling process.

**Next test.** On further dates, localize both voices independently, verify direct arrivals and mark B3 blind to A's timing. Compare correctly paired cues with nearby decoys during the same activity. This could separate a shared slow stretch from turn-by-turn following.
