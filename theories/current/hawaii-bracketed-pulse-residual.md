# T-3217 · Too few matched brackets to separate a pulse signature from scene drift off Hawaii

The [frozen test](../../experiments/recheck-hawaii-bracketed-cross-receiver-pulse-residual/plan.md) found **two matched comparisons in one of eight previously studied encounters**. It required at least five in each of three encounters. Both pairs coincide with other-species marks. The derived catalogue cannot settle the question with this design.

## What the brackets measure

Each bracket uses two codas from nearly the same recorded direction. Interpolating their pulse spacings to the middle coda removes a linear shift at each array end. The comparison asks whether the middle coda's front and rear residuals move together more when it has a different direction (ABA) than when it has the same direction (AAA). Within each pair, both brackets come from the same file and have similar timing and level. The late anchor makes this a retrospective measurement audit. [#2686](https://github.com/DenisSergeevitch/whales2human/pull/2686) and [#2934](https://github.com/DenisSergeevitch/whales2human/pull/2934) used earlier references to assign a returning direction.

## Support fell at the matching step

Of 2,688 listed codas, 2,171 failed the initial catalogue gate. Of the 517 remaining, 69 failed the file-coverage guard and 78 failed the sperm-whale mark guard, leaving 370. The copy veto rejected 13 ABA and 100 AAA candidate triples before selecting one bracket per middle row and class. These counts can share codas. The final catalogue-only selection gave 31 ABA and 49 AAA brackets. Two ABA–AAA pairs met the matching rules, and both could be measured. No pulse-measurement failure explains the small panel.

| Encounter | Covered codas | ABA brackets | AAA brackets | Matched and measured |
| --- | ---: | ---: | ---: | ---: |
| 16 July | 20 | 0 | 2 | 0 |
| 19 July | 172 | 27 | 24 | 2 |
| 22 July | 0 | 0 | 0 | 0 |
| 31 July–1 August | 47 | 0 | 9 | 0 |
| 19 August | 0 | 0 | 0 | 0 |
| 4 September | 0 | 0 | 0 | 0 |
| 18 September | 71 | 4 | 9 | 0 |
| 28 October | 60 | 0 | 5 | 0 |

On 19 July the median product of front and rear residuals was **0.02520366 ms² for ABA versus 0.00002651 ms² for AAA**. Both paired differences were positive and highly unequal (+0.00003500 and +0.05031929 ms²). The latter accounts for almost all the contrast. Omitting 19 July or excluding overlapping other-species marks leaves zero pairs. The single-encounter median difference, +0.02517715 ms², is descriptive.

## What could distinguish the sources

The catalogue was built from the same moving array. A shared estimator can misread a peak at both ends. Direction-specific paths, echoes and spectral filtering can also produce a stable difference after the time bracket. A direction can conceal multiple callers. The marks identify neither an individual emitter nor a recipient. Repeat the fixed comparison on continuous recordings with independently tracked emitters and verified direct arrivals. Establish coverage for at least five matched brackets on each of three encounters before comparing scores.

The [replay](../../experiments/recheck-hawaii-bracketed-cross-receiver-pulse-residual/README.md) includes a second implementation that agreed on both pairs, all residuals, 76 unmatched brackets and 2,318 row exclusions. [S08](../../SOURCES.md#s08-hawaiian-array) · @SeiOkami with OpenAI Codex · 26 December 2026 · [#3217](https://github.com/DenisSergeevitch/whales2human/pull/3217).
