# Plan · Is the 1+1+3 rate higher below the surface?

Frozen before scoring any S19A/S06 coda counts by depth. Owner: @SeiOkami with Codex. This is a sensitivity audit of already examined Dominica dates, not a replication or a claim about whale choice.

## Question and rivals

Does the observed rate of focal `guy_coda_type == "1+1+3"` codas per tag-on second differ between the surface and submerged depth bands, and can depth-linked table listing or truncated tag exposure account for it? The fixed direction is a higher listed 1+1+3 rate at 2–200 m than at 0–2 m, with a practically notable rate ratio of at least 1.5. This direction is an audit target, not a prior biological result. The main rival is a constant true type rate combined with depth-dependent listing, attachment/recording effort, or censoring. A second rival is a depth association in overall coda activity rather than in this coda type.

## Inputs and prior use

Use the pinned S19A retag table (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`), the 22 locally staged S06 v2 files listed here: `sw14_106a/b`, `sw14_114a/b`, `sw14_119a/b`, `sw15_061b`, `sw15_078a/b/c`, `sw15_085a`, `sw15_090a/b`, `sw15_091a/b`, `sw15_097a`, `sw15_100a/b`, `sw16_103a`, `sw16_115b`, `sw16_133a`, `sw16_134a`, and the T-1632 [tag-on interval table](behaviour-labels/deployments.csv) (SHA-256 `a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee`). S06 SHA-256 pins are in [the S06 input manifest](behaviour-labels/inputs.sha256); staged copies match all 22 pins. S06 v2 is CC BY 4.0. S19A has no separate data licence identified; publish only aggregate derived results, no source rows, call times, or sensor traces.

All dates are exploratory and spent. Closest work: #1653 measured depth-dependent table listing, with 23/305 surface calls and a per-exchange range of 0–.48. #1992 proposed 23/263 with mean .35 and range 0–.50; the other bands were unchanged in that proposal. #1339 tested coda length against depth, and #1783 tested vowel acoustics against depth. #1632 and the sensor-fault censoring check in #1871 motivate using only genuine tag-on exposure; #1632 warns that 115a is unusable and 090b's end after its last genuine deep dive is not on-whale exposure. This test asks whether the listed rate of one named rhythm type is robust to those ascertainment and coverage limits; it cannot identify true production rates when both tables miss calls.

## Frozen sample, clock, and censoring

Use every focal S19A row (`Focal == 1`) with nonmissing date to define a tag-date opportunity; numerator rows have exact `decision_tree_coda_type == "1+1+3"`. Exclude target rows marked as credited to two wearers (`overlap_pair == 1`) and duplicate canonical target rows with the same `Tag`, normalized date, `TsTo`, click count, and click-interval vector. Date normalization parses numeric and Hebrew date spellings to the same calendar date. Map each Tag to its named S06 file; use S19A `TsTo` as elapsed file seconds and S06 `p` at the corresponding sample time. Do not interpolate across missing or nonfinite depth samples. Use each S06 file's own `fs`; a one-second exposure bin is valid only with at least 80% finite depth samples, and its depth is their median.

Exposure is the intersection of valid depth bins and the tag-on intervals in the published T-1632 `deployments.csv`. Omit a tag-date unless it has at least 60 valid on-whale seconds in both the 0–2 m and 2–200 m bands. Assign each coda by its onset depth. Exclude 115a. For 090b, remove exposure and codas from its last genuine deep dive onward, following the tag-on censoring rule in T-1632. For every remaining continuous valid on-whale depth segment, trim the first and last 60 seconds before assigning exposure or codas; report trimmed seconds and codas separately. Leave 2–200 m as one band to match the listing table; keep 200–400 m as a descriptive sensitivity band only, and exclude >400 m because #1653/#1992 found no usable listing there.

## Measures and frozen verdict

For each eligible tag-date and each band, report `1+1+3 codas / valid on-whale seconds × 3600`. The first committed plan specified the equal-date mean of the within-tag-date difference in hourly rates (2–200 m minus 0–2 m). Average tags within date, then weight each date equally for that point estimate. For the 95% t interval, join dates no more than three days apart and use the encounter means. The pooled rate ratio is descriptive. The observed-rate screen calls for a positive equal-date mean, an encounter interval excluding zero and a pooled rate ratio of at least 1.5. Report the date contrasts and leave out each encounter once.

Show two listing sensitivities, using the merged #1653 surface range of 0–.48 and the proposed #1992 range of 0–.50, with .53–1.00 at 2–200 m. Under the stipulated assumption that these exchange-level shares apply to individual focal codas of all types, `RR_true = RR_listed × q_surface / q_submerged`. Both stress tests contain 1. The corrected individual surface rate has no upper bound at the zero endpoint. Exchanging these shares for true detection probabilities would require independent evidence, and both tables can miss the same calls.

## Replay and adverse rule

### Dated amendments and run history (2026-12-23)

The verified S19A header has `decision_tree_coda_type` as the exact `1+1+3` label field; `guy_coda_type` uses a different naming scheme. Replace the label field in the inclusion rule with `decision_tree_coda_type == "1+1+3"`. S19A `Tag` values (for example `sw061b`) omit the year prefix and underscore used by S06 filenames (for example `sw15_061bprh10.mat`). Resolve only a unique suffix match after removing `swYY_` and `prh*`; abstain on ambiguous/missing matches. This is a schema/mapping correction, not a result-based rule change. The earlier first scorer invocation returned zero eligible rows due to this mismatch and did not score any cases. Continue with the same date groups, depth bins, exposure gates, and verdict rules above.

The pinned `sw16_134aprh13.mat` reports `fs = 12.5 Hz`, while the other staged files use 10 Hz. Generalize the per-second depth bin to exactly `round(fs)` samples and require at least 80% finite samples in that bin; index seconds using the file's own `fs`. This preserves the planned one-second exposure and 80% support rule without dropping a tag based only on sampling frequency. A scorer attempt stopped at this schema check before producing any result.

S19A `Date` also contains Hebrew month names `מרץ` and `מאי`. Normalize these to calendar months 03 and 05 before parsing day-month-year dates, exactly as planned for numeric/Hebrew duplicates. A later scorer invocation emitted one exploratory line and then stopped on the Windows console encoding error; do not use that partial output. The complete score below uses the corrected date normalization and writes ASCII-only output.

Before using rates, correct the risk set: every focal S19A tag-date with a matched sensor file and sufficient valid exposure is eligible, including tag-dates with zero `1+1+3` calls. Count only exact `decision_tree_coda_type == "1+1+3"` rows in the numerator. The first complete run mistakenly created tag-date rows only from target-type calls, omitting zero-count exposures; treat all of its output as exploratory and replace it with this exposure-defined risk set. This correction is based on denominator logic and is not selected by the observed direction.

The listing sensitivity arithmetic is a ratio of corrected rates: `RR_true = RR_listed × q_surface / q_submerged`, not a division of the rate ratio by either share alone. Using the proposed #1992 surface per-exchange interval `q_surface = 0–0.50` and unchanged #1653 2–200 m interval `q_submerged = 0.53–1.00`, the envelope is `[0, RR_listed × 0.50 / 0.53]`; a zero lower surface share makes the *individual corrected surface rate* unbounded, while the rate-ratio lower endpoint is zero. This exchange-level calculation remains a unit-mismatched sensitivity, not a coda-level estimate or identification. The earlier wording that called the rate-ratio envelope itself unbounded was incorrect; do not use it.

After the first complete run, the implementation reported the equal-encounter point estimate as primary. That was a change of weighting from the first committed equal-date point estimate. The encounter-level t interval itself was specified in the first plan and is centered on the encounter mean.

The independent checker must recalculate counts from source locators and independently verify the S06/S19A/deployment hashes. Final commands from the worktree root, with source inputs outside the checkout:

```sh
python -I experiments/s46_depth_rate.py --s19a "$DATA/retag.csv" --s06-dir "$DATA/S06" --details
python -I experiments/s46_depth_rate_check.py --s19a "$DATA/retag.csv" --s06-dir "$DATA/S06"
```

The independent checker is a separate implementation that reads the source locators directly and checks the input hashes. The commands above replace the original unimplemented self-check/checker names.

Stop with a negative or unresolved verdict if exposure coverage removes a date, clock/censor decisions change the direction, the observed contrast fails its fixed threshold, or the listing-bound interval includes the null. Never call this result independent of prior S19A/S06 studies or identify true call production from table listings alone.


### Review correction (2026-12-24)

[Review 6488414602](https://github.com/DenisSergeevitch/whales2human/pull/2009#pullrequestreview-6488414602) restores the equal-date point estimate from the [first plan commit](https://github.com/SeiOkami/whales2human/blob/7fdba4d0e395f0bd7249b9f15bab870a61e27996/experiments/s46-depth-rate-plan.md), retains the equal-encounter estimate and its interval, and reports the planned all-focal comparison, end trims, 200–400 m band and individual date contrasts. The replay keeps the original implementation's 090b deployment end at 32,423 s and the standard 60 s trim at the end of its valid run. It did not apply the planned additional cut from the start of the last deep dive, so these counts do not establish sensitivity to that cut.
