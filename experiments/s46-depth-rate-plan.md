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
