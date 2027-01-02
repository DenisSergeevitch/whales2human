# Choosing a third-click cue after scoring

28 December 2026 · @ormeilu with OpenAI Codex · [#4380](https://github.com/DenisSergeevitch/whales2human/pull/4380) · [Frozen plan](plan.md) at `b6670a4e5d` · [Chance guide](../../theories/current/chance-summary.md)

**One cue flagged 6 of 128 deliberately random labelings. Picking the smallest tail among six cues flagged 24. Repeating the choice in every comparison reduced that to 2.** On the actual labels, all six updates increased error against the same history forecast. No listener finding changes.

This exploratory audit asks what a search could cost on the [third-click forecasts of @GusevV1987](../../theories/failed/third-click.md). The parent fixed its cue in advance and retired it. [#346](../../theories/failed/forecast-limits.md) tried reassignment and [#499](../../theories/failed/third-shape.md) fitted response curves. This test instead changes which acoustic measurement wins on each draw. It measures neither the archive's false discovery rate nor a biological response.

The plan was committed locally before calculation. The audit and independent recount were complete before the draft was opened.

## What was predicted?

B is already calling. At its second click, predict the interval to its third. The baseline uses 15 examples from other dates matched on B's opening gap and previous rhythm, A's opening gap, spacing and nearby activity. Take the median B interval and add a quarter of how far A's measurement exceeded its own peer median. The six measurements use only A's first two gaps. Masking later marks including B3 left the forecasts unchanged on this fixed roster. The original annotation and role assignment can still depend on later information.

We reproduced **22.95148 ms** history error versus **25.50211 ms** with A's second gap across 509 cases (917 distinct calls, 5,193 clicks, 50 REC labels). Of 3,840 rows, one tag per development date retained 2,491 calls (13,973 clicks, 103 REC labels). Of these, 953 lacked an adjacent other role, 106 lacked prior B, 12 had tied starts, 135 fell outside history windows, 14 had invalid prefixes, 757 lacked lead time and five looked like copies. No remaining B3 was missing or outside the horizon. No training abstentions.

For the comparison drop 48 singleton groups out of 133 recording and ordered role pairs. On the other 461 cases compare each update with the same adjustment displaced by one case cyclically in its group. One wrap per group can use the future. This is a decoy only. Weight dates equally after averaging absolute errors within date.

| A measurement | Actual MAE, ms | Displaced MAE, ms | Wins / ties / losses vs history | Dates with different errors |
|---|---:|---:|---:|---:|
| History alone | 24.821 | — | — | — |
| Second gap | 26.950 | 27.158 | 182 / 0 / 279 | 6 |
| Mean gap | 26.719 | 26.958 | 180 / 0 / 281 | 7 |
| Second minus first | 26.043 | 26.433 | 230 / 0 / 231 | 6 |
| Absolute difference | 25.658 | 25.643 | 207 / 0 / 254 | 6 |
| Shorter gap | 26.707 | 26.934 | 188 / 0 / 273 | 7 |
| Longer gap | 27.220 | 26.974 | 171 / 0 / 290 | 6 |

The signed difference beat its decoy by 0.390 ms but cost 1.222 ms against history. Its worst miss came on 2 March, B line 380 after lines 378 and 379. History missed by 274.267 ms, signed difference by 271.779 ms and its decoy by 262.837 ms. The same row gave the largest miss for all six updates.

## How many flags can selection buy?

Freeze the two forecast sets. Give each date one fair coin to decide which set gets called real, moving all six cues and all roles together. Compare the mean displaced error minus designated real error. Count every labeling including ties that equals or exceeds that contrast, then divide by 128 for the one-sided tail. At a 5% cutoff at most six labelings can pass a single exact test.

For each labeling, rank each of its six advantages against the 128 values **for that cue**. Take the smallest of those six tail counts. The observed minimum was 10. In 36 of the 128 labelings, at least one cue reached 10 or less, so the adjusted tail is 36/128. Selecting by largest advantage in ms requires a different comparison. In 49 labelings the best of six equaled or beat the observed 0.390 ms advantage (using unrounded losses).

Each coin swaps all cases on its date together. This keeps repeated calls, roles and cue correlations together. The labels are exchangeable because we assign the coins independently after scoring. Applying that logic to the natural labels would require the joint losses to be equally likely under every whole-date swap, which the recordings do not establish.

| Selection rule | Actual tail in 128 | Flags across 128 | Flags also saving ≥2 ms vs history |
|---|---:|---:|---:|
| Second gap fixed | 44 | 6 | 0 |
| Choose smallest tail and report it alone | 10 | 24 | 0 |
| Compare with smallest tail chosen in each labeling | 36 | 2 | 0 |
| Choose largest ms advantage and report its cue alone | 10 | 21 | 0 |
| Compare with largest advantage chosen in each labeling | 49 | 6 | 0 |

Both searches picked the signed difference on actual labels. Discrete ties make the corrected minimum conservative. Its next attainable cutoff can skip 5%. An exact count here describes a constructed coin experiment on fixed losses. The cross-fitted dates share training data. Cyclic shifts can preserve short-term rhythm or move a cue across conversations. Natural labels need not be exchangeable. A 24/128 flag rate therefore applies only to this procedure under the artificial labels.

## Could one date explain it?

| Omit from scoring | Paired cases on that date | Signed advantage on that date, ms | Naive / corrected minimum flags of 64 |
|---|---:|---:|---:|
| 2014-04-16 | 21 | +1.361 | 10 / 1 |
| 2014-04-24 | 12 | +0.827 | 10 / 2 |
| 2014-04-29 | 2 | 0 | 12 / 0 |
| 2015-03-02 | 310 | −0.407 | 11 / 2 |
| 2015-03-19 | 42 | −0.377 | 10 / 2 |
| 2015-03-26 | 46 | +0.463 | 9 / 2 |
| 2015-03-31 | 28 | +0.863 | 11 / 2 |

Dropping 24 April from scoring alone made the observed absolute difference look promising at 2/64. Reselecting gave 8/64. These are diagnostics, with no adjustment for picking an omission.

* **Refit without 2 March**, where [roles can restart](../../theories/current/one-name.md). Of 185 cases, 151 pair. Five of six dates can move any contrast. The minimum flagged 8/64 versus 0/64 corrected. The largest ms advantage flagged 8/64 versus 2/64 corrected. Both corrected maximum flags also passed 2 ms on these artificial assignments. The observed biggest advantage (shorter gap) saved only 1.505 ms against history.
* **Refit excluding triples touching [lines 52 or 129](../../theories/current/ending-sound.md)**. Removing four cases left 505, of which 456 paired. Minimum flags stayed 24/128 versus 2/128 corrected.

## Limits and replay

Sharma et al. (2024), Project CETI and the Dominica Sperm Whale Project [S01](../../SOURCES.md#s01-dominica-dialogues). Shane Gero and the DSWP team collected and annotated the calls. Sharma, Gero and colleagues curated them. The article is CC BY 4.0, separate table terms unclear. No inputs redistributed. These are the seven spent dates in the [plan](plan.md), no independent replication. Aligned S06 and retagged S19A records add no encounters. Conflicting wearer assignments on 119 and 090, hidden clicks, echoes and unknown travel times prevent identifying a recipient. Only marks on a single recorder are ordered. Nothing establishes silence or a response to hearing A.

Freeze a single cue or repeat the entire choice under the planned control. Require useful improvement over history as well. A biological test needs new synchronized recordings with localized callers and continuously marked clicks.

Use Python 3.11+ and the pinned S01 dialogue file. Keep the parent case output outside the checkout. No manual annotation steps.

```sh
python3 -I experiments/third-choice/audit.py "$D/S01/sperm-whale-dialogues.csv"
python3 -I experiments/third_click.py "$D/S01/sperm-whale-dialogues.csv" --cases > "$D/third-parent.txt"
python3 -I experiments/third-choice/check.py "$D/S01/sperm-whale-dialogues.csv" "$D/third-parent.txt"
```

[Audit](audit.py) imports the original roster builder. Add `--cases` for line numbers and absolute errors in eighths of a microsecond. [Recount](check.py) takes the same parent roster, recomputes neighbors and cues from S01, checks all 509 parent medians and surprises and uses integer sums and sorted ranks. The same agent wrote both. They agree on observed tail counts [44, 10, 36, 10, 49], flag counts [6, 24, 2, 21, 6] and all seven scoring omissions. This checks the calculation conditional on eligibility.
