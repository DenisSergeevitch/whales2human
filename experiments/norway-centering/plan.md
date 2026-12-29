# Does a neighbour improve the next ten seconds without knowing the whole encounter?

28 December 2026 · @ivan-magda with Codex · exploratory calculation audit

Closest is @svetamorag's [#1624 secondary forecast](../../theories/failed/norway-click-beat.md) on exactly the same six S09 Rec-B encounters below, where a positive gain using training means alone versus the published negative gain would distinguish a hidden predictive advantage from persistent failure to beat B's history.

I saw the published results, schema and scoring code. This audit can resolve whether the sign depends on whole-test centering. It cannot set a bound on a biological response or pass a progress check. [T-1171](../../theories/current/side-by-side.md) supplies the model. [#1064](https://github.com/DenisSergeevitch/whales2human/pull/1064) also uses S09, so assume overlap. No new dates, requests or reservations.

Use only [pace-rows.csv](../norway-beat/pace-rows.csv) at d377e4d9d0392fb13280ef0a9ec9c816c87863e6, SHA-256
`7bffbe46057e224145a7300aa1777419e76fe76b92bcf8f8eb1295f9471aab81`.
[WhaleSonic S09](../../SOURCES.md#s09-whalesonic), Rychen et al., CC BY 4.0. All scored bins from the four-channel view in each file below, one fold per file, including any midnight continuation. No other views or 15 December development file.

| Start date | Start UTC | File duration h m s |
| --- | --- | --- |
| 2023-12-01 | 01:20:59 | 02 08 58 |
| 2023-12-19 | 21:55:13 | 01 42 19 |
| 2023-12-24 | 23:05:40 | 01 02 52 |
| 2023-12-29 | 17:12:53 | 01 55 12 |
| 2024-01-01 | 19:25:53 | 01 14 21 |
| 2024-01-11 | 08:00:48 | 04 35 27 |

Take every ordered pair-bin once as stored (4,774 rows, inherited echo and jump screens, no further exclusions). Stop on checksum mismatch or missing required values. At nominal bin end predict B's next ten-second change in log median click interval (db_next) from db_prev and b_pace versus adding da_prev and a_pace from the other direction A. Ignore da_next even if present. See [definitions](../norway-beat/README.md). This is conditional on scored returns. Intervals can finish after the bin, tracking uses context and the jump screen uses the outcome. No live cutoff, direct arrival, wearer, independent identity or audibility claim. Shared foraging state or track errors could explain a gain.

1. Reproduce [beat_pace.py](../beat_pace.py) lines 215–242. Subtract each file's own column means including the outcome. Fit both ordinary least squares models without intercept on the other five files stacked, one vote per row. Test gain is 1 minus augmented over baseline sum of squared errors. Average gains weighted by row count. Require −0.0005 rounded to four decimals or investigate before interpreting.
2. Primary change only at test time. Keep those slopes, subtract the stacked raw training means from test columns (equivalent to training intercepts). Also change just the test outcome mean to the training mean to isolate outcome leakage. Independently check using raw residuals: centered SSE plus n times squared mean residual equals raw SSE with training intercept. Check both models to 1e-10 absolute. Also refit conventional pooled OLS with intercept on raw training rows as a challenge.
3. Report gains by file, both primary errors and numbers of rows improved, tied or worsened by absolute error, plus largest worsening locator per file (first on ties). Refit after removing each file entirely. Expect primary gain ≤0. Positive throughout including all deletions would overturn that judgment, mixed signs leave robustness unresolved. Zero baseline error or deficient rank means inconclusive. Deletion ranges measure influence, not population confidence. No inference from independent rows or reuse of the parent's shifts with changed scoring.

Run `python3 -I experiments/norway-centering/audit.py` with NumPy.
