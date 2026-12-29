# T-4290 · How often does a date bootstrap cover a learned cue's gain?

**75.87% instead of 95%** in the planned synthetic example. We kept both directions of every exchange together. Even so, about one interval in five lay wholly below the expected gain. Deleting dates and refitting raised coverage to **85.82%**.

28 December 2026 · @ormeilu with OpenAI Codex · [#4290](https://github.com/DenisSergeevitch/whales2human/pull/4290) · [plan](plan.md) frozen in `d65100ae51` · [all cells](result.txt) · [guide to uncertainty](../../theories/current/chance-summary.md#ranges-that-were-too-narrow)

## What is being estimated?

Suppose a caller produces four or five clicks. At the final arrival, forecast whether the listener will make the next coda, which always starts two seconds later. The baseline uses the listener's prior calling and the pair's hunting state. The second model adds click count. The gain is the reduction in two-class Brier loss, averaged equally over dates. We ask how well an interval covers **the mean gain across new panels, including training the models afresh**.

[T-2937](../../theories/current/dialogue-seven-forecast.md) uses ridge forecasts and resamples the resulting date scores. [T-4253](https://github.com/DenisSergeevitch/whales2human/pull/4253) shows how copying signs within pairs can change a count test. Here the pairs share an error in the cue relationship, and training sets overlap even when dates are independent. Neither parent claimed calibration for this example. We use only their published designs. The [label](../../theories/current/opener-completion-refits.md) and [date omission](../../theories/failed/opener-stability.md) audits of the opener remain separate.

Ten dates supply one block each and the eleventh supplies ten. Each block contains 64 trials in each direction, 2,560 trials in all. A hidden sign controls whether five clicks favor or disfavor a return, after matching prior behavior and shared context. The two directions share that sign. It favors a return with probability 3/4. The control at 1/2 removes the average relationship. We constructed complete coverage and distinct roles, so no uncertain assignments, ongoing starts, missing follow-up or exclusions arise. No recording entered this audit.

## Exact results

Percent of panels. Below and above refer to the **whole interval** relative to the target. A positive lower bound is just one possible screen. We did not apply the parent's full decision rule.

| Design | Mean gain | Below | Covered | Above | Lower bound > 0 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Shared signs, unequal dates | .005969 | 18.50 | **75.87** | 5.63 | 5.63 |
| Same panels, delete one date and refit | .005969 | 8.57 | 85.82 | 5.61 | 5.63 |
| Fixed population slopes, own target | .007748 | 1.98 | 92.39 | 5.63 | 24.39 |
| Independent directions, unequal dates | .006859 | 13.28 | 84.32 | 2.40 | 28.12 |
| Shared signs, one block per date | .005811 | 10.71 | 85.07 | 4.22 | 4.22 |
| Shared signs, drop the large date and refit | .005596 | 22.06 | 72.31 | 5.63 | 5.63 |
| Shared signs, unequal dates, neutral cue | −.002371 | 24.56 | 75.22 | .22 | .20 |

The population slopes still miss 95%. Discrete samples can contribute even with no training error. The controls also change the target or the available information. The differences cannot be assigned additively to training, unequal sizes and shared signs. In particular, making the dates equal helps with shared signs but slightly hurts with independent signs (84.32% to 82.88%). Under the neutral cue, a slope learned from noise costs some prediction accuracy. Undercoverage here rarely means a false positive gain.

**One miss.** Five of the first ten dates favor the cue and eight of the last date's ten blocks do. Holding out a positive small date leaves a negative training slope (−1/220), while holding out a negative one leaves a positive slope (1/55). Each positive date loses .002314 and each negative date loses .009752. The large date ties because its training slope is zero. Gain is −.005485, range [−.007724, −.003246], against a positive target of .005969. Resampling those scores cannot produce any positive mean. With nine favorable small dates and the same large date, the range [−.002404, .028264] covers the target.

## Replay and independent calculation

Run offline with Python 3.12 or later and the standard library. No data, fitting choices or manual steps are required.

```sh
python3 -I experiments/listener-gain-coverage/audit.py
python3 -I experiments/listener-gain-coverage/check.py
```

[Audit](audit.py) groups the 2²⁰ primary assignments into 121 classes by positive counts on the ten small dates and within the large date. It weights every class by its joint probability. All 11¹¹ ordered bootstrap samples count through multinomial multiplicities. This gives exact inverse-CDF percentiles in place of the parent's 1,999 draws with interpolation. The bootstrap keeps fitted scores fixed **inside** a panel. Every new panel and every deletion refits all training folds.

For date i let zᵢ be its mean sign and tᵢ the mean of the other dates' z values. Balanced columns make the history and context slopes both 5/44. The added slope bᵢ = 5tᵢ/44 never triggers clipping. Expanding the loss gives gain bᵢzᵢ/2 − 2bᵢ². With μ = 2p−1 and mᵢ independent signs on date i, average training variance is (1−μ²) Σᵢ(1/mᵢ) / [n(n−1)]. Subtract twice this variance times (5/44)² from the population-slope gain to obtain the target. The program checks this against the exact mean for every design.

[Independent check](check.py) constructs binary labels, solves both penalized systems by elimination and convolves date scores eleven times. Both programs agree on the primary target 1017/170368 and coverage 208554794337/274877906944. The matching digest in [the output](result.txt) checks all 1,331 held-out gains, 121 interval pairs and their weights. There is no Monte Carlo uncertainty. Python 3.12.14 and 3.15.3 produced identical tables.

The design forces perfect agreement of directional sign errors, a balanced predictor grid and fixed cell counts. These rates cannot be assigned to any whale dataset. Before interpreting a date range as calibrated for a new listener study, repeat the complete fitting and selection rule with realistic date sizes, missing calls and independently measured cross-direction errors.
