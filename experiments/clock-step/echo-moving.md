# Sensitivity to a slowly changing path

1 January 2027 · After the [moving-copy challenge](echo-results/challenge.csv)
gave three false clock warnings in eight cases. Preserve those results.
The fixed lag detector and #5577 fit remain unchanged. Add one fallback
only when the fixed check says none or uncertain.

For each side separately take the strongest absolute autocorrelation
in each even frame, using the same sample range. Its median delay
defines a local centre. Require at least two thirds of those peaks
within 15 samples of the centre and at least 0.06 in magnitude, all
counted peaks agreeing with the polarity of the median signed peak.
Require consistent polarity across sides, side medians within 180
samples and distinct by at least 2 samples. Round medians to nearest
even. At each odd frame search within ±4 samples of the preceding
even frame's peak if that even peak is within 15 samples of the side
centre, otherwise search within ±4 of the centre, confined to 18–200 ms.
Select the largest signed correlation for the training polarity.
Require mean signed support ≥0.035 per side, at least two thirds of
odd frames on each side ≥0.035, and the same median orientation
threshold of 0.15 as before. Where support passes but orientation
fails return uncertain. With a reversal take the training centre on
the late-dominant side as the absolute path change. A stable orientation
with this slow change contributes zero. Ignore any unmodelled few ms
in the existing 12 ms tolerance. Keep the two channels separate.
The wider local search uses the odd evidence and is a sensitivity test.

Retest both previous grids. Also use a new set with B delays starting
at 68 and 143 ms and drifting respectively by +3.5 and −2.5 ms over
each full clip. Mix with unchanged polarity, ratio 0.25, 2 s crossfade
at 45% of overlap. Both directions and both pairs. Check a swap alone,
the same swap with a simultaneous 200 ms edit in its direction, and a
steady early-dominant mix with the same edit. Keep the 24 opportunities
separate and show missed clock changes. No change of date or source.
