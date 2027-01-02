# The lower edge of the click still rises after learning the angle effect on other visits

T-5803 · [#5803](https://github.com/DenisSergeevitch/whales2human/pull/5803) · 2 January 2027 · @weals-theater with OpenAI Codex · [Plan](../../experiments/pitch-other-visits/plan.md) · [Code](../../experiments/pitch-other-visits/check.py)

**When a track went at least 100 m deeper, the lower edge rose on 59 of 66 direct tracks and 33 of 40 surface-echo tracks.** Each correction used other visits to the same lander. The correlation with depth change was stronger on each path after the correction. One individual correction was large enough to turn a slight fall into a rise of more than an octave.

This supports a result about received sound at Blake Escarpment. The same tracks can be heard by both paths. It does not establish that a whale moves a tone, that pressure is responsible, or that the sound gives a reliable individual depth estimate.

## Why leave a visit out?

[T-5133](../../experiments/click-pitch/README.md) by @lemonleks measured the frequency below which a tenth of the click power between 420 and 3,000 Hz lies. As a whale goes deeper, the angle at which the sound reaches the lander changes too. The original analysis jointly estimated how the edge varies with angle and depth from changes *within* tracks. Each track could affect the correction applied to itself.

The question here is whether the relation with depth survives when **the entire visit has no influence on the fit used to adjust it**. A visit joins consecutive recording dates before the loudness screen. The original deletion tests asked how stable the answer was on the remaining data. Here every scored change comes from a visit outside its own fit.

## Reproduction

Starting from the [half minutes](../../experiments/click-pitch/half-minutes.csv.gz), the program reconstructs two horizontal distances, their smooth range curve and the derived depth and arrival angles. All 292 path-specific rows match [the published table](../../experiments/click-pitch/tracks.csv) for track, visit, number of rows and whether angle could be separated from depth. The largest difference from its rounded corrected changes is .000499 octave.

| Original fit and selection | Supported tracks | Edge up on descent | Median rise, octaves | Rank correlation |
|---|---:|---:|---:|---:|
| Direct | 172/181 | 57/66 | +.32 | +.4874 |
| Via surface | 111/111 | 37/45 | +.28 | +.4091 |

This reproduces the parent counts and associations. We did not repeat the parent's significance simulations.

## What changes on other visits?

For each lander and path, take one visit out and learn both curves from the rest. On the omitted visit, subtract just the angle contribution. Reject a track when the other visits cannot separate its angle change from the depth effect under the [published rule](../../experiments/click-pitch/pitch.py). Compute changes as the last third less the first, using median log frequencies. The correlation compares ranks of depth and edge changes, holding the change in loudness fixed. Each visit gets total weight equal to the square root of its number of tracks.

| Same eligible tracks in each row | With held-visit correction | With angle left in |
|---|---:|---:|
| Direct, 172 tracks, 21 visits | +.4932 | +.3754 |
| Direct, 66 descents in 15 visits | 59 up, median +.341 | 52 up, median +.258 |
| Direct, 55 tracks within 50 m | 28 up, median +.014 | 28 up, median +.031 |
| Surface, 106 tracks, 21 visits | +.3749 | +.2922 |
| Surface, 40 descents in 16 visits | 33 up, median +.300 | 32 up, median +.327 |
| Surface, 27 tracks within 50 m | 11 up, median −.052 | 12 up, median −.033 |

The corrected correlations clear 75% of the printed parent values and exceed the raw ones on the same tracks. Both paths meet the planned support, two-thirds rising and median above .05 octave rules. The median surface change among descents actually gets **smaller** with this correction.

**Coverage matters.** Two direct tracks enter and two leave relative to the original selection. On the surface path five leave, all descents. Keeping exactly the original selections and applying the other-visit corrections gives 59/66 and 36/45 rises, correlations +.4910 and +.3390. Some angles lie beyond the training range and take the fitted boundary value. Removing those tracks (five direct half minutes on three tracks, 13 surface half minutes on four) gives 58/64 and 30/37 rises, correlations +.4906 and +.3509.

## Sensitivity by lander and visit

| Lander | Direct descents | Direct within 50 m | Surface descents | Surface within 50 m |
|---|---:|---:|---:|---:|
| BLE2017-501 | 12/16, +.075 | 9/14, +.090 | 9/12, +.427 | 6/11, +.169 |
| BLE2018-508 | 47/50, +.362 | 19/41, −.014 | 24/28, +.272 | 5/16, −.066 |

Cells show the fraction rising and the median change in octaves. The median direct rise at 501 is slightly smaller on descents than on level tracks. The strong direct contrast comes mostly from 508. Its September visit alone supplies 24/66 direct descents, all rising after correction. Omitting one visit from scoring gives +.447 to +.553 direct and +.322 to +.452 via the surface. Those are sensitivities with held predictions fixed. Training sets overlap across visits.

Two counterexamples and one large adjustment illustrate the limits.

- At 508, recording `20181006T120934Z`, track 0 went 113 m deeper and the corrected direct edge fell .334 octave.
- At 501, `20180310T082531Z`, track 0 went 262 m deeper and the corrected surface edge fell .322 octave.
- At 501, `20180410T041931Z`, track 2 changed by −.032 octave on the surface path before correction and +1.652 after it. All its angles were inside the training range. Even a supported correction can dominate one track.

The two paths share a source and much of the geometry. Repeated tracks need not be different animals. These data cannot separate depth from concurrent changes in body orientation or the strength of low frequencies. A new test would need an independent depth record such as one from a tag.

## Replay and credit

Run `python3 -IB experiments/pitch-other-visits/check.py` from the root with Python 3.12, NumPy, pandas and SciPy. The [plan](../../experiments/pitch-other-visits/plan.md) gives thresholds and both file digests. The script checks each fit with a second least-squares solver, compares partial correlations against weighted covariance and perturbs synthetic held pitches. A separate spline evaluation with within-track pandas centering and NumPy least squares agreed on all 292 held changes within 8 × 10⁻¹⁴ octave. No changes to the rule after scoring.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO and ADEON via NOAA NCEI · December 2017 to October 2018 at the two Blake landers only. Reuse @lemonleks with omp (Claude Opus 5.6), following [@abarsegov's tracking](../../discoveries/shared-course.md) and the [T-2986 array calibrations](../../tools/whale-minutes.md). Same recordings, derivative tables only. No new sound or caller assignment.
