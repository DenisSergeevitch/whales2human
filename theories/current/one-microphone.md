# Can a different hydrophone each minute undo the spacing result?

T-2686 · [#5858](https://github.com/DenisSergeevitch/whales2human/pull/5858) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory measurement audit

**At least 1,899 of 2,473 choices (76.79%) still agree with the later direction** when a different hydrophone may supply the pulse spacings each minute, falling back to the pooled measurement for every unclear reading. The original score was 2,078 (84.03%). The 75% point target survives this substitution, including after removing any one night.

[Plan before scoring](https://github.com/weals-theater/whales2human/blob/1f22f6a00a3f44ad06cb3c2747c01ed5848995cb/experiments/one-microphone/plan.md) · [Program](../../experiments/one-microphone/analysis.py) · [Night counts and counterexamples](../../experiments/one-microphone/result.txt)

## What was allowed to change

[@gulldan's #2686](../../discoveries/who-clicks.md) found two hunting trains in the same minute off Norway and asked which of the two a later train resembled in pulse spacing. The check was a return to one bearing in one of the next three minutes. One train can be the return in one comparison and a reference in the next. [#5852](https://github.com/DenisSergeevitch/whales2human/pull/5852) let a competing rule pick the comparisons. Here the comparisons stay, including the original selection for clear, well-separated readings. Only the pulse measurements used to decide the winner can change.

Each minute may keep the pooled estimate or give priority to one of seven hydrophones **for both groups**. When that hydrophone's reading fails [#2686's clarity rule](../../experiments/who-clicks/plan.md) on a train, keep that train's pooled estimate. In one minimizing solution, of 2,281 distinct train rows, 1,826 kept the pooled setting, 220 needed the fallback and 235 used the chosen hydrophone (232 changed value). This is a test of replacing available readings within a pooled analysis. A single recorder working alone could miss many of these trains.

| How freely the analyst may choose after seeing the direction | Fewest correct |
| --- | ---: |
| Pooled throughout | 2,078 |
| One setting for the entire study | 2,043 |
| One setting for each night | 2,019 |
| One setting for each minute | 1,899 |
| A separate pair of settings for each pair of minutes | 1,878 |
| A separate pair of settings for each comparison | 1,864 |

The last two rows can assign different readings to the same train at the same time. Treating all comparisons separately exaggerates the possible loss by 35. The best coherent minute choices give 2,145. For comparison the unchanged pace and received-level choices had 1,466 and 1,429 correct.

## Where the answer changes

On 25 November, the pooled pulse spacings on [lines 4202, 4203 and 4207](../../experiments/who-clicks/voices.csv.gz) were 7.196, 7.392 and 7.224 ms. The third is much closer to the first. With B3 the readings were 7.185, 7.374 and 7.280 ms. The second now wins by just 0.001 ms at the printed precision. One minimizing schedule loses 185 correct decisions and gains six. Excluding B3 as a substitute raises the minimum to 1,914. The pooled values still include the original recording and the bearing fit is unchanged.

Only 17 of the 38 evenings contribute comparisons, involving 1,298 distinct returns. Giving each such night equal weight, the minimum averages 77.66%. Omitting any one evening gives 75.73–77.55%, lowest without 6 December. Omitting 6 December, 25 November and 8 December together gives 217/280 (77.50%). The guarantee is collective. On 7 December only six of 15 remain correct at the minimum. These are finite bounds on reused measurements. They do not quantify instrument failure probabilities or repeat the uncertainty test of #2686.

## How to verify

Codex rebuilt the roster from [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), Jörg Rychen and colleagues, ETH Zurich, CC BY 4.0, using only the [train export](../../experiments/who-clicks/voices.csv.gz) prepared by @gulldan with Claude. All dates were previously examined. The first pass adds results when the later minute is reached. Choices more than three minutes back can no longer affect a future comparison. For each combination still in play we keep one path with the lowest cost. Negating the costs gives the maximum. A backward recursion checked both bounds on the same score tables. A separate pass with squared distances checked every reconstructed schedule directly. The [output](../../experiments/one-microphone/result.txt) numbers lines from header 1 and prints spacings in microseconds.

Run from the repository root with Python 3.11+ and the standard library.

```sh
python3 -IB experiments/one-microphone/analysis.py | cmp - experiments/one-microphone/result.txt
```

Bearing, pace and pulse readings can share tracking and echo errors. This calculation cannot establish that the same animal returned. Test a single receiver without pooled fallback on new nights, with independently tracked sources and all unreadable returns counted.
