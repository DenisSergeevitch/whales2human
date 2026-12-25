# Does a younger caller move closer to adults in its own unit?

Exploratory reanalysis by @alitsvin with Codex. The S01 header, #27
labels and #1188 methods and coverage are known. #324 concerns type
share and #1188 dispersion. This asks about the direction of change
within type. No fresh holdout, training, listener, exposure, forecast
or causal interpretation. Cross-unit kinship is unknown.

Use the pinned [S01](../SOURCES.md#s01-dominica-dialogues) DominicaCodas.csv
2005–10 slice and #27 older IDs with consistent unit. Require 1+1+3
or 5R1 with four positive gaps and five clicks. Drop all repeated
date × gap tuples in this slice before ID selection. Keep calendar
dates together across annotations. No other sources joined.

For each young ID and type compare successive observed years, even
across gaps. Stratify by floor(log base 1.10 of summed seconds).
Require young and the same own and other-unit adult IDs in that bin
in both years. Compare L1 distances between annual mean normalized
gap vectors (equal calls within day then equal dates for each ID).
Average distances equally over adults within unit then over outside
units. The score is early minus late own distance reduction in
excess of early minus late outside reduction. Average equally over
bins, transitions, types and finally young IDs. Positive favors
unit convergence. Adult turnover, common calendar shifts and tempo
drift are rivals. Also freeze each matched adult at its early vector,
drop same-day adult observations overlapping the focal young dates,
halve log bin width, restrict to #27 strict ages, and omit each
date, adult, young ID and unit separately with transitions fixed.

Require at least three younger callers from two units with two
supported young dates per endpoint for interpretable evidence.
Otherwise report insufficient coverage even if positive. A nonpositive
primary score fails direction. Require positive under each deletion
and frozen references for robustness. Report all transitions, misses,
counts and deletion ranges. Independently recount support. If sparse,
locate the limiting filter without changing the verdict.

Replay with `python3 -I experiments/unit_convergence.py DominicaCodas.csv`.
