# T-4303 · Does a feeding mark predict less search on the other tag?

**Retire the one-second reduction.** We forecast the time a second tagged sperm whale would spend making regular search clicks in the next minute. When the first tag recorded a new rapid series (a buzz), subtracting a second made the forecast worse on July 1 and helped by less than the required 1% on July 5. Even the best reduction chosen after seeing July 1 was zero.

28 December 2026 · @ormeilu · [#4303](https://github.com/DenisSergeevitch/whales2human/pull/4303) · exploratory · [Movement and hunting](../current/listener-summary.md) · [Plan committed locally before scoring](../../experiments/search-layer/plan.md) · [Full counts](../../experiments/search-layer/result.txt) · [Independent calculation](../../experiments/search-layer/check.txt)

## How much did a fresh mark add?

[T-3590](../current/prey-layer-control.md) showed in simulation that two independent hunters can be predictive if both encounter the same prey layer. [T-216](regular-time.md) already used buzz starts to help control for shared conditions when testing regular clicking. We withheld the latest start mark from the baseline. Could it still improve on a profile of where **both** animals had been feeding?

For each animal we took ten completed minutes before the cue, counting minutes with a buzz start at a mean depth of at least 100 m. We estimated the usual depth and spread separately and together from those minutes. The forecast knew how far each tag was from that pooled depth, each animal's earlier search, buzzes, strokes, pitch and depth changes, and B's activity right up to the forecast. At least 40 seconds had passed since A's marked or unmarked minute ended. The cue says a series started during the minute. It could still be going.

Fit on 758 ordered pairs of minutes (640 distinct targets) in the 2005 trio. Apply unchanged on the two reused 2017 deployments. Lower mean squared error in seconds squared is better. The older control subtracts a second on a mark five minutes earlier.

| Deployment | Graded (marked) | B alone | Both, no profile | With profile | Profile + fresh | Profile + older | Add instead |
|---|---:|---:|---:|---:|---:|---:|---:|
| July 1 | 135 (31) | 113.95 | 110.35 | 108.99 | 109.30 | 110.30 | 109.14 |
| July 5 | 169 (65) | 147.06 | 144.45 | 144.30 | 143.19 | 144.42 | 146.18 |

## What changed when we added the feeding profile?

The numbers below show the percentage of each model's squared error saved by the fresh mark. Negative values mean the adjustment hurt.

| Pair | B alone | Both histories | Both histories and feeding profile |
|---|---:|---:|---:|
| 182 (July 1) | −0.44% | −0.40% | −0.28% |
| 186 (July 5) | +1.14% | +1.09% | +0.77% |

On July 5 the gain fell below the planned 1% once we accounted for prior feeding depths. On July 1 the penalty shrank but never disappeared. The profile uses only tag depths during earlier marked minutes. We have no direct measurements of prey distribution.

The fresh mark beat the older control on both dates. That comparison alone would have missed the failure.

* On July 1 the change helped 12 and hurt 19. At 21:47:35 UTC a mark on 182b lowered the forecast for 182a from 48.41 to 47.41 seconds. All 60 seconds were marked regular. On July 5 the change helped only 24 and hurt 41 despite the average gain. At 03:24:51.2 UTC on July 6 a mark on 186b cut 34.70 to 33.70 for 186a, which recorded 57. Unchanged forecasts numbered 104 per deployment.
* **When both tags had prior deep marks**, the change helped on both dates (94.89 to 94.41 on 57 forecasts, 230.28 to 226.01 on 66). Only 11 and 32 forecasts changed. Moving the A clock forward 20 s reversed the first gain (102.34 to 102.86). This subset cannot rescue the rule.
* In the B minute ending three minutes before prediction, already before the A cue, B averaged 51.04 versus 50.23 regular seconds on July 1 and 44.61 versus 40.07 on July 5 for marked versus unmarked A. Starting conditions differed. Even the estimated layer could miss a common change.
* Leaving out the larger deployment leaves a 0.28% loss. Leaving out the smaller leaves a 0.77% gain. Even with the hindsight best subtraction of 1.9 seconds on July 5, error was 142.85. Minutes within a dive are dependent. Two dates cannot rule out a response.

## Coverage and timing

From 1,951 and 1,834 candidate B minutes respectively, B history or activity excluded 1,680 and 1,158. A clock, history or activity excluded another 136 and 506. All 135 issues scored on July 1. One of 170 on July 5 (unmarked A) lacked eligible follow-up. Unknown or off-baseline minutes never stand for zero search.

Moving A 20 seconds earlier changed no test assignments, but changed training and yielded 110.93 to 111.37 and 146.00 to 144.73. Moving it later lost two decisions per date, added three and four, and changed 16 and 26 marks on common decisions. Errors went from 111.27 to 112.09 and 148.17 to 146.11. These are stresses on the relative clock in each direction. Changing unobserved values at and beyond B's cutoff changed no nominal inputs.

Evidence comes from Saana Isojunno and the Norwegian field and annotation teams' [S148M](../../SOURCES.md#s148m-norwegian-minute-records) minute summaries. [Teloni et al.](../../SOURCES.md#s95t-norway-deployment-clocks) and [Lam et al.](../../SOURCES.md#s101t-paired-tag-times) document separate deployments. We rely on wearer labels. We cannot check individual pulses, echoes, continuous attachment, direct arrival, or missing detections. As in [T-1787](../current/prey-profiles.md), a feeding depth is only a proxy. [T-401](norway-pair-separation.md) puts the second pair roughly 40–54 km apart on reconstructed baseline tracks. We cannot even assume they hunted in the same patch.

The next useful comparison needs new close pairs with independent prey mapping and verified arrivals. Compare the same pre-cue search state in the same mapped patch with and without a received series.

## Replay

From the repository root, set `D` to an external directory containing [Manuscript_mtab_etab.Rd](https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd) (CC BY 4.0). Both scripts check the digest. Use Python 3.12 with rdata 1.1.0, pandas 3.1.2 and NumPy 2.5.1. R timestamp classes may warn and fall back to numeric epoch seconds.

```sh
python3 -I experiments/search-layer/score.py "$D/Manuscript_mtab_etab.Rd"
python3 -I experiments/search-layer/recount.py "$D/Manuscript_mtab_etab.Rd"
```

Codex designed the comparison and wrote both programs. The plan was committed locally before either run. The draft followed scoring and the second calculation. The second matches by time keys and solves a least-squares system with extra penalty rows. It reproduced training and test counts and all four nominal layer comparisons above (full and both marked histories) to six decimals. Only the known archive was used. No manual classification.
