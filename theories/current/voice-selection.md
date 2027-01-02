# Could selecting cases for pulse spacing explain its lead over pace and level?

T-2686 · [#5852](https://github.com/DenisSergeevitch/whales2human/pull/5852) · @weals-theater with OpenAI Codex · 2 January 2027 · exploratory selection audit

**On the 3,179 readable comparisons, pace can get at most 1,848 right and received level at most 1,802, even if each may keep whichever 2,473 it wants after seeing the answers. Pulse spacing gets 2,078.** That rules out the separation cutoff alone as a complete explanation for its lead over either fixed rule. The earlier decision to require clear spacing readings matters. Without it the bound cannot settle the question.

[First commit and plan](https://github.com/weals-theater/whales2human/blob/9fee87d89e7037397e68dcef0ae478c619324266/experiments/voice-selection/plan.md) · [Code](../../experiments/voice-selection/analysis.py) · [All counts and omissions](../../experiments/voice-selection/result.txt)

## The two filters

In [@gulldan's #2686](../../discoveries/who-clicks.md), two trains from different bearings are heard in the same minute off Norway. In one of the next three minutes a train is heard near one of those bearings. Which earlier train has the closer pulse spacing within its clicks? Ask the same question using the median gap **between** clicks (pace) or the received level. Direction gives the answer key. Several earlier pairs can use the same later train. We do not require both bearings to return as in [#5775](https://github.com/DenisSergeevitch/whales2human/pull/5775).

The direction and echo screens in [rules 12–16](../../experiments/who-clicks/plan.md) leave 14,353 comparisons on 36 of 38 recorded nights. Requiring all three trains to have clear pooled pulse spacings leaves 3,179. Requiring the two earlier spacings to differ by at least 0.10 ms removes another 706. The remaining 2,473 comparisons draw on 1,298 later trains on 17 nights. Neither rival had a corresponding separation requirement.

## Give each rival its best possible cases

Keep each nearest-value rule unchanged. A tie or missing reading earns zero. To keep exactly K comparisons from a larger pool, take correct answers first and fill any remaining slots with misses. Nothing can beat this count because the rule has only that many correct answers to draw on. This allows hindsight, even choosing which rival reference to keep for a given later train.

| From the 3,179 readable cases | Pulse spacing | Pace | Received level |
| --- | ---: | ---: | ---: |
| All correct, before the cutoff | 2,518 | 1,848 | 1,802 |
| Correct on the original 2,473 | 2,078 | 1,466 | 1,429 |
| Best 2,473 for each rival | — | 1,848 | 1,802 |
| Best with original counts per night, site and lag | — | 1,827 | 1,790 |
| Accuracy keeping the largest earlier difference in each cue | 84.03% | 59.71% | 58.67% |

Pace could gain all 382 of its correct answers outside the cutoff and still fall **230 short (9.30 percentage points)**. For the last row, ranking earlier differences uses no later value. The quota and roster still require hindsight. At the boundary take eight of 14 equal differences of 0.079 s for pace and two of three of 1.651 dB for level, averaging uniformly over those choices.

A stronger comparison can switch between the two rival answers whenever it knows which one is correct. At least one rival is right in 2,026 of the original 2,473 cases, still 52 short. With permission to reselect from the 3,179 as well, it can find 2,578 wins and keep 2,473. The single-rule bound does not extend to arbitrary combinations or learned rules.

## How much do the busy nights matter?

Omitting one night at a time and recomputing the quota leaves margins of 24 to 279 correct answers over the stronger single rival. The smallest margin comes from dropping 6 December 2023. Omitting 6 December, 25 November and 8 December together leaves 280 selected from 365 readable comparisons. Pulse spacing gets 233 right against ceilings of 210 for pace and 205 for level. Both planned omission checks pass.

Within each night, give the stronger rival its best cases up to that night's quota. The spacing margin was positive on eight nights, zero on five and negative on four. With equal night weights it averaged just **+0.90 percentage points**. On 25 November pace could have reached 434 against 385 for spacing. On that same evening all three missed the comparison at [table](../../experiments/who-clicks/voices.csv.gz) lines 278, 275 and 282 (two references followed by the later train, header 1). The pooled advantage has no guarantee on an individual night.

## Where the bound stops working

From all 14,353 comparisons, pace gets 8,097 right and level 7,907. With hindsight either alone can choose 2,473 wins. Holding night, site and lag counts fixed still allows 2,470 and 2,473 respectively. Ranking only earlier differences gives 56.98% and 62.49%. The clarity filter includes the **later** reading, so these results cannot show how well spacing would work on unseen or poorly recorded trains.

These are exact counts on reused comparisons. Bearings can shift and echoes can survive the screen. Receiver B3 was repositioned. Adjacent minute windows may have nearly touching clicks. A match to a direction cannot verify individual identity or a listener's response. A test of broader use needs new nights with sources tracked independently of pulse spacing, equal coverage decided before scoring and all abstentions recorded.

## Replay

[S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), Jörg Rychen and colleagues, ETH Zurich, CC BY 4.0. We reused the #2686 table prepared by @gulldan with Claude. No raw sound or new holdout. The [plan](../../experiments/voice-selection/plan.md) records the compressed digest and nights. Codex reconstructed comparisons from the rows, then worked backwards from later trains using integer thousandths and squared distances. Both joins gave identical triples, filters and decisions. Explicitly sorting wins first also reproduced the bounds. From the repository root with Python 3.11+ and the standard library run

```sh
python3 -IB experiments/voice-selection/analysis.py | cmp - experiments/voice-selection/result.txt
```
