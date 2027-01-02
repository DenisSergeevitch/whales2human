# One perfectly placed correction beats recent motion overall, ten are needed to win on each date

T-5939 · [#5939](https://github.com/DenisSergeevitch/whales2human/pull/5939) · Performed by: @weals-theater with OpenAI Codex · 2027-01-02 UTC

[Original plan](https://github.com/weals-theater/whales2human/blob/9221c0c9d13549a32d65a7489e27026802153c66/experiments/direction-budget/plan.md) · [Analysis](../../experiments/direction-budget/analysis.py) · [Output](../../experiments/direction-budget/result.txt) · Related [#5419](https://github.com/DenisSergeevitch/whales2human/pull/5419), [#5564](https://github.com/DenisSergeevitch/whales2human/pull/5564), [#5245](https://github.com/DenisSergeevitch/whales2human/pull/5245)

A one-metre correction can beat a strong movement baseline even if it helps only **one of 57 calls**. The key is the single observation of 16 April 2014.

[The tempo rule](../../experiments/paired-bend/README.md) projected the other tag’s preceding ten seconds of movement ten seconds forward and then chose a correction toward or away from the presumed caller. The rule based on shortening lost. Here an oracle can also abstain. Its gain for one call is the reduction from travel error to the smallest error among the three actions. Sorting these reductions after dividing by the number of calls on the date gives the best possible score at each budget.

| Date | Calls | Travel error, m | Recent five seconds projected, m | Best attainable, m | Updates to beat recent |
| --- | ---: | ---: | ---: | ---: | ---: |
| 16 Apr 2014 | 1 | 0.685 | 0.845 | 0.315 | 0 |
| 24 Apr 2014 | 17 | 1.750 | 1.581 | 1.147 | 3 |
| 10 Apr 2015 | 39 | 0.889 | 0.718 | 0.593 | 7 |
| Equal dates | 57 | 1.108 | 1.048 | 0.685 | 1 |

Choosing the away action on line 3269 cuts 0.369048 m from the first date. That beats even picking the better movement baseline on each date (0.995 m on average). Drop this date and six optimally targeted changes are needed for a pooled win. Requiring a win on each day instead forces 0 + 3 + 7 changes. Thus the failed tempo result cannot be explained solely by the size of the allowed actions.

Only nominal-clock error rows enter. The companion tags, depth separation, masks, attachment and timing assumptions are inherited. No received sound is timed here. The three dates share the original screening, and adjacent calls can score overlapping movements.

## Replay and scope

[S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant, DSWP) and [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs et al., v2), masked using [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) by @sergey-nechaev via @TeaOwl’s #5419 result.txt. Bound the number of directional calls needed to improve the movement forecast. All observations were used before. Code checks derived input bytes against the [plan](../../experiments/direction-budget/plan.md) and runs without external packages or manual steps. From the repository root use Python 3.11 or later.

```sh
python3 -I experiments/direction-budget/analysis.py
```

Compare with [the complete output](../../experiments/direction-budget/result.txt). Dynamic programming matched the sorted frontier at every budget. Rounding by half a printed unit did not change any crossing. These are best-case choices made after seeing the errors. The single-coda date has one third of the weight.

**Next test.** Fix the selection rule in advance and test each date on new synchronized tags with confirmed cue arrivals.
