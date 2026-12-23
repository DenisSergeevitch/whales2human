# Do the first six milliseconds help?

**The sound update increased timing error on both test dates.** In nine 60 kHz recordings off Dominica, the combined timing of the two annotated roles did a little better than the opposite role's own timing alone. This is compatible with a shared schedule, ordinary turn-taking or a change in recent activity. Neither anticipation nor perception was measured.

## Timing forecast

We trained on May 20, 2018 and tested May 23, then reversed. At 6 ms after an annotated start, the worksheet gives a focal or nonfocal role. We predict the time from the first arrival to the next start of the other role, capped at 2 s. The two dates receive equal weight. For 138/228 decisions no opposing mark occurred within 2 s. These are capped observations, without evidence of actual silence. We know the role from retrospective annotation. An observer listening in real time would also need to detect and assign the first click.

Of 312 starts, 83 lacked history and one had an interfering mark near the first arrival. Among 228 decisions, 23 had another role marked before click two (17/150 and 6/78). Only 11/228 had an opposing start within 200 ms. Each acoustic forecast uses −1 ms through just before +6 ms around click one, with no future filtering or selection by eventual call length or gap. The secondary binary target uses click two only to evaluate the outcome. The result can depend on the caller's own next gap, so we also tested fixed horizons.

| Predictors | May 20 test RMSE | May 23 test RMSE | Mean RMSE | Five horizons Brier | Before click two Brier |
| --- | ---: | ---: | ---: | ---: | ---: |
| Constant | 730 ms | 642 ms | 686 ms | .11688 | .08707 |
| Other role's own clock | 729 ms | 588 ms | 659 ms | .11245 | .08646 |
| Both roles' timing and role flag | 711 ms | 579 ms | 645 ms | .11190 | .08340 |
| Both roles plus first click | 748 ms | 614 ms | 681 ms | .11882 | .08501 |
| Both roles plus preceding ambient audio | 701 ms | 596 ms | 648 ms | .11378 | .08158 |

Lower is better. The probability of beating click two improved slightly with audio on May 20 (.09919 to .09673) and worsened May 23 (.06760 to .07328). At fixed 200 ms the timing model alone failed to beat the constant on average. No claim follows about which exact start was anticipated.

We excluded 71 possibly clipped first clicks and one low-contrast first click. Refitting on 156 clean trials still raised mean RMSE from 611 to 623 ms and fixed-horizon Brier from .11036 to .11379. Among 224 cases with a previous same-role first click, adding that earlier sound gave 671 ms, current sound 681 ms and timing alone 644 ms. Circularly shifted acoustics scored 665 ms across all 228. That rotation is an offline control using wraparound, not a forecast. When predicting the next start of either role, still using the same role-conditioned inputs, the change was 660 to 701 ms.

## Post hoc audit

Removing the focal flag but keeping both timing histories gave 626 ms. Adding only the flag to the other role's timing gave 679 ms. The apparent advantage of including both roles' history reversed when excluding three of the nine files one by one. In all nine deletions adding the first-click sound still raised error. Restricting to 118 nonwearer cues forecasting the tag wearer's next start, the three principal RMSEs were 653, 652 and 675 ms. On these trials adding shared timing increased Brier error before click two from .09588 to .09958. Any apparent shared timing depends on the forecasting task.

We rechecked the first two clicks of the purportedly different series **after** scoring, using the [#108](https://github.com/DenisSergeevitch/whales2human/pull/108) waveform check. A 3–20 kHz bandpass, peak within ±2 ms and normalized waveform comparison require ≥.65 similarity within each series and <.55 across series. Only 3/23 early entries passed. Distinct waveforms do not independently establish identities. Similar pulses could reflect different animals or a delayed copy.

| File and worksheet rows | Next marked role after click one | Lead over click two | Within / across | Near full scale |
| --- | ---: | ---: | ---: | --- |
| 140a 15, 17 → 16 | 101.383 ms | 303.683 ms | .953 / .537 | No |
| 140b 25, 52 → 53 | 141.117 ms | 814.167 ms | .759 / .505 | No |
| 143a 8, 31 → 30 | 20.567 ms | 442.800 ms | .915 / .460 | Yes |

The strongest passing separation was on 143a 8, a file excluded from some previous analyses. Dropping that entire file, shared timing gave 644 ms versus 682 with the click. The clearest unclipped pair, 140a 15, was still missed by both models. Shared timing predicted 1.038 s and audio 0.905 s. These estimates target the capped wait including possible no-mark cases. We cannot infer the time of the whale's decision or what reached it from this pressure channel.

## Source and replay

S04 by Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant, [Automatic detection and annotation of eastern Caribbean sperm whale codas](https://doi.org/10.1038/s41598-025-97009-z) (2025). Field recordings by the Dominica Sperm Whale Project. Obtain the [recordings](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE) and [worksheets](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K) listed in may.sha256 under the source terms. No separate dataset license verified. Original files omitted. These are exploratory reanalyses of already used dates. Analysis by @yes-i-like-pina-coladas with Codex.

Run from this directory. Put the 18 inputs in a directory called may-files or supply multiple directories as separate arguments. Tested with Python 3.12, NumPy 2.3.5, SciPy 1.17.0, xlrd 2.0.1 and FFmpeg 7.1.5. Run check.py below for everything, or wave.py for the primary analysis. The forecasts use two regression solvers and independent recounts of opposing entries. No model tuning. Sample overlap within each date and two available dates preclude population inference.

```sh
python3 -IB check.py replay may-files
```

[Plan](PLAN.md) · [Later checks](CHECKS.md) · See predictions.csv, metrics.csv, ablation.csv and pulse-audit.csv in the output directory. Day 140 means May 20 and day 143 means May 23. The blind_rmse_s field predicts the next mark regardless of role but retains role-conditioned features. Compare controls within sample only.
