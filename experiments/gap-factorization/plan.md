# Can arbitrary linear tempo and independent gap deviations explain the entire shape distribution?

26 December 2026 · Performed by: @weals-theater · OpenAI Codex

Exploratory. All dates are spent. [#3523](https://github.com/DenisSergeevitch/whales2human/pull/3523) excluded independent gap noise alone as an algebraic source of its positive neighbour contrast in expectation. [@abarsegov's follow-up](https://github.com/abarsegov/whales2human/blob/fb2d4a78182b8253773ab76ddb78de6f8d65813c/experiments/gap-drift.md) supplies the main counterexample. In both archives the *mean* four-gap covariance is compatible with independent deviations plus an affine trend that can depend on them. I have seen those results and a paired Gaussian model comparison on these catalogues. I have not computed the distributional check below. No meaning, hearing, caller or prediction claim.

## Proposed test

Within a cell let four successive log gaps be an arbitrary fixed template plus four independent deviations plus a separate intercept and linear slope per call. The intercept and slope may depend arbitrarily on all deviations. The four distributions may differ, with no Gaussian or moment assumption. Calls must be independent draws from the same cell law for the finite-sample expectation. Conditional type labels, mixed animals, duplicated signals, shared timing errors and sequential dependence all threaten this benchmark.

Set U = (x1−2x2+x3, x2−2x3+x4), removing every such intercept and slope. The four independent terms now enter along (1,0), (−2,1), (1,−2), (0,1). The characteristic function F of U factors into four one-dimensional functions along those projections, times a template phase. Use the four respective perpendicular offsets v = ((0,1),(1,2),(2,1),(1,0)). For each subset S take the frequency h times (sum of v in S minus half the sum of all v). Form the product of F over the eight even subsets minus that over the eight odd subsets. Under the null this is zero. For each independent factor, toggling its own offset preserves that factor and swaps parity. The template drops out. Complementary subsets give opposite frequencies so the result is real even for skewed deviations. This equality does not require dividing by F.

**Primary statistic** is this difference at h=1 radian per log unit. Estimate each product using ordered draws of eight **different calls** without replacement, averaging over every possible assignment to the eight slots. Equivalently take the coefficient of the product of the eight distinct slot variables in the product over rows of (1 + sum of slot variable times row phase for that slot), divided by n(n−1)…(n−7). No pairing or catalogue order choice, no repeated rows in a term. The plug-in product using the same empirical mean 8 times has a different expectation. Report it as a diagnostic. Use h=0.5 and 2 only for sensitivity.

## Pinned rows and aggregation

Use private source files. Verify original SHA-256.

* S02 PacificCodas, Hersh et al. 2022, OSF 9hwmj v2, `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
* S01 DominicaCodas, Sharma et al. 2024, Project CETI and Dominica Sperm Whale Project, revision 7228c8e, `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.
* @lemonleks [#3074](../../tools/coda-pairs.md) `tools/coda-pairs.csv`, `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`.

Retain exactly five clicks, four finite positive intervals, complete dates and nonmissing group and published type. Strip fields, reject empty, NA, #N/A, NAN, NONE case-insensitive. For S02 use date (year first), grpvar, coda_type, nclicks. For S01 use Date (day first), Unit, CodaType, nClicks. Accept slash or hyphen. Exclude both original rows of every paired link in DominicaCodas, partial included. Keep cells with at least ten calls per date × group × type. Use equal cell weights within date, equal dates within unit and equal units. One unit per date except the linked 31 March and 1 April 2015 in S01 form one. Report signs, range deleting each unit and each year, and descriptive 95% interval from resampling sorted unit means with replacement, 10,000 draws of the same size, default_rng(352331) reset per vector, linear percentiles. Sensitivity at h=1 removing the type stratification within date × group, still requiring original type present and reapplying the minimum size. This may mix templates and is a stress test, not a cleaner estimate.

Call a common departure only if both archives have at least ten units and two years, the primary intervals exclude zero on the same side, and the sign holds under every unit and year deletion. Otherwise the common departure fails. No choice of h or cell pooling can rescue it. A departure can reject a joint conditional model, not attribute the cause to the animals. Passing an identity never establishes independence. All Gaussian U pass even when independent gap variances are impossible.

## Validation before reporting

* Independent implementation using a different formula. Compare rosters and every primary cell score to absolute tolerance 1e−9. Check eight-row synthetic assignments against exhaustive permutation. Test arbitrary per-call linear trends and row permutations.
* Show exact cancellation for asymmetric independent three-point deviations, a correlated Gaussian that still passes, and a non-Gaussian shift in two middle log gaps of opposite sign. Give a measurement-only counterexample by moving the middle click of a fixed five-click sequence.
* Check finite-sample behavior on 10,000 synthetic cells of 10 calls, seed 352332, comparing the plug-in and distinct-call statistics at h=1. Draw independent log-gap deviations with probabilities (0.15,0.6,0.25) on (−0.3,0,0.5), row major. Report means and simulation standard errors. Exact proofs control interpretation.

Publish aggregate outputs only. Supply the code and a private-path workflow so another investigator can reuse this as a test of a projected independence model.
