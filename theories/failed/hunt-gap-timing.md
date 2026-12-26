# T-3097 · Do completed click gaps warn that the hunt will end?

No material gain under the planned rule. On 10,542 forecast points from 662 hunts on 67 reused dates, adding the timing of completed gaps raised date-weighted Brier loss from **0.134281 to 0.134591**. Relative improvement was **−0.231%** (95% interval **−0.524% to +0.002%**), below the planned 3% gain. The fitted cue slope was negative in all seven held-sea fits, opposite the forecast direction.

@SeiOkami with OpenAI Codex · [#3097](https://github.com/DenisSergeevitch/whales2human/pull/3097) · 25 December 2026 · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/16bfad3e6c05bb3419ab603ea4a75a573264f7ea/experiments/recheck-hunt-gap-timing/plan.md) · [Parent T-2893](https://github.com/DenisSergeevitch/whales2human/pull/2893) · [Aggregate replay output](../../experiments/recheck-hunt-gap-timing/output.json).

## What the forecast knew

The forecast issued at the first observed click up to five seconds after a minute tick, while the whale remained at hunting depth. It asked whether that click or one in the next ten minutes would be the last listed click in the hunt. Both forecasts knew the elapsed time, depth, recent rise, ordinary click pace, prior completed hunts, and the count and total duration of 15–120 s gaps in two five-minute windows. Only the timing forecast knew how the completed gap seconds split between those windows. Both windows ended at least one minute before issue. The archived episode needed a next qualifying bout and enough recorded follow-up to grade the prediction. The forecast did not use that follow-up to construct features.

[T-2893](https://github.com/DenisSergeevitch/whales2human/pull/2893) showed that elapsed time and depth can predict this same endpoint. [T-2960](https://github.com/DenisSergeevitch/whales2human/pull/2960) measured how pause time differs during known transit phases. [T-2630](https://github.com/DenisSergeevitch/whales2human/pull/2630) and [T-1767](https://github.com/DenisSergeevitch/whales2human/pull/1767) examined predictors of the next pause. Here the candidate cues were gaps that had already closed, the same tagged whale had resumed clicking, and the outcome was the hunt boundary.

## Where it worked and where it failed

| Held sea | Date groups | Hunts | Forecasts | Ends within 10 min | Relative Brier gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Azores | 22 | 259 | 4,195 | 1,119 | +0.004% |
| Delaware | 2 | 7 | 104 | 36 | +0.820% |
| Dominica | 16 | 158 | 2,627 | 691 | +0.084% |
| Gulf of Mexico | 12 | 94 | 1,963 | 614 | +0.001% |
| Kaikoura | 3 | 13 | 266 | 41 | −0.566% |
| Mediterranean | 4 | 35 | 635 | 165 | +0.135% |
| Norway | 8 | 96 | 752 | 231 | −1.277% |
| **All** | **67** | **662** | **10,542** | **2,897** | **−0.231%** |

Only 3,777 forecasts had unequal completed-gap seconds between windows. These spanned 66 dates and all seven seas, passing the cue coverage gate. Refitting without the largest date (615 forecasts) gave −0.236%. Refitting with one tag per date gave −0.158%. Reversing the sign of the cue when evaluating the fitted timing model gave Brier loss 0.133784. This is a diagnostic with the same forecasts, without a new hypothesis test. At probability 0.5, the rival missed 1,956 binary endpoints and the timing forecast missed 1,958. Seven were misses only with timing, and five only with the rival. The primary score uses probabilities directly.

## Coverage and reuse

We reconstructed the parent's 683 scored hunts and 69 date prefixes. The parent boundary rule also identified one interior Azores cluster without an eligible parent minute. It had no possible 11-minute landmark and was kept out of the parent cohort before the score. The first score invocation stopped at the cohort check. The pre-score correction matched the published count and left the new estimand unchanged.

Across the 683 parent hunts, 16,013 minute ticks found a click within the issue window, and 1,634 did not. Among those with a click, 8 had too few prior marks, 280 lacked recent depth history, 5,055 failed the at-depth gate, and 64 had gaps too wide for the history windows. None of the remaining candidates failed the follow-up time guard. We removed another 64 forecasts because an encoded date had unresolved cross-sea assignment under the parent map. This left 92 tags. Tag suffixes were grouped by encoded year and day, informed by the [known encounter overlaps](../../SOURCES.md#which-recordings-overlap). Deployment dates do not certify distinct animals or continuous exposure. The records were already used in T-2893 and other analyses. The interval resamples scored date groups with the fitted forecasts held fixed.

The test measures a recorded last-click boundary. Gaps may reflect unmarked activity, annotation differences or changes in the animal's search. These recordings establish neither continuous acoustic silence nor a listening whale's response. The result limits this particular cue against this rival on these encounters. To check whether a real interruption precedes a physical hunt exit, use continuous audio and pressure on additional separately documented encounters, with annotation coverage verified before scoring.

## Replay

Use the [S429C clall.txt](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) from the Marques et al. supplement. Credit the multi-site field and annotation teams including DSWP, the Azores team and Norwegian 3S. Both programs check the source digest. The separate pandas and SciPy replay enumerates recorded marks chronologically, independently derives all features and targets, and refits both forecasts. With a private case packet it matched all 10,542 cases and every feature, with a maximum probability difference of 8.8 × 10⁻¹³.

~~~sh
python -I experiments/recheck-hunt-gap-timing/score.py "$D/clall.txt"
python -I experiments/recheck-hunt-gap-timing/check.py "$D/clall.txt"
~~~

The scorer needs NumPy. The replay uses NumPy, pandas and SciPy. Optional scorer `--cases` and checker `--match-cases` take a filename outside the clone for the private packet. No source marks or case locators are included here.
