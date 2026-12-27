# Does descent pace help forecast the ascent through the same depth band?

26 December 2026 · @SeiOkami with OpenAI Codex · exploratory on spent Dominica tags

A whale that descends faster than on its last comparable dive may also ascend faster through the same 100–200 m band. Compare this forecast with a baseline that already sees the whale's recent ascent motion and previous transit times. [T-1376/#2074](https://github.com/DenisSergeevitch/whales2human/pull/2074) used the same pressure archive for adjacent maximum-depth ranks, [#2394](https://github.com/DenisSergeevitch/whales2human/pull/2394) compared simultaneous companions' vertical pace, and [#2463](https://github.com/DenisSergeevitch/whales2human/pull/2463) compared click pace across the two directions. Here the predictor and later outcome are separate pressure intervals within the same dive. This establishes a movement baseline. No acoustic distinction, caller, recipient or arrival is measured.

## Data and splits

Use S06 v2 pressure and scalar sample rate from Jacobs et al. and the Dominica Sperm Whale Project ([Mendeley](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0). Verify the twelve MATs below against the S06 entries of [inputs.sha256 at the base commit](https://github.com/DenisSergeevitch/whales2human/blob/b03d103cabc09ad190b9404eef9f31bd250adbb5/experiments/inputs.sha256). Each carries the `prh10.mat` suffix except 134a, which has `prh13.mat`. Use the components below for cross-validation. Treat all tags from a nominal date as connected, including omitted tags that link two dates through shared wearers. Components use S19A modal focal IDN per tag (discard zero, 9999, blanks and ties, digest `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`) and #2858's tentative 061a/061c links conservatively. No sampled clock is synchronized across tags.

| Component | Included tags |
| --- | --- |
| A | sw14_106a, sw15_061b, sw16_115b |
| B | sw14_114b, sw15_100b, sw16_134a |
| C | sw14_119b, sw15_097a |
| D | sw15_078a, sw15_085a, sw15_090b |
| E | sw16_103a |

The 114–100–134 chain also includes omitted views 114a and 100a. The 106–061–115 chain includes omitted views 106b, 061a and 061c. Unknown wearer links and shared social conditions can still connect folds. Before freezing this plan I read published outcomes, source and coverage records and identity metadata only. #2074's larger repaired and release-truncated panel had 101 dives on 12 dates. The support for this forecast is unknown. No new or reserved encounters are used, and source samples and case outputs stay private.

## Issue and outcome

Read raw `p` as metres and use index divided by `fs` in seconds. Apply the attachment-inclusive and release-exclusive cutoffs from T-1632's [wear table](https://github.com/DenisSergeevitch/whales2human/blob/b03d103cabc09ad190b9404eef9f31bd250adbb5/experiments/behaviour-labels/deployments.csv) (SHA-256 `a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee`) and the earlier release cutoff where #2428's END differs. Split runs at nonfinite pressure, pressure outside [−5, 2000] m and the fault spans in [#2428's reader](https://github.com/DenisSergeevitch/whales2human/blob/b03d103cabc09ad190b9404eef9f31bd250adbb5/tools/s06.py), widening each published span by one second at both ends, inclusive. No interpolation. Use the median of the current and four immediately preceding samples in the same valid run.

An excursion begins at the first smoothed reading >10 m immediately after ≥5 continuous seconds at ≤10 m: at least `ceil(5*fs)` consecutive samples. A new shallow run confirmed by the same rule ends the excursion, retrospectively at its first sample. Use the navigation signals only in their original order. Let `d100` and `d200` be first samples ≥100 and ≥200 m in the excursion, with `d100 < d200`. After first reaching ≥300 m, the first reading ≤200 m is the issue. Issue once per excursion. Require 60 s of past data within that excursion, with 30/60 s offsets rounded to the nearest sample, ties to even. Exclude the first deep excursion (one reaching ≥300 m) observed after attachment, even if unscorable, and do not take it as history. Start with empty history after a masked gap. Use the immediately preceding ≥300 m excursion with a confirmed shallow return in the same continuous run, its own issue, and observed ascent transit to ≤100 m by 300 s. Abstain if this preceding excursion fails one of those requirements. A missing earlier excursion must never supply a track-level default.

The current target is seconds from issue to first sample ≤100 m, clipped at 300 s. A recorded crossing by 300 s suffices. When there is no crossing, score 300 only if valid samples in the same run extend through the horizon (`ceil(300*fs)` samples after issue). Otherwise record censoring. The issue and features never use later samples or the current excursion's eventual return. Brief reversals after issue remain eligible. Report candidate, issued, censored, clipped and scored counts.

## Comparison and decision

At each issue both models use current 30 s and 60 s upward average velocity (depth decrease divided by actual sample offset), elapsed seconds since excursion start, deepest observed value so far, and previous excursion's descent and ascent transit times in the same band. The added predictor is current descent time `(d200-d100)/fs` minus previous descent time. Expect a positive slope in seconds. For each held-out component fit both ridge models only on the other components. Standardize each column with the training mean and population SD (use 1 for zero SD). Minimize unweighted residual sum of squares plus squared slope norm, with unpenalized intercept. Clip predicted times to [0, 300] s. Calculate each date's paired MAE difference (baseline minus augmented) and give each date equal weight. Report per-date and per-component scores, model slopes and leave-one-component-out deletions from the scored summary. Association can come from current conditions that affect both transits.

Require ≥30 scored dives across ≥6 dates and ≥4 components. Require an equal-date gain ≥2 s, positive fitted added slopes in all folds, and positive gain after each component deletion for the candidate to hold on this panel. Failure with coverage challenges this forecast. Use a secondary displaced predictor, preceding descent time minus the one before it, comparing it with the current descent deviation and baseline on the common subset with two qualifying historical excursions. Use the same fitting and score rules and report coverage independently. The displaced score cannot rescue a failed primary. Report the full private list of forecast misses. The limited groups and known date reuse allow descriptive checks of forecast performance on this panel.

Planned replay and independent check, with Python 3.11+, SciPy and NumPy in single-thread mode:

```sh
python -I experiments/recheck-ascent-transit-history/score.py S06_DIR
python -I experiments/recheck-ascent-transit-history/check.py S06_DIR
```

Independently rebuild transit endpoints and folds from the pinned source, refit using augmented least squares, and check feature and issue invariance when the record is truncated immediately after each issue.
