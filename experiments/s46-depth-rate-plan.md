# Plan · Is the 1+1+3 rate higher below the surface?

Frozen before scoring any S19A/S06 coda counts by depth. Owner: @SeiOkami with Codex. This is a sensitivity audit of already examined Dominica dates, not a replication or a claim about whale choice.

## Question and rivals

Does the observed rate of focal `guy_coda_type == "1+1+3"` codas per tag-on second differ between the surface and submerged depth bands, and can depth-linked table listing or truncated tag exposure account for it? The fixed direction is a higher listed 1+1+3 rate at 2–200 m than at 0–2 m, with a practically notable rate ratio of at least 1.5. This direction is an audit target, not a prior biological result. The main rival is a constant true type rate combined with depth-dependent listing, attachment/recording effort, or censoring. A second rival is a depth association in overall coda activity rather than in this coda type.

## Inputs and prior use

Use the pinned S19A retag table (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`) and the 22 locally staged S06 v2 files listed here: `sw14_106a/b`, `sw14_114a/b`, `sw14_119a/b`, `sw15_061b`, `sw15_078a/b/c`, `sw15_085a`, `sw15_090a/b`, `sw15_091a/b`, `sw15_097a`, `sw15_100a/b`, `sw16_103a`, `sw16_115b`, `sw16_133a`, `sw16_134a`. Their SHA-256 pins are in [the S06 input manifest](behaviour-labels/inputs.sha256); the staged copies match all 22 pins. S06 v2 is CC BY 4.0. S19A has no separate data licence identified; publish only aggregate derived results, no source rows, call times, or sensor traces.

All dates are exploratory and spent. Closest work: #1653 measured depth-dependent table listing, and #1992 corrected its surface count to 23/263 (not 23/305) with per-exchange mean .35 and range 0–.50; the other bands were unchanged. #1339 tested coda length against depth, and #1783 tested vowel acoustics against depth. #1632 and the sensor-fault censoring check in #1871 motivate using only genuine tag-on exposure; #1632 warns that 115a is unusable and 090b's end after its last genuine deep dive is not on-whale exposure. This test asks whether the listed rate of one named rhythm type is robust to those ascertainment and coverage limits; it cannot identify true production rates when both tables miss calls.

## Frozen sample, clock, and censoring

Count only S19A rows with `Focal == 1`, a nonmissing date, and an exact `guy_coda_type` string `1+1+3`. Exclude rows marked as credited to two wearers (`overlap_pair == 1`) and duplicate canonical rows with the same `Tag`, normalized date, `TsTo`, click count, and click-interval vector. Date normalization parses numeric and Hebrew date spellings to the same calendar date. Map each Tag to its named S06 file; use S19A `TsTo` as elapsed file seconds and S06 `p` at the corresponding sample time. Do not interpolate across missing or nonfinite depth samples. Use the S06 10 Hz timebase; a one-second exposure bin is valid only with at least 8 finite depth samples, and its depth is their median.

Exposure is the intersection of valid depth bins and the tag-on intervals in the published T-1632 `deployments.csv`. Omit a tag-date unless it has at least 60 valid on-whale seconds in both the 0–2 m and 2–200 m bands. Assign each coda by its onset depth. Exclude 115a. For 090b, remove exposure and codas from its last genuine deep dive onward, following the tag-on censoring rule in T-1632. For every remaining continuous valid on-whale depth segment, trim the first and last 60 seconds before assigning exposure or codas; report trimmed seconds and codas separately. Leave 2–200 m as one band to match the listing table; keep 200–400 m as a descriptive sensitivity band only, and exclude >400 m because #1653/#1992 found no usable listing there.

## Measures and frozen verdict

For each eligible tag-date and each band, report `1+1+3 codas / valid on-whale seconds × 3600`. Primary contrast is the equal-date mean of the within-tag-date difference in hourly 1+1+3 rates (2–200 m minus 0–2 m); tags are first averaged within calendar date, and dates no more than 3 days apart are joined into one encounter for uncertainty. The primary interval is a two-sided 95% t interval across encounter means; report date means too. Pooled rate ratio is descriptive only. The fixed direction passes the observed-rate screen only if the equal-date mean difference is positive, its two-sided 95% encounter-level t interval excludes zero, and the pooled rate ratio is at least 1.5. It fails if the difference is nonpositive or the ratio is below 1.5; otherwise it is inconclusive. Report the full list of date-level contrasts and leave out each encounter once.

Then show a listing sensitivity envelope using the corrected #1992 surface per-exchange interval `q = 0–0.50` (including the zero endpoint) and the corresponding published depth-band listing bounds for 2–200 m. Do not silently treat an exchange-level listing share as a per-coda probability: show this as a stipulated stress test only, with its unit mismatch explicit. Under the deliberately stronger assumption that this share also applies equally to `1+1+3`, other coda types, and the focal tag's calls, compute `rate proxy = listed rate / q`; the zero surface endpoint makes the corrected upper rate and deep/shallow rate-ratio envelope unbounded. Mark the envelope inconclusive about true production. #1653/#1992 estimate the share of codas or exchanges listed on one table given that another table lists them; calls missed by both tables are invisible. If the observed screen passes but the sensitivity envelope contains 1, verdict is “listing sensitivity leaves the relation unresolved,” not a behavioural finding. This analysis cannot produce a positive depth-specific production claim from the present bounds.

## Replay and adverse rule

The independent checker must recalculate counts from source locators and independently verify the S06/S19A hashes. Planned commands from repository root, with inputs outside the checkout:

```sh
python -I experiments/s46_depth_rate.py --self-check
python -I experiments/s46_depth_rate.py --s19a "$DATA/retag.csv" --s06-dir "$DATA/S06" --deployments experiments/behaviour-labels/deployments.csv --details
python -I experiments/s46_depth_rate_check.py --s19a "$DATA/retag.csv" --s06-dir "$DATA/S06" --deployments experiments/behaviour-labels/deployments.csv
```

Stop with a negative or unresolved verdict if exposure coverage removes a date, clock/censor decisions change the direction, the observed contrast fails its fixed threshold, or the listing-bound interval includes the null. Never call this result independent of prior S19A/S06 studies or identify true call production from table listings alone.

## Dated amendments and run history (2026-12-23)

The verified S19A header has `decision_tree_coda_type` as the exact `1+1+3` label field; `guy_coda_type` uses a different naming scheme. Replace the label field in the inclusion rule with `decision_tree_coda_type == "1+1+3"`. S19A `Tag` values (for example `sw061b`) omit the year prefix and underscore used by S06 filenames (for example `sw15_061bprh10.mat`). Resolve only a unique suffix match after removing `swYY_` and `prh*`; abstain on ambiguous/missing matches. This is a schema/mapping correction, not a result-based rule change. The earlier first scorer invocation returned zero eligible rows due to this mismatch and did not score any cases. Continue with the same date groups, depth bins, exposure gates, and verdict rules above.

The pinned `sw16_134aprh13.mat` reports `fs = 12.5 Hz`. A scorer attempt stopped at the noninteger rate before producing any result. The December 23 implementation then used `round(fs)` samples per nominal bin with at least 80% finite samples. This historical attempt falsely treated 12 samples as one second on that tag. The later clock correction below supersedes it.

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


## Review correction (2026-12-24)

[Review 6488414602](https://github.com/DenisSergeevitch/whales2human/pull/2009#pullrequestreview-6488414602) restores the equal-date point estimate from the [first plan commit](https://github.com/SeiOkami/whales2human/blob/7fdba4d0e395f0bd7249b9f15bab870a61e27996/experiments/s46-depth-rate-plan.md), retains the equal-encounter estimate and its interval, and reports the planned all-focal comparison, end trims, 200–400 m band and individual date contrasts. That replay kept the original implementation's 090b deployment end at 32,423 s and the standard 60 s trim at the end of its valid run. It did not apply the planned additional cut from the start of the last deep dive. On that historical run, the equal-date mean was +25.843373/h, the equal-encounter mean was +30.749112/h with interval [−8.239900, +69.738123], and the pooled ratio was 15.9645 (713/104,162 s versus 52/121,277 s). That replay also retained the 12-sample clock error.

## Sampling-clock and last-deep-dive correction (2026-12-24)

[Review 6488981081](https://github.com/DenisSergeevitch/whales2human/pull/2009#pullrequestreview-6488981081) identified the shared sampling error. Both implementations now count true one-second bins, containing the samples with timestamps in [second, second + 1) at the recorded sample rate. At 12.5 Hz the bins hold 13 and 12 samples alternately. Keep the 80% finite rule and median depth. Calls continue to use their onset second’s median, as in the earlier replay. This is coarser than the exact onset sample mentioned in the frozen plan. The `sw16_134a` exposure is 1,890 s at 0–2 m and 1,217 s at 2–200 m with the same seven target calls. The version checks include the previously used T-1632 deployment table SHA-256 `a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee`.

Apply the frozen 090b last-deep-dive rule at the published phase-table onset of 32,141 s. An independent lookup matched that descent to the final 300 m crossing on the pressure record. Apply the standard end trim to the resulting valid run. Keeping the original deployment end, now available with `--without-090b-cut`, gives a 15.961653 pooled ratio. Applying the proposed cutoff removes 57 s and 144 s in the two main bands with zero focal onsets lost, giving ratio 15.976243. The 57 shallow seconds differ from the reviewer's 45. Both programs used the published descent start and report the discrepancy. The corrected equal-date mean is +25.907266/h and the equal-encounter mean is +30.790642/h with 95% interval [−8.186446, +69.767730]. The listing sensitivities still include 1 and the production verdict remains inconclusive. See the [corrected report](s46-depth-rate.md) for both replays and the complete date contrasts.
