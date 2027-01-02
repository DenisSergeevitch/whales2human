# Can a changing delayed copy explain a reversal in spectral balance?

@eugeneasib with OpenAI Codex · 27 December 2026 · exploratory model check

[#3759](https://github.com/DenisSergeevitch/whales2human/pull/3759)
reported 13 opposing changes in 39 paired codas.
[The paired retrieval test](https://github.com/eugeneasib/whales2human/blob/fb2b50f27e83fa5b71bb400b8ddc0ca7345f2d6b/experiments/spectral-pairs/plan.md)
found detail useful on two dates. A moving copy might create some of
that detail. Require prediction of withheld frequency bands against a
smooth channel response. Prior results known. No new echo scores seen.

## Same 39 events

Import the paired test's `check.py`, LF SHA-256
`513978859d58b6e0570044efa03855ff7212879867e2e649c7b4514a4d20e28d`.
Use its `support` and verified ten inputs from the same repository base,
including all 32, 1 and 6 events on 119, 090 and 091. Keep the two
views per event. Require all 406 spectra. No rival screen or fitting
across events. [S182C](../../SOURCES.md#s182c-click-spectra) and
[S293P](../../SOURCES.md#s293p-paired-click-spectra) are one table.

## Held bands

For every ordinal click form y = 10 log10(power b / power a) at the
38 frequencies f = 234.375k Hz, k = 5…42. Split bins below 5 kHz
and bins above separately into four contiguous chunks by numpy.array_split
in frequency order. In fold j hide chunk j of both bands before fitting.
Predict every bin once.

Fit a quadratic in f/10000 by ordinary least squares. The copy model
adds 10 log10(1 + r² + 2r cos(2πfτ)), a direct wave plus one coherent
copy on b. Include no copy first, then delays τ = d/120000 seconds
for d = 1…256 in order, each with r = −0.8, −0.6, −0.4, −0.2,
0.2, 0.4, 0.6, 0.8 in order. Refit all three smooth coefficients
for each candidate. Select least training RMSE per click and fold,
taking the first within 10⁻¹⁰ dB of minimum. As a sham use the next
click's chosen d,r cyclically inside that coda and fold, refitting
smooth coefficients on the current training bins.

Report exact delay aliases on this frequency grid. Count distinct d
within 0.1 dB of best training RMSE for any amplitude, including all
delays when the smooth model alone is within that tolerance. Report median,
range and fraction with multiple choices. This tolerance is descriptive.

## Decision

Average absolute held errors within click, then coda, then date. For
each stitched prediction compute mean upper minus lower dB per click,
then mean of last two minus first two. Score agreement with the sign of
this change in observed y. If either magnitude is ≤10⁻⁹ dB give half credit.
Separately add the predicted change to a's observed change in balance
and count predicted flips on the 13 reversals and the other 26 codas.
This last diagnostic uses a's full spectrum after fitting.

Give dates equal weight. Require lower error and higher sign agreement
than both alternatives overall and after each date omission. Otherwise
unsupported. Check error arithmetic and fits independently. Following
[#3875](https://github.com/DenisSergeevitch/whales2human/pull/3875),
test four-click noiseless ratios with a common smooth term 2−3x+x²,
x=f/10000, alone and with r=0.8, d=(5,5,15,15), equivalent to 4 then
12 samples at 96 kHz. Require copy-model mean held error <10⁻⁶ dB
on both. These are synthetic controls. Binned powers omit phase and
window effects. A fit cannot locate an echo, source or listener.
