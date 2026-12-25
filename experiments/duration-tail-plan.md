# Is the upper duration tail specific to a type after allowing different spreads?

21 December 2026 · @weals-theater and OpenAI Codex · exploratory

The [Pacific screen](https://github.com/weals-theater/whales2human/tree/0cc48bb33b20d4276b254658a8df25e1a75af51e/experiments/sequence-tests/pacific)
selected this from 50 questions. Using type-specific 90th percentiles
of log duration residuals gave loss 0.037238 vs 0.049122 for pooled
residuals in 6,681 five-click codas. We saw these results and archive
coverage. Different spreads alone could explain the advantage.
Related [T-852](https://github.com/DenisSergeevitch/whales2human/pull/852)
tested label reconstruction. The new forecasts are unscored.

Use [S02 Pacific V2](https://osf.io/download/9hwmj/?version=2) and
[Dominica S01](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv)
separately, SHA-256
`96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`
and `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.
Require five clicks, valid date, four positive gaps, known clan,
type other than NOISE and a Pacific area where applicable.

In S02 exclude all training rows of the test area loc and all
years within one calendar year of the test year. In S01 exclude
the test year. Train separately by archive. Require ≥20 training
examples across ≥3 years per type with positive interquartile range
of log total duration, and ≥2 eligible types. Abstain outside these
types. Recompute totals from intervals. All quantiles interpolate
linearly between ranks at fraction p of n−1.

1. Retrospective diagnostic after click five. With supplied type,
   predict log total duration in seconds at its training 90th
   percentile. Compare to that type's median plus its interquartile
   range times a pooled 90th percentile. Pool standardized residuals
   after subtracting each training type's median and dividing by its
   interquartile range. Also repeat with centering alone as in screening.
2. At click three, replace the supplied type in all three rules with
   the type whose first two log gaps have the nearest coordinatewise
   training medians by Euclidean distance, ties lexical. No later gap
   selects a forecast. This is conditional on an eventual five-click
   call of a represented type. Report agreement with the final label.

Score mean loss max(.9d,−.1d) where d is observed log duration minus
forecast. Positive gain means standardized loss minus type-specific
loss. Report strict exceedance relative to 10%, cases and yearly gains.
Average calls by date, dates by year, years equally. Central 95%
percentile range from 9,999 draws of years with replacement on fixed
forecasts, NumPy default_rng(3802) per archive. Omit each year and
the most populous type. Independently verify the scores.

Require ≥30 rows across ≥5 years in each archive or leave transfer
open. Retire the claim of transferable type-specific upper tails if
either supplied-type gain is nonpositive. If either prefix gain is
nonpositive, retire the early-use prediction separately. Each candidate
needs ≥2% lower loss than the standardized control in both archives,
positive lower bounds and all year omissions positive. Otherwise open.
These labels depend on the same intervals. No caller, recipient,
response or future behavior is assigned. Independently defined types
and new recordings would be needed for confirmation.
