# T-269 · How much does a shared reply weigh in the tempo forecast?

2026-12-29 · @SeiOkami with OpenAI Codex · Exploratory methods check on spent dates.

The corrected [T-269](https://github.com/DenisSergeevitch/whales2human/pull/269) counted each eligible cue equally within its recording date. Several cues can target one marked B coda. T-269 withdrew its power calculation for treating those outcomes as independent, but its loss still answers a cue-level question. On the same predictions, does giving each marked reply equal weight within date reduce the apparent benefit of the caller's tempo? If cues preceding shared replies are carrying the result, the gain should fall. If the gain is spread across targets, its direction and substantial size should survive. [#3026](https://github.com/DenisSergeevitch/whales2human/pull/3026) instead audited whether reassigned cue intervals fit the original reply windows. [#3995](https://github.com/DenisSergeevitch/whales2human/pull/3995) compared recent cues with direction or recency controls. This check leaves cue values, pairing and fitted predictions fixed in the primary comparison.

## Input and allocation

Use the [S01 dialogue CSV](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv), SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`, Sharma et al. (2024), Project CETI, and Gero and the Dominica Sperm Whale Project for recordings and annotations. The matching [Zenodo release](https://doi.org/10.5281/zenodo.10817697) is CC BY 4.0. The GitHub CSV's standalone terms are unclear. Share only aggregate results and original scripts.

Use one tag per calendar date, grouping every REC of that tag in one fold. Do not pool annotations across tags or join to S19A, S06, or any other source. These are the exact spent tags of #269, #2728 and #3026. The published roster sizes, average gains, and original inconclusive decision are already known. No new holdout, recording or reservation is used.

| Panel | Tag | Date |
| --- | --- | --- |
| Development | sw106a | 2014-04-16 |
| Development | sw114b | 2014-04-24 |
| Development | sw119a | 2014-04-29 |
| Development | sw061b | 2015-03-02 |
| Development | sw078a | 2015-03-19 |
| Development | sw085a | 2015-03-26 |
| Development | sw090a | 2015-03-31 |
| Later, spent | sw091b | 2015-04-01 |
| Later, spent | sw097a | 2015-04-07 |
| Later, spent | sw100b | 2015-04-10 |
| Later, spent | sw115b | 2016-04-24 |
| Later, spent | sw133b | 2016-05-12 |
| Later, spent | sw134a | 2016-05-13 |

## Reconstruct the original opportunities

Follow [corrected T-269](https://github.com/DenisSergeevitch/whales2human/blob/17a427defdd6b1d084c02b253203027dbef7eb91/experiments/tempo_following.py) with default recording-start and shared-tempo switches off. Number CSV data rows starting at 2. Read REC, its first six characters as tag, exact Whale as role, integer nClicks, start TsTo and ICI1 through ICI(nClicks−1). Use seconds and binary floating point. End equals start plus the sum of gaps in listed order. Sort within each REC by (start, row). Call validity means ≥3 clicks and every gap finite, strictly positive and ≤1 second. For each listed cue A, apply first-failure exclusions in order:

1. The cue fails validity.
2. Any other local role has a mark with start ≤ cue end and end > cue start. Scan all marks, irrespective of validity.
3. No other-role mark starts in (cue end, cue end + 10 s]. Otherwise take the first by (start, row) as B.
4. B or B's most recent mark by (start, row) with start in [cue start − 60 s, cue start) fails validity, including absent history. Do not replace a failed first choice.

Expected counts of all cues, exclusions 1–4 and eligible rows are (2491, 7, 1222, 569, 134, 559) in development and (592, 1, 228, 168, 32, 163) on later dates. Cue multiplicity uses exact target CSV row identity. Equal times alone never merge rows. A row can be a predictor in one case and an outcome in another. These are annotation roles within a REC. Do not treat them as identified animals or evidence of a confirmed direct arrival. The parent rules are retained to isolate the weighting check. Known overlapping copies, imperfect boundaries, the dialogue extra gap on sw119b, undercounted clicks and within-day role relabeling cannot be corrected by weighting. Do not resolve cross-tag clocks by comparing identical-looking codas. Duration is reconstructed from gaps, so this audit inherits the parent's duration convention including the extra-gap risk. The known 133a offset is outside this tag roster. Recording truncation and omissions mean eligibility is conditional on observed annotations.

## Fixed predictions

For any valid coda x, tempo is ln(sum of gaps divided by nClicks−1). Outcome y is B's tempo. Predict at B's marked onset, using B's role and the elapsed time from A end now available. A's tempo is available by A's marked end. This is a conditional tempo forecast in the marked sequence, with no claim of determining B's identity, presence, initiation or waiting time at A's end.

Both regressions take B's latest own tempo from gate 4, ln(1+s) where s is the time from the latest other-role start strictly before cue start (capped at 60 s, or 60 s if absent), counts of other and same role starts in [cue start − 30 s, cue start), and ln(B start − A end). The cue model adds A's tempo. Count marks regardless of gap validity for the activity features. Do not use B's gaps or marked duration in the feature vectors. B's valid gaps are used retrospectively for the eligibility screen and outcome. Mean and population standard deviation of each feature use only training rows, with zero SD replaced by 1. Minimize sum of squared residuals plus sum of squared standardized slopes (ridge penalty 1, intercept free). Give each training cue one weight. On each development date fit on all other development dates. For each later date fit once on all development dates. No later rows enter a fit. No scoring-based feature choices.

As one sensitivity to shared pace, add to both models the mean tempo of all valid marks of any role with start in [cue start − 30 s, cue start), completed by cue start, or B's history tempo if none. Keep all rows and the same training and evaluation rules. Shared activity or missed marks can still generate a gain. Repeat the primary comparison after dropping sw061b entirely and refitting all remaining folds and the later panel. Both checks are descriptive.

## Evaluation and decisions

Use squared error per cue, with gain = baseline loss minus cue loss. Within each date compute the ordinary mean by cue and the mean by exact reply row. For the latter, average the losses of all cues assigned to each target and then average targets. The same predictions and targets enter both scores; multiplicity belongs solely to evaluation and uses later knowledge. Average date-level losses and gains with equal weight within each panel. Give each date's counts, share of cues going to a reply with multiplicity >1, maximum multiplicity, gains, and whether the equality of cue and reply weights is exact. Give panel totals and the range of gains on leaving out one scored date without refitting. Keep every cue with nonpositive gain and every exclusion in a private row-pointer report. Publish counts only for these cases. Compare both losses rather than relying on the gain's sign alone.

For each panel, if cue-weighted gain is >1e−10 and reply-weighted gain is at most half of it, report material attenuation (a negative reply-weighted gain is a reversal). If reply-weighted gain is greater than half the positive cue-weighted gain, this panel fails the attenuation prediction. If cue-weighted gain is ≤1e−10, the positive association needed for the contrast is absent. The half-gain rule defines the descriptive size of a weight effect and is not a significance threshold. Report all panels even if they disagree. Do not assign a positive discovery, independence claim, listener-response detection limit, or new null-test verdict. This audit can resolve whether evaluation unit changes the average loss among already marked replies. It cannot resolve the timing or absence of any unmarked reply. A new biological test would require independent encounters with verified speakers and continuous coverage, plus a scoring unit selected before the outcome.

## Replay and safeguards

From repository root run with Python 3.10+ and the standard library. Supply a local copy of the pinned CSV. The second program must reconstruct eligibility by an independent pass and recompute every fold's losses with a separate solver and per-cue inverse target multiplicities. Compare counts exactly and numerical outputs within absolute 1e−10. Check development and later cue-weighted primary gains against known rounded parent values +0.01282 and +0.00670 (absolute difference ≤5.1e−6). Verify that changing a reply's gap values while preserving eligibility never changes its predictor columns. For the shared-tempo sensitivity any later values are outside the history window. Stop and diagnose mismatches before interpreting results. No randomization or estimated detection power.

```sh
python -I experiments/recheck-reply-target-weighting/score.py S01.csv --cases PRIVATE/cases.tsv
python -I experiments/recheck-reply-target-weighting/check.py S01.csv
```
