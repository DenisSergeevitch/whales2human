# T01 · Does a fast opening predict more rhythmic pitch?

Owner @SeiOkami with OpenAI Codex. Exploratory extension of [T01](../theories/current/dive-intention.md)
and [W02](../discoveries/dive.md). Many of the same dates appear in
[#18](https://github.com/DenisSergeevitch/whales2human/pull/18) (acceleration magnitude),
[#30](https://github.com/DenisSergeevitch/whales2human/pull/30) (pitch angle) and
[#76](https://github.com/DenisSergeevitch/whales2human/pull/76) (stroke onset at rest).
Test the **fraction** of pitch variation in a fixed band during ongoing motion.
A regular swim could concentrate variation there without changing mean angle or overall vigor.
This proxy does not identify fluke strokes or require departure.

Before scoring I saw the launch results, open PR summaries (including attribution issues
in [#71](https://github.com/DenisSergeevitch/whales2human/pull/71)), file schemas, example
annotation rows and counts per tag. No pitch traces or scores for this endpoint inspected.

## Freeze

- Use [Jacobs et al. S06 v2](../SOURCES.md#s06-depth-and-posture), 10 Hz p and pitch,
  and Assayag et al. [retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  (SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856).
  One recorder per development date, most nonfocal marks of at least five clicks among
  launch sensors: sw106a, 114b, 119b, 061b, 078a, 085a, 090b. Leave each date out.
  Exclude the six spent dates. Score sw103a (12 April 2016) once after freezing code,
  training on development only. This is a separate date, already studied by other PRs.
- Caller is a local nonwearer mark (Focal 0, Whale >1), recipient the instrument wearer.
  Require four finite positive gaps. Freeze at the first 10 Hz tick at least 20 ms
  after click five reaches that tag. Fast = first four gaps sum to <0.5 s.
  Reject competing annotated clicks within 2 ms of any of the five (same tag, any
  other row, arrivals through issue). Reject a possible echo if another mark began
  within the preceding second and matches the first four gaps within 2 ms each.
  No future click, call length beyond five or missing reply informs the forecast.
  Keep the first eligible issue, then wait at least 11 s before accepting another.
- Require finite history for 30 s, finite follow-up through 11 s and W02 release
  stops (30 s before flags in dive.py). A tick i denotes i/10 s. Intervals below
  are half open, relative to issue. For each 10 s pitch window in degrees remove
  the least squares line. Define R = power at Fourier bins 2,3,4 (0.2–0.4 Hz)
  divided by power at bins 1 through 50, using squared magnitudes, no taper.
  Abstain if detrended RMS in [-10,0) is below 0.5 degrees. If output is flat
  (RMS < 1e-8 degrees) set R to zero. Predict R in [1,11).
- Rival: both whales are in the same activity and the wearer's movement is already
  rhythmic. Baseline predictors are R and log(1 + detrended RMS) in each of
  [-30,-20), [-20,-10), [-10,0), mean pitch in [-10,0), last depth, depth
  change over the last 10 s (last minus first sample), and counts of marked
  focal and nonfocal starts in the 30 s before click one. Add only the fast flag.
  Fit ridge with unpenalized intercept, standardized on training rows (population SD,
  constant scale 1), sum of squared errors + 10 times sum of squared slopes.
  No clipping. Positive fast slope expected. Compare mean squared errors within
  date, then average dates equally. Print all locators, forecasts and misses
  (added error > baseline) on request.
- Require 40 cases across four development dates with at least ten of each tempo
  overall, and ten cases including both tempos on transfer. Insufficient support
  makes that stage inconclusive. Retire the forecast if either supported stage
  fails to reduce error by 5% or the full development fast slope is nonpositive.
  Candidate only if both pass, development gain stays positive after refitting
  without the largest date, one-sided whole-date sign-flip fraction <=0.05 and
  gain beats 95% of 999 within-tag cyclic shifts of tempo (refit, seed 0).
  Otherwise inconclusive. Also report date-by-date losses, influence and errors.
- Challenge attribution by rescoring the same predictions where the median of at
  least three valid first-five IPIs (0 < ms < 10) differs by >0.10 ms from the
  median of the last five prior valid focal call medians, each computed on five
  clicks completed before cue onset. No new identity claims. Separately exclude
  cues with the last R already above the preceding R. A reversal blocks promotion.
  Check selected counts and scores independently. No threshold search.
- Run `python -I experiments/pitch_cycles.py ../retag.csv ../S06 --details`,
  then add `--transfer` for the separate date. Retain exclusions, failures and
  all plan changes. Blind waveform assignments and new paired tags would be needed
  to test a response rather than an association with annotation labels.
