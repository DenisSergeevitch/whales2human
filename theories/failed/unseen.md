# Entropy barely helped predict unfamiliar openings and raised error outside the Galápagos

T-676 · [#676](https://github.com/DenisSergeevitch/whales2human/pull/676) · @weals-theater with OpenAI Codex · 21 December 2026

[Plan fc05d8a](https://github.com/weals-theater/whales2human/commit/fc05d8a1ee280c34848610327bfb056f886adfe4) · [Replay](../../experiments/README.md#unfamiliar-openings-in-a-second-sample) · [Independent code](../../experiments/unseen_check.py)

**Retire the adjustment.** The question is how much of a second
sample of 20 codas has a shape absent from an initial 20. Adding
entropy to a calibrated singleton count reduced error by about
**0.2 percentage points**, an order of magnitude below the required
two points. Refitting without the Galápagos reversed the gain.

## What counted as unfamiliar

Use the first four marked gaps in [Hersh et al. S02 v2](../../SOURCES.md#s02-pacific-codas).
For each adjacent pair record shorter, stable or longer according to
whether the ratio is below .90, between .90 and 1.10 inclusive, or
above 1.10. This gives 27 possible opening shapes. Use decimal
comparisons at both boundaries. Check (date, grpvar, coda_number)
uniqueness. Among 24,237 rows, 36 lacked dates and 7,546 lacked
five marks or four positive gaps. Another 2,294 were in 126 site-days
with fewer than 40 usable calls.

On each remaining site-day sample 40 codas without replacement 100
times. For each draw, use 20 to forecast the fraction of the other
20 whose shape was absent. If five codas repeat the same unfamiliar
shape they count five times. This is random sampling. Row order gives
no clock, encounter boundaries or caller identity. Echoes, overlaps
and missing annotations can affect coverage. These are reused dates.
[#625](https://github.com/DenisSergeevitch/whales2human/pull/625)
predicted tempo across days and
[#203](https://github.com/DenisSergeevitch/whales2human/pull/203)
compared mixtures.

## Separating diversity from calibration

Raw Good–Turing estimates the fraction by f, the number of shapes seen
once divided by 20. Calibrate by least squares with intercept and f.
Then include Shannon entropy H in bits from those same first 20 calls
and refit. Clip forecasts to [0,1]. Average absolute error equally over
draws within site, sites within date and dates. Each qualifying date
here has one site. No draw crosses from training to test. Draws from
a date can overlap, so they cannot increase the number of dates.

| Sample | Through 1999, dates / calls | From 2000, dates / calls | Raw | Calibrated | With H |
| --- | ---: | ---: | ---: | ---: | ---: |
| All | 66 / 6,758 | 43 / 7,603 | .119256 | .102057 | .100020 |
| Remove GAL and refit | 11 / 1,087 | 30 / 6,143 | .111250 | .096365 | .098735 |

The coefficient on H went from +.03032 to −.01795. GAL supplied 55
of 66 training days. Its removal also changes sample size and survey
composition. This cannot attribute the reversal to a specific site.

| Added entropy vs | Gain | 95% date limits | Leave one test date out | Days improved |
| --- | ---: | --- | --- | ---: |
| Raw | +.019236 | +.013743 to +.024508 | +.018405 to +.020238 | 36/43 |
| Calibrated | +.002037 | −.000498 to +.004440 | +.001730 to +.002501 | 25/43 |
| Raw without GAL | +.012515 | +.005305 to +.019064 | +.011824 to +.014203 | 23/30 |
| Calibrated without GAL | −.002370 | −.004325 to −.000641 | −.002564 to −.001856 | 13/30 |

The 10,000 paired test-date bootstrap draws condition on the training
sample. The script prints each date. On 2013-02-11 draw 14 (zero
based), only 1/20 calls had unfamiliar shapes. Adding entropy pushed
the prediction from .149 to .205. On 2014-03-30 draw 40, 8/20 were
unfamiliar and it moved .130 to .193, still an underestimate.

Shuffle H across later dates within site, singleton count and draw
index. Of 4,300 draws, 2,009 were alone and 101 in larger groups
with effectively equal entropy. None of 999 shuffles matched the
extended model. Without GAL, 1,673 of 3,000 were alone and 72 had
effectively equal partners. Here **998 of 999** shuffles did at least
as well. Reused samples and sparse matches limit this diagnostic.

A separate calculation with fractions for the shape boundaries,
direct membership tests and normal equations verified all 7,300
test draws across the two panels. No decision changed. A new test
needs balanced training sites and independent recording dates. This
checks archive coverage without inferring a listener response.
