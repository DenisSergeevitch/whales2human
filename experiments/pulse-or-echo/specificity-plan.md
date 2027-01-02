# Does an apparent pulse train show distinct peaks?

All six new field links returned 199 or 200 samples on both tags.
A 61-sample template is shorter than one third of that period. A
smooth oscillation might give many high absolute correlations after
local centering. Keep all six unfiltered decisions. This exploratory
diagnostic asks whether the early train has distinct energetic pulses,
without deciding their origin.

For the first two expected repeats at P, 2P compare the original
hit score (absolute centered Pearson against the anchor, best within
±6) to the same score halfway between peaks at .5P, 1.5P and 2.5P.
Use nearest even integer offsets. Separately compute RMS over 61
samples of first differences at each of those five nominal positions.
Require min(on) > max(halfway) for correlation and at least twice
the maximum halfway RMS at both expected repeats, with nonzero on
energy. Apply at both anchors for restarts (early and late), just the
early anchor for continuation, on both tags. Missing coverage or
clipping in any comparison with ±6 margin means abstain. No changes
to timing criteria.

Report how many of the six links survive. Test all clean primary
arms and both noise challenges, dropout and repeat. As a tonal
control use 48 generated 60 kHz records with the same t and periods
as the earlier controls. For each create a separate two-tag stream
of Gaussian noise SD .0015 from seed 30620+i with a sinusoid amplitude
.25 from t−P to t+(k+3)P inclusive, phase zero at t, both tags.
Use nominal t and kP for the conditional test. These are non-pulse
examples. Report original and screened outcomes without turning a
successful diagnostic into a verified echo.
