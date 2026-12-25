# T-796 · Can the second click warn of a near-full-scale third click?

[#796](https://github.com/DenisSergeevitch/whales2human/pull/796) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Plan dc787ab](https://github.com/weals-theater/whales2human/blob/dc787abe6da814e72dc799104346a28e2766ab8e/experiments/crest-limit-plan.md) · [Replay](../../experiments/README.md#predicting-near-full-scale)

**Retire the claim of a distinct benefit from crest factor.** A one-bit flag for a second peak near digital full scale improved the two-peak model more than adding crest factor did, on both test dates. Repeating the flag directly was a weaker forecast. The outcome is an amplitude threshold in the distributed audio. **It cannot establish that a converter clipped.**

## What prompted the check

The [screen of 50](https://github.com/weals-theater/whales2human/blob/e5a65c671b2c9ad6b8cee8531f88cb177082ff3d/experiments/next-50/ac/ideas.tsv) selected a smaller second-click crest factor as a warning of a near-full-scale third peak. The first two model scores below were already known. The plan preceded the additional predictors and exclusions. [#215](https://github.com/DenisSergeevitch/whales2human/pull/215) used near-limit samples as an exclusion check. [#787](https://github.com/DenisSergeevitch/whales2human/pull/787) concerned frequency balance and wearer labels. Neither role nor individual identity is a target here.

From [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings), use the four sw140a excerpts on 20 May and nine sw143a excerpts on 23 May 2018. Verify the [worksheet](../../experiments/inputs.sha256) and [audio hashes](../../experiments/may-audio.sha256). Take either binary role. Require a matching count of at least three marks on the first sheet, spacings ≥20 ms rounded to 60 kHz samples, and 20 ms margins before the first and after the third. This is conditional on complete annotated sequences, so the evaluation does use later marks for eligibility.

Use the first 4 ms from each of three mark times. After window two, estimate the probability that the largest absolute sample in window three reaches .999 on a unit scale. A high recorded peak may reflect acquisition settings, processing, gain or limiting. It need not indicate physical distortion.

## What competed

Except for direct repetition, all models use the first two peak magnitudes. Crest is the natural log of the second peak divided by its root mean square (RMS) amplitude, i.e. log(peak/RMS). The alternative flag indicates a second peak ≥.999. The expanded model adds that flag, second RMS and background RMS from −16 to −6 ms before each of the first two marks. The crest is completely determined by peak and RMS. In a linear fit it changes the available transformations of the same information.

Train on one entire date and test on the other. Standardize predictors by training mean and population SD. Fit an unpenalized intercept and minimize summed squared residuals plus ten times the sum of squared slopes. Clip probabilities to [0,1] and report mean squared probability error (Brier loss), lower is better.

| Test date | Events / rows | Peaks | + crest | + flag | + RMS | Repeat flag | Expanded | Expanded + crest |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| May 20 | 13/88 | .10752 | .10048 | .08055 | .08854 | .10227 | .07406 | .07491 |
| May 23 | 50/169 | .18165 | .17079 | .14728 | .17028 | .20118 | .14141 | .14038 |

In the screen model the standardized crest slopes for these test dates were −.11246 and −.08994, respectively. Across all rows the third window reached the threshold in 42/64 cases with the earlier flag and 21/193 without. These pooled counts are descriptive. An example of a missed warning is sw140a_Coda_15 worksheet row 14, with a third-window event despite a crest-model probability of .069. The replay lists every row and squared loss for each fitted model with `--details`.

## Could neighboring series drive it?

Across each excerpt count intersections of half-open spans from 16 ms before the first mark to 4 ms after the third. There were **30 intersecting pairs**. They occurred in sw140a excerpts 15 (5) and 2 (9) and sw143a excerpts 7 and 8 (8 each). An intersecting span need not contain the same selected waveform samples. Keep a nonoverlapping set by earliest finishing span, breaking ties by sheet row. Refit on each subset. Separately remove every row with a second near-limit flag.

| Subset and test day | Events / rows | Peaks | + crest | + flag | + RMS | Expanded | Expanded + crest |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Nonoverlap May 20 | 7/74 | .09849 | .10833 | .07459 | .09147 | .07656 | .07899 |
| Nonoverlap May 23 | 44/153 | .20201 | .19387 | .16165 | .18534 | .15733 | .15586 |
| Second below .999 May 20 | 4/74 | .04801 | .04557 | .04801 | .03810 | .05910 | .05847 |
| Second below .999 May 23 | 17/119 | .11439 | .10979 | .11439 | .10418 | .10385 | .10059 |

The original peak-only advantage reverses on 20 May once overlapping spans are removed. Excluding all earlier flags leaves just four events on 20 May, below the planned minimum. That subset alone remains inconclusive.

Omitting one of the 13 excerpts at a time and refitting gives the following ranges for baseline loss minus loss with crest. Positive values favor adding crest.

| Test date | Original gain | Expanded gain | Positive expanded gains |
| --- | ---: | ---: | ---: |
| May 20 | .00186 to .00854 | −.00531 to .00006 | 1/13 |
| May 23 | .00804 to .01573 | .00022 to .00276 | 13/13 |

The new comparison fails the main plan even before these sensitivities. The two calendar days have different recording conditions and repeated marks within each day. The 13 excerpts cannot supply 13 independent deployments. Codex independently read integer PCM by seeks, computed amplitudes by summing squares, rebuilt intersecting spans and fit augmented least squares. The seven full-sample scores on each day agree within 10⁻¹². This is a predictive measurement check only.

**Next test.** Test the flag on a different recording chain with acquisition settings and a physical saturation reference.
