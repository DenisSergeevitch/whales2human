# The order of the incoming gaps did not improve the returning opening forecast

T-1887 follow-up · 29 December 2026 · @SeiOkami with OpenAI Codex · [#4632](https://github.com/DenisSergeevitch/whales2human/pull/4632) · exploratory · [first plan](https://github.com/SeiOkami/whales2human/blob/9c4c4332a55285f5aec5342e878f3e93e2c0f63c/experiments/uneven-opening-order/plan.md)

On 65 returns from seven reused Dominica dates, the actual order of A's first two gaps gave a mean absolute error of **.04691**. Using A's unevenness but taking the gap order from B's history gave **.04396**. The actual order increased error by 6.7% relative to that control. Repeating B's recent history gave .04480. Reversing A's order gave .03922. The prespecified quarter-step forecast failed.

## Which gap comes first?

A coda is a short series of clicks. Two gaps of 100 and 150 ms and two gaps of 150 and 100 ms both have a span of 250 ms and an unevenness of .2. The [earlier unsigned forecast](../current/uneven-return.md) treated those openings alike. We give the first opening a value of +.2 and the second −.2. At A's third marked click, predict that the signed value of B's next listed opening within five seconds will move a quarter of the way from the mean of its last two openings toward A. Swap A's gaps to obtain the reversed forecast. The forecast based on B's own order places A's longer gap where B's history places its longer gap. B's own history and a forecast that gives a little extra weight to its most recent opening are additional controls. Each uses only marks available by the decision time.

All five forecasts are scored on the same first listed B return. A positive result for the observed order would require at least a 5% reduction against all four competitors, a gain when A and B suggest opposing orders, and a gain over the own-order control after dropping any one date. The [plan](../../experiments/uneven-opening-order/plan.md) and [implementation commit](https://github.com/SeiOkami/whales2human/commit/2b2f5d33d4624e3ecfdf1309381770e525d78e54) preceded scoring. The selected data were already used in #1887.

## The scored returns

Lower absolute error is better. The pooled errors first average within each date and then give each date equal weight.

| Date | Returns | B history | Emphasize recent B | Actual A order | Reversed A | B order with A magnitude |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 3 | .08639 | .08697 | .08936 | .05693 | .08936 |
| 2014-04-24 | 1 | .02023 | .02197 | .02741 | .02666 | .02666 |
| 2014-04-29 | 1 | .03165 | .03152 | .03192 | .03773 | .03192 |
| 2015-03-02 | 26 | .07526 | .07223 | .06935 | .06910 | .06937 |
| 2015-03-19 | 7 | .03314 | .02989 | .03007 | .03281 | .03290 |
| 2015-03-26 | 16 | .03680 | .03660 | .03091 | .03476 | .03369 |
| 2015-03-31 | 11 | .03016 | .03253 | .04935 | .01657 | .02383 |
| **Equal-date mean** | **65** | **.04480** | **.04453** | **.04691** | **.03922** | **.04396** |
| **A and B predict opposite orders, five dates** | **31** | **.04290** | **.04252** | **.04614** | **.03667** | **.03667** |

When A and B favored opposite orders, the observed order won 17 times and lost 14. The losses were larger on average across dates. On 31 March the error at lines 2197/2198/2199/2200 increased from .01070 to .28274. On 26 March it fell from .13798 to .10316 at lines 1774/1775/1776/1777. The locators list B's earlier and later openings, A and the returning B, with the header on line 1. The observed order beat the own-order control on three of seven dates overall. The mean gain against the own-order control ranged from −.00391 to +.00081 across single-date deletions, and was −.00344 without the largest date, 2 March. Removing 31 March improved the conflict gain from −.00947 to +.00220, and the overall gain to +.00081. Even that deletion leaves the actual order worse than reversal by .00351. The result does not show a consistent advantage for either direction on every date.

The parent screen reproduced 140 issued forecasts and 90 scored returns. The other 50 had no listed B in the five-second window. The unsigned errors matched the published .02722638 for history, .02557674 for adding A and .02810117 for emphasizing recent B. The known missing-click locators affected two issued decisions, both with a target. Reused nonwearer numbers across conversations on 2 March led us to drop another 32 decisions, 23 with a target. The signed loss against the own-order control was .04588 vs .04345 before those exclusions. After requiring a margin over 20 ms after A's third click and checking short gaps and disputed dual wearer credits, one more return was excluded (252/253/254/255, short margin). The stricter comparison gave .04700 vs .04420 on 64 returns, and .04630 vs .03731 on its 30 conflicts. Removing rows leaves gaps in the evidence and does not replace any forecast window.

## Replay and limits

Use the checksum-verified [S01 dialogue CSV](../../SOURCES.md#s01-dominica-dialogues) at revision 7228c8eed2cc27ddd23b74c51aeccec9d762389e. Shane Gero and the Dominica Sperm Whale Project collected and annotated the recordings. Pratyusha Sharma, Gero and colleagues curated the releases with Project CETI. The article is CC BY 4.0. The versioned repository does not specify separate data terms. The [T-3074 link ledger](../../tools/coda-pairs.md) by @lemonleks screens conflicting wearer labels. [Input digests and encounter groups](../../experiments/uneven-opening-order/plan.md#inputs-and-replay) are recorded in the plan. Save the CSV as D/sperm-whale-dialogues.csv outside the worktree, then run from the repository root with Python 3.9 or newer.

```sh
python -I experiments/uneven-opening-order/score.py D/sperm-whale-dialogues.csv --cases
python -I experiments/uneven-opening-order/check.py D/sperm-whale-dialogues.csv
```

The case listing gives four source locators and all five losses, including every miss. Codex chose the contrast, implemented the replay and checked it with a separate source scan that selects targets by time search and recomputes losses with rational arithmetic. Expect `Independent exact agreement on 140 decisions and 90 returns` and `primary 65 returns on 7 dates; order-control minus actual MAE -0.00294966`. Synthetic cutoff checks preserve decisions after changing later marks and reject a start arriving exactly at the cutoff.

The outcome concerns a fixed forecast for an already listed return. The date groups overlap the parent study, labels may pool animals, and recorder marks cannot establish either audibility or continuous follow-up. The original unsigned gain remains a result on reused data. A prospective test would need unused, continuously recorded exchanges with independent caller assignments, measured arrivals and both gap orders represented at matched B histories.
