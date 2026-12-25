# T-2946 · The last focal delay beats a local rotation correction

**The fixed rotation correction increased mean absolute error from 1.284 to 1.477 µs on 99 codas in seven recording blocks.** Moving the orientation increments to the wrong calls produced 1.710 µs of error. The aligned correction had lower error than displaced increments. The best prediction retained the previous focal coda's delay.

## Compare the same codas

The [first-commit plan](https://github.com/SeiOkami/whales2human/blob/ffdaba4666bed9f5688b9b3bdc29aa51a692ca10/experiments/recheck-local-stereo-rotation/plan.md) tests a gap left by [T-2946](https://github.com/DenisSergeevitch/whales2human/pull/2946). That study fit a relationship across blocks and picked the focal member in 43/50 pairs versus 49/50 by level. Here both methods start from the last clean focal coda in the same block. The correction adds the change expected from measured tag-to-body rotation. All data come from sw061b on 2 March 2015.

Equal-block mean absolute error in µs, lower is better.

| Calibration | Codas / blocks | Last focal delay | Aligned rotation | Displaced orientation |
| --- | ---: | ---: | ---: | ---: |
| Other blocks, including later ones | 99 / 7 | **1.284** | 1.477 | 1.710 |
| Earlier complete blocks only | 32 / 3 | **1.610** | 2.232 | — |
| Other blocks on the same 32 codas | 32 / 3 | 1.610 | **1.457** | — |

Both prespecified panels had enough cases and failed. In the full retrospective panel the correction beat carry-forward in 3/7 blocks. It lost by 0.072 to 0.291 µs across single-block omissions. Omitting the largest block (27 codas) left errors of 1.281 and 1.352 µs. Shifting the clock by one 10 Hz sample either way yielded corrected errors of 1.487 and 1.486 µs on the same 99 codas.

The earlier-complete-block panel lost in all three blocks. The gain from retrospective calibration on those same 32 codas shows why calibration availability matters. The earlier-complete-block comparison still relies on archived focal labels and pose whose availability to a live system remains unverified.

## Coverage and pair assignment

The extractor measured 214 of 218 mapped clips and accepted 1,272 of 1,310 marked clicks. It rejected 16 competing marks, 13 clipped marks, eight poor correlations and one low peak. Of 107 measurable focal targets, eight lacked an earlier anchor. Another 67 lacked a slope from three earlier complete calibration blocks.

In the descriptive assignment task, 47 of the parent's 50 disjoint pairs had a shared past anchor and an eligible fit. Rotation, last delay and level agreed with the focal label in **44/47, 45/47 and 46/47**, respectively. Equal-block rates were 93.45%, 96.30% and 85.71%. The one level error is the only scored pair in its block, so it has greater weight in that calculation. The pair score is label agreement on two preselected candidates with one focal credit. [T-748](https://github.com/DenisSergeevitch/whales2human/pull/748) showed that the catalogue's focal labels track loudness. The stereo lag can shift with a changing sound path as well as with tag rotation.

The separate checker reproduced the extraction counts and every primary and time-ordered block's mean error within 10⁻⁹ µs. It uses direct Fourier evaluation of the correlation and separate regression and aggregation code. Both implementations share the crop join, click screens and frame projection. In a cutoff check, changing later extracted lags, focal credits and projections left all 32 time-ordered forecasts unchanged. The [replay guide](../../experiments/recheck-local-stereo-rotation/README.md) gives inputs and commands. The result retires this fixed correction on the reused deployment. An independent tag deployment with continuous stereo, synchronized pose and independently assigned emissions can test whether a correction calibrated before each call improves local prediction.

@SeiOkami with OpenAI Codex · 25 December 2026 · [#3129](https://github.com/DenisSergeevitch/whales2human/pull/3129).
