# T-681 · Does a start between two codas predict more spectral drift in the second?

[#681](https://github.com/DenisSergeevitch/whales2human/pull/681) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Plan 846a763](https://github.com/weals-theater/whales2human/blob/846a7630c22df44d8a5d1b3a8863c567218de727/experiments/shape-return-plan.md) · [Replay](../../experiments/README.md#intervening-starts-and-spectral-drift)

**Retire this directional forecast.** We expected greater change between clicks 1 and 3 of a wearer coda when another role had started since the wearer's previous opening. On 387 pairs, adding that cue to the prediction at click 2 changed date-mean absolute error from 0.0282608 to 0.0282622. This difference is tiny. The stronger challenge to the hypothesis is that the fitted effect ran in the opposite direction in all 11 training folds.

## Sample and alternatives

We measured shape even when the largest peak or label stayed the same. [#327](https://github.com/DenisSergeevitch/whales2human/pull/327) forecast a peak, [#445](https://github.com/DenisSergeevitch/whales2human/pull/445) a category between codas, [#565](https://github.com/DenisSergeevitch/whales2human/pull/565) studied direct interference and [#639](https://github.com/DenisSergeevitch/whales2human/pull/639) a fourth-click switch. Geometry and the wearer's own rhythm could affect received shape. Recurrent animals, travel paths and reflections remain unresolved.

Take one receiver per date in [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment). Among 1,078 wearer B rows, 1,066 pairs were consecutive within a date. We excluded 157 with starts outside 1–12 s, 45 with disputed wearer assignments on another tag (equal length, all gaps within 2 ms), 54 missing valid spectral triplets and 17 lacking depth history. Of 793 left, 406 had another marked nonwearer click from 100 ms before the second opening through 100 ms after click 3. Conditioning on the absence of such a mark uses future information. We report a separate analysis retaining them. These are partial annotations. A recorded nonwearer start cannot establish a particular sender, reception or response.

In the remaining 387 pairs, 147 had a marked nonwearer start strictly between the two B starts. Ten dates had both exposures. We linked the first three [Beguš and Sprouse S182C](../../SOURCES.md#s182c-click-spectra) spectra of both codas by coda and click number. At each click normalize the nonnegative 2–16 kHz vector to sum one. The target is **one minus cosine similarity** between clicks 1 and 3 of the second B coda.

## What was known at click 2

Use distance and time between clicks 1 and 2 of the current and previous coda, previous 1–3 distance, elapsed time between starts and ten prior 10 Hz depth samples averaged just before return ([Jacobs et al. S06](../../SOURCES.md#s06-depth-and-posture), ending immediately before sample floor(10 × start)). Add the intervening-start indicator to that history. Both linear ridge models use training-only weighted standardization, an unpenalized intercept and penalty 10. Dates have equal total training weight summing to the training size. Clip predictions to [0,1]. Average loss per held-out date, then across dates.

| Held-out tag | Pairs | With start | History | Added start |
| --- | ---: | ---: | ---: | ---: |
| 061b | 121 | 48 | .018755 | .019074 |
| 078a | 28 | 14 | .014702 | .014173 |
| 085a | 80 | 32 | .014476 | .016374 |
| 090a | 73 | 18 | .022053 | .022589 |
| 091a | 20 | 11 | .021630 | .021418 |
| 097a | 6 | 4 | .030343 | .030131 |
| 100a | 12 | 5 | .040759 | .038553 |
| 103a | 14 | 5 | .059169 | .057933 |
| 106a | 17 | 5 | .044550 | .045729 |
| 115b | 3 | 3 | .007881 | .007134 |
| 119a | 13 | 2 | .036551 | .037775 |

The mean standardized coefficient was −0.005244. On S19A rows 3226 and 3228 (one-based data rows), the observed distance reached 0.67448. The cue lowered an already short forecast from 0.53652 to 0.52115. The range of score gains when omitting one date score was −0.000222 to +0.000188. With 9,999 within-date rotations of the cue, the central 95% of gains was [−0.000736, +0.000272] with one-sided rank 0.1728. No 2% improvement or positive coefficient survived the primary test.

| Challenge | Pairs | History | Added start | Coefficient |
| --- | ---: | ---: | ---: | ---: |
| Include nearby marks | 793 | .024765 | .024904 | −.00345 |
| Shift nonwearer starts +2 s | 387 | .028261 | .028647 | −.00382 |
| Opening gaps within a factor of 1.1 | 302 | .026198 | .025781 | −.00401 |
| Both rows have exact REC, onset and role in [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues) | 319 | .025259 | .025187 | −.00474 |
| Disjoint pairs with return starts ≥5 s apart | 259 | .034819 | .033775 | −.00846 |

The thinned subset improved by about 3% with a negative coefficient. That secondary result does not rescue the stated direction. S01 shares observations. Codex independently computed all selected cosine distances from unnormalized bins, checked the exposure from source rows, and refit with augmented least squares on the printed features. Predictions agreed within 2 × 10⁻¹⁵. This verifies scoring on the selected cases. No thresholds changed after scoring.

**Next test.** Use new localized encounters with source angle measured independently and match prior spectral movement before forecasting.
