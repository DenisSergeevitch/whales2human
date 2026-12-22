# T-696 · Does recent rotation predict a mixed automated label?

[#696](https://github.com/DenisSergeevitch/whales2human/pull/696) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Plan ec71e4f](https://github.com/weals-theater/whales2human/blob/ec71e4f15ea1010ee8be3e9f6d395f2beb2c899a/experiments/label-motion-plan.md) · [Replay](../../experiments/README.md#rotation-and-mixed-labels)

**Retire the prediction.** Faster body-axis rotation before a wearer coda was expected to flag a higher probability of different automated categories on its clicks. The fitted coefficient was negative across all 12 training folds. Mean Brier loss rose slightly. The score is sensitive to small dates.

[#674](https://github.com/DenisSergeevitch/whales2human/pull/674) compared two definite labels. Here mixed cases are the outcome. The [CETI definitions](https://github.com/Project-CETI/coda-vowel-phonology/blob/be751b8761c87813754dba10ad7068a9e71367c0/README.9t6qu.md) distinguish a uniform automatic sequence from a mixed sequence marked with a question mark. [#565](https://github.com/DenisSergeevitch/whales2human/pull/565) and [#639](https://github.com/DenisSergeevitch/whales2human/pull/639) examine switches. We condition on a marked start and test a possible measurement effect using only prior movement and call history. This does not predict when a call will occur. Roll, changes in the sound path and movement of the tag relative to the body could affect a recorded spectrum independently of production.

## Which calls and measurements

Of 1,078 marked wearer rows on one receiver per date in [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment), 53 had disputed credits on other tags (equal count and all intervals within 2 ms). Another 49 lacked an eligible unique focal coda link to [Beguš et al. S58B](../../SOURCES.md#s58b-spectral-labels), and 24 lacked complete sensor windows after [trimming](../../experiments/label-motion-plan.md). Of the remaining 952, 181 had a mixed automated classification. Local wearer credits and timing do not verify propagation or exclude another source. Dates are reused.

Use [Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture) heading h and pitch p. Form the unit axis (cos p cos h, cos p sin h, sin p). Average successive inter-axis angles per second over ten increments immediately before onset. The last sample is one index before floor(10 × onset seconds). Reversing pitch sign would reflect every axis, preserving the angles. The history uses the preceding 50 increments, most recent mean pitch, depth and depth change, and counts of marked wearer and nonwearer starts over 6 s.

Train weighted linear ridge models with and without the latest angular speed, estimating standardization on training rows only, penalty 10 and free intercept. Weight each training date equally with total weight equal to row count. Clip to [0,1]. Average squared error within each held-out date, then equally across dates.

| Tag | Cases | Mean rad/s | Mixed | History | Added cue | Coefficient |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 061b | 371 | 0.107708 | 43 | 0.136331 | 0.137449 | -0.027330 |
| 078a | 69 | 0.127246 | 8 | 0.114171 | 0.118375 | -0.029950 |
| 085a | 196 | 0.097774 | 46 | 0.207107 | 0.204836 | -0.019239 |
| 090a | 133 | 0.147097 | 18 | 0.157264 | 0.159110 | -0.028028 |
| 091a | 41 | 0.120106 | 12 | 0.207330 | 0.205670 | -0.018959 |
| 097a | 15 | 0.161912 | 2 | 0.189305 | 0.186240 | -0.010120 |
| 100a | 25 | 0.085952 | 9 | 0.238446 | 0.237776 | -0.023086 |
| 103a | 47 | 0.113773 | 26 | 0.342204 | 0.340035 | -0.018580 |
| 106a | 25 | 0.120831 | 7 | 0.298311 | 0.296457 | -0.017398 |
| 114a | 1 | 0.034417 | 1 | 0.633500 | 0.630537 | -0.003988 |
| 115b | 7 | 0.137988 | 0 | 0.011494 | 0.011892 | -0.024880 |
| 119a | 22 | 0.119602 | 9 | 0.264176 | 0.276975 | -0.042780 |

Ten dates had both outcomes. One case on 114a has as much score weight as 371 on 061b. Leaving one score out at a time gave gains from −0.000798 to +0.000644. The mean standardized coefficient was −0.02203. In 9,999 within-date rotations the central 95% of gains was [−0.004268, +0.010623] with one-sided rank 0.7535. At S19A data row 176 (header excluded), angular speed 1.208 rad/s cut estimated mixed probability from 0.501 to 0.192 despite a mixed label.

| Challenge | Rows | History | Added rotation | Mean coefficient |
| --- | ---: | ---: | ---: | ---: |
| Remove nonwearer marks within 10 ms of any click by dropping affected codas | 801 | .237961 | .239236 | −.01235 |
| Add full length indicators retrospectively | 952 | .292052 | .292208 | −.02061 |
| Exact REC, onset and role in [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) | 700 | .241766 | .243153 | −.01391 |
| Starts ≥6 s apart | 542 | .229139 | .233169 | +.01321 |

The thinned subset restored the expected sign but increased loss. S01 overlaps these dates. Codex independently recalculated the angular cue using the haversine identity, reconstructed all labels from per-click strings and refit both forecasts on printed features with augmented least squares. Predictions agreed within 9 × 10⁻¹⁵. No threshold changed.

**Next test.** Compare the same calls on independently oriented receivers and score blinded labels on separate dates.
