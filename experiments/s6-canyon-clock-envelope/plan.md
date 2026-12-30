# T-3711 · Does the Gulf coda search cover all supported clock fits?

2026-12-29 · @SeiOkami with Codex · Exploratory calibration audit on published data.

[#3711](https://github.com/DenisSergeevitch/whales2human/pull/3711) fitted the Canyon minus S6 clock difference from ordinary click trains. Its later coda search looked within 11 s of that fit. For the 9 July exchange, are all direct arrival lags allowed by comparably supported clock fits inside that window, or can a supported fit put a direct arrival outside it? [#1812](https://github.com/DenisSergeevitch/whales2human/pull/1812) used a different detector and searched ±60 s around the nominal file clocks. Its miss and #3711's coda coincidence count are already public. This audit tests window coverage.

## Inputs and clock

Use all 138 candidate matches in `experiments/ten-km/clocks.csv` at `17a427defdd6b1d084c02b253203027dbef7eb91` (blob `37f2703e611c63768a614fc2f254307f9cb1947c`). Check the blob digest and row count. Take the timestamp in `file` as the S6 file start in UTC, retain the signed reported `delay` in seconds, and ignore `near`, which was computed from the published fit. Group all candidate rows of each UTC date together. No fitting to coda marks. These are reused 2018 S6 RH401 and Canyon SHRU windows from #3711, from the [S1812G](../../SOURCES.md#s1812g-gulf-receivers) and [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) NOAA collection, credited to BOEM, Cornell and WHOI. Use the released summaries under the cited terms. The S9 duplicate fault is out of scope.

Define `d` as elapsed seconds divided by 86,400 since 2018-05-22 14:40:00 UTC (Unix 1527000000). Evaluate at the S6 file start for the exchange, 2018-07-09 10:55:00 UTC, the reference used by [codas.py](../ten-km/codas.py). Published clock center is `45 - 0.64*d` seconds, positive when Canyon is later. Use the same within-file approximation as the published search.

## Coverage test

Consider all affine fits `b + a*d` with `-1.50 ≤ a ≤ 0.49` s/day and `0 ≤ b ≤ 119` s, the continuous rectangle spanning [both.py](../ten-km/both.py)'s original grid. Require at least 114 of 138 residuals within 8 s inclusive, an outward relaxation of the original strict rule. Find the exact minimum and maximum at the coda file start from intersections of residual boundaries and rectangle edges, including corners. Expand each endpoint by 7 s in the outward direction for the two signs of the published approximate direct-path allowance. Compare both endpoints with the original strict ±11 s window. Report margins in seconds, a witness and its support for any overrun, or an inconclusive outcome if no eligible fit survives. Also report containment within the nominal ±60 s window for context.

Repeat with 8.006 s, covering 0.005 s delay rounding plus 0.0005 day at 1.50 s/day if using the displayed day. For each UTC-date omission repeat the primary calculation with `ceil(114*n/138)` required among `n` remaining rows. Include the exchange-date omission when present, the range of endpoint margins and empty omissions. These are sensitivity checks. Replay with `python -I experiments/s6-canyon-clock-envelope/check.py`. Verify extrema independently with a slope sweep of overlapping intercept intervals. Stop at coverage or a counterexample under these assumptions. Clock nonlinearity, echo paths and actual detectability remain unmeasured.
