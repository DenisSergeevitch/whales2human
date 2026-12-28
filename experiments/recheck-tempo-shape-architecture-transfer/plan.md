# Does coda form explain the difference in tempo and rhythm across catalogues?

2026-12-26 · @SeiOkami with Codex

In [T-2673](https://github.com/DenisSergeevitch/whales2human/pull/2673), rhythm spread increased with slower tempo in uneven codas off Dominica (+.1630, 55 dates) and decreased in the Pacific (−.3213, 90 dates) and clean Mediterranean data (−.1946, 52 dates). Removing the Dominica 1+1+3 type gave −.4450 on 17 dates. [T-2459](https://github.com/DenisSergeevitch/whales2human/pull/2459) supplies the original comparison. [T-2631](https://github.com/DenisSergeevitch/whales2human/pull/2631) found higher tempo elasticity for the two long opening gaps of 1+1+3 than for the two short closing gaps. We will ask whether the disagreement can be explained by the frequency of comparable forms and test whether the difference between long and short gaps carries the positive Dominica association. These are previously examined observations. The unit is a marked sperm whale coda and measurements are made after the last recorded click. Most callers are anonymous. The outcome concerns within-coda timing, with no recipient measure.

## Source rows and dates

Verify input bytes and read as UTF-8 with optional BOM. Use the legacy rule from the [T-2673 scorer at the base revision](https://github.com/DenisSergeevitch/whales2human/blob/b03d103cabc09ad190b9404eef9f31bd250adbb5/experiments/residual-profile-tempo-coupling/score.py).

| Input | SHA-256 | Date, group, type, click count |
| --- | --- | --- |
| pacific_coda_data.csv ([S02 v2](../../SOURCES.md#s02-pacific-codas)) | 96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf | date, clan_name, coda_type, nclicks |
| DominicaCodas.csv ([S01](../../SOURCES.md#s01-dominica-dialogues)) | 53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45 | Date, Unit, CodaType, nClicks |
| S782M.csv ([S782M](../../SOURCES.md#s782m-mediterranean-dialects), also called med.csv) | 67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71 | date, date as group, codatype, nclicks |

Trim fields and use the date if group is empty. Reject empty types, NA, NAN, #N/A and types containing NOISE, case-insensitively. Preserve case for other type comparisons. Require at least four clicks and positive finite values in the first m = click count − 1 columns ICI1 through ICIm. Keep S782M only if codacontam trimmed and lowercased equals clean. As in T-2673, each catalogue row represents one annotation. Keep its one-based data-row position for private replay.

For the legacy bridge use the cited parser and integer conversion. Classify each type across lengths as even if its catalogue median sample SD of log gaps is below .25. Keep cells (date, group, type, m) with at least ten rows and nonconstant tempo and spread. Compare the legacy even and uneven date, coda and cell counts and equal-date mean Spearman against T-2673. Use the reconstructed union of dates from these two checks as the permitted inventory in each catalogue. For transfer and calibration require exact integer counts and valid calendar dates. Parse S02 as year-month-day and omit year-only dates and the documented date/year-conflicting row. Parse S01 as day-month-year with slash or hyphen, accepting explicit four-digit-year-first strings as year-month-day. Parse S782M as slash-separated month/day/year, mapping two-digit years below 70 to 2000–2069 and others to 1970–1999. Explain any legacy count difference and list changes in eligibility privately.

Keep all cells on a calendar date together. S19A, S28V and S19 reuse recording material and are outside the analysis. The three included catalogues draw from different seas and reuse previously studied dates. Repeated animals and marking differences can affect the scores. The source ledger credits recording, annotation and catalogue assembly. S01 and S02 have no separately identified data licence. S782M lists CC BY-SA 4.0. Keep input rows and row-level results private.

## Common forms and measurement

For each catalogue type and length, use rows from cells of ten or more codas on dates other than the scored date to define the template. Require ten reference codas across at least two other dates. Subtract each reference coda's mean log interval from each of its log intervals. Use the coordinate-wise median of the centered profiles. The long block is the floor(m/2) positions with largest template values and the short block is the complement. An exact tie at the dividing rank makes the template unavailable. Classify even and uneven by whether the median sample SD of the same reference rows is below .25 or at least .25. The form key is click count and sorted long positions. In the all-form score include the even/uneven class in the key. Record unavailable templates.

Within every cell of at least ten codas, compute T = mean(log ICI) and V = mean((log ICI − T)²) per coda. The main score is Pearson correlation of T and V. The same-cell comparison is Spearman correlation of T and sqrt(V), with average ranks for ties. Count and omit cells where either variable is constant. Give each date total weight one and its eligible cells equal weights within that date. Use these weights for all estimates on the same set of cells.

The primary test is uneven S01 minus uneven S02. A form has common support with at least eight distinct dates and 100 scored codas in each catalogue. Report the full means and the fraction of each catalogue's original weight with common support. For the common-support comparison restrict to those forms and renormalize their weights within each catalogue. Report the change in the difference attributable to this restriction. Among the retained forms let p be the within-catalogue weight share and r the within-catalogue form mean. Split the supported difference exactly into

- Composition C = sum((p_S01 − p_S02) × (r_S01 + r_S02)/2).
- Within-form difference R = sum((p_S01 + p_S02)/2 × (r_S01 − r_S02)).

Frequency alone predicts small R. Different dependence in the same coarse form, from timing, finer forms or annotation, predicts a residual. Compute the split for Pearson and Spearman. With the same support rules show S01 minus clean S782M as a secondary comparison. Use the all-form date weights and support to show the calibration across even and uneven forms together.

## Which intervals contribute?

For each coda let D be the mean log gap in its long block minus the mean in its short block. Let a be the fraction of gaps in the long block, and W the mean of the two within-block population variances weighted by a and 1−a. Then V = a(1−a)D² + W. With the cell mean Dbar, write D² as Dbar² + 2 Dbar (D−Dbar) + (D−Dbar)². Report the covariance of T with each of the two variable between-block terms times a(1−a), and with W, dividing all three by the same sd(T) × sd(V). They sum exactly to the cell Pearson score. Report the components on common support and on all scored cells using each catalogue's own weights. In S01 separately report 1+1+3 cells assigned long positions 1 and 2, other 1+1+3 cells and all remaining cells. In S01 1+1+3 with long positions 1 and 2, the proposed mechanism predicts that the linear term is positive, larger than either other term and more than half the positive aggregate score.

Calibrate the mechanical dependence caused by sharing intervals between both variables. In each of 499 replicates independently permute each log-gap column within each cell. Hold templates, cell membership, support and weights fixed. Recompute total and components including the denominator on each replicate, scoring constant cells zero and counting them. Report the null median and central 95% range for each catalogue and S01 1+1+3 components. The positive-contrast explanation also requires its linear term to exceed the upper null quantile. The comparison addresses independent variation with the same marginal gap distributions. The within-coda contributions remain descriptive of the annotations.

## Uncertainty and decision

Use 4,000 whole-date bootstrap draws per catalogue, with replacement within catalogue and seed 20261226. Use a separate stream with the same seed for gap shuffles. Hold templates and the support set fixed. Recompute shares and form means in each draw. Redraw replicates missing a retained form. Withhold intervals and decisions if over 5% of attempts require redraw or 4,000 valid draws cannot be obtained in 5,000 attempts. Use linear 2.5% and 97.5% quantiles. Report maximum change in R when omitting one date at a time at fixed support, plus coverage losses. Show counts of dates, cells and codas by form. Report year and S02 clan summaries descriptively using the same weights.

Require the legacy bridge to recover S01 positive and S02 negative. For the primary decision require a positive S01 minus S02 difference both before and after restriction for Pearson and Spearman, and a supported Pearson difference of at least .10. Composition suffices on common forms if the 95% interval for Pearson R lies wholly inside [−.10,+.10], C is at least 75% of the supported Pearson difference, and the Spearman point R is within [−.10,+.10]. Composition alone is contradicted on common forms if the Pearson interval and Spearman point residual lie beyond the same tolerance bound in the same direction. Other outcomes, including empty common support, are inconclusive. This decision applies to exactly the supported forms. The tolerance is about one fifth of the prior full-catalogue difference.

Independently reconstruct eligibility, templates, supported weights, paired scores and the three contributions. Use synthetic cells with composition alone and with a within-form shift to check both exact decompositions. Save inclusion and exclusion locators and unsupported forms privately. The planned standalone replay takes the immutable inputs in this order.

    python -I -X utf8 experiments/recheck-tempo-shape-architecture-transfer/score.py INPUT/pacific_coda_data.csv INPUT/DominicaCodas.csv INPUT/S782M.csv
    python -I -X utf8 experiments/recheck-tempo-shape-architecture-transfer/check.py INPUT/pacific_coda_data.csv INPUT/DominicaCodas.csv INPUT/S782M.csv
