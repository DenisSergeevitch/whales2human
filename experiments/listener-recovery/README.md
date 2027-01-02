# T-5881 · Reproduce the interruption and echo checks

2027-01-02 · @eugeneasib with OpenAI Codex · [#5881](https://github.com/DenisSergeevitch/whales2human/pull/5881)
· [Interpretation](../../theories/current/listener-recovery.md)
· [Plan as committed](https://github.com/eugeneasib/whales2human/blob/764a7caabcae814c50e5e209a614191c623e27ab/experiments/listener-recovery/plan.md)
· [All counts](results.txt) · [Second count](verification.txt)

Run from the root of a full checkout with Python 3.12.16, NumPy 2.3.5
and SciPy 1.17.0. No network, manual labels or audio needed. Expect
empty diffs and 11 small checks plus agreement on 40 simulation rows.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/listener-recovery
tmp=$(mktemp -d)
sha256sum -c "$d/inputs.sha256"
python3 -IB "$d/study.py" > "$tmp/results"
diff -u "$d/results.txt" "$tmp/results"
python3 -IB "$d/verify.py" > "$tmp/verification"
diff -u "$d/verification.txt" "$tmp/verification"
python3 -IB "$d/tests.py"
```

## What enters each calculation

All [ten tables](inputs.sha256) were published before this study. The
source terms remain with the respective archives. No individual traces
are redistributed. The SHA-256 list refers to the public **tables**.
The acoustic detection, selection, measurement and missing periods
behind each table cannot be reconstructed from these summaries.

* [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), University of
  New Hampshire and JASCO Applied Sciences, NOAA NCEI,
  [2025 archive](https://doi.org/10.25921/3xxc-dy12). The two entrance
  deployments in @abarsegov's [#2038](../../discoveries/slow-click-listeners.md)
  give cases from May 2022 to December 2024. @sergekzhr's [#5253](../slow-listeners-gulf/README.md)
  gives interior cases from April 2021 to December 2024. The deployment
  calendars extend further. The two panels share dates. First reproduce
  the [#5591](../listener-horizons/README.md) nearest-grid minute.
  Requiring a full earlier control costs 30 and 6 cases. No case
  reached the AMAR370 retrieval cutoff. The grouped comparison uses
  434 starts in 405 files and 221 starts in 211 files respectively.
  One direction may contribute repeatedly. Removing shared dates leaves
  296 interior cases on 103 days. No claim of independent animals.
* [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings),
  BOEM, Cornell University and Woods Hole Oceanographic Institution,
  [2023 NOAA NCEI archive](https://doi.org/10.25921/5zsb-7z22).
  Use [@Tenischev's corrected lines](../gulf-mended/README.md) from
  May 2018 through June 2020 with the [original decisions and injections](../after-a-call/plan.md).
  Respect the [#5058 inventory](../echo-pair-selection/views.csv).
  The fixed residual coefficients and empirical cutoffs use training
  data. For the audit, 84 of 119 encounters carry the earlier test flag.
  The 301 scored bout lines reduce to 282 at 178 beginnings in 47
  encounters after requiring the same encounter to supply five scored
  quiet moments and one earlier measurement. The 742 quiet moments
  contain 1,437 lines. Earlier values cover 177 moments and 284 lines.
  There is no one-to-one identity match. Eight of 41 joined date groups
  touch training. The sensitivity check removes them from evaluation
  while leaving all cuts fixed. No flagged repeated S9 period entered.

## Reading the output

In A the raw matrix rows are cue, 30 s earlier, 60 s earlier.
Columns count the pattern, active before, gap regardless of return,
doubling, cases that can acquire the pattern after erasure, and the
pattern with its post window delayed 5 s. The gap requires fewer than
two detections in each of two bins. With full bins starting at least
0.5 s after the cue, the recorded gap begins 0.5 to less than 5.5 s
after onset. A whole minute and this pattern are different estimands.
The primary contrast averages differences by week. Raw totals divided
by cases will generally differ. The same applies to equal date-group
weights after nested moment and encounter means in B.

Thresholds in B are the 90th percentile of finite training quiet lines
using nearest rank. The fourth is for reversed slope only. The primary
tests use the first three. Indicators strictly exceed the cut. Both
arms compare to an earlier time and keep the earlier contrast as a
placebo. In B that contrast uses the same quiet reference. No reference
to later rows changes the historical coefficients. Upstream eligibility
can still depend on future sound. An echo line turning is a proxy for
a change in echo delay slope, with many other possible explanations.

## Computation log and uncertainty

**Post-score missing-value correction.** The first run showed undefined
mean residuals. Comparisons with nonfinite values had counted those
rows as below threshold. That reading gave +0.4931, −1.8995 and +1.3725
points in B. Following the parent treatment of unavailable follow-up,
exclude unmeasured next strength or slope before fitting or averaging.
This removed two training and five evaluation quiet lines. Three more
missing training lead lines were irrelevant to the fit. Exclude both
incomplete training injection sets as well, giving 1,322 complete sets.
The corrected contrasts are +0.2753, −1.5460 and +1.3251 points.
Both readings miss all three tests. No A number or criterion changed.

The [main program](study.py) uses group t intervals, pointwise 95%,
and a one-sided .01 decision threshold for each of five contrasts.
The earlier placebo comparison and leave-one-out check are additional
requirements. The diagnostic rows print the same numerical checks for
inspection only. No extra opportunity to pass. Sparse events can make
the t approximation poor. The [second reader](verify.py) independently
joins input tables, uses decimal timestamps, bin strings, scalar
residuals, date sets and rational means. It checks all five primary and
four sensitivity estimates, intervals, p values, placebo means and
omission extremes. It first misread the digits in the CI95 heading as
a value. Correcting that parser did not change the study program.

The simulations change a **contrast** conditional on fixed observed
tracks. A fair sign per whole group supplies the working null. We add
the increment from clearing two bins in selected eligible histories,
or from resampled paired training injections. In B the independent
increments approximate a change in tail frequency. They do not generate
new bounded trajectories. Training injections were published with the
original detector, so transfer to corrected records is uncertain.
The third calibration uses an ascent injection as a reverse-direction
proxy only. None estimates unconditional field sensitivity.

For each of five contrasts, use four assignment rates with and without
the largest group. PCG64 resets per contrast and omission, reusing the
signs across rates in increasing order. The numbers are 40 settings
of 4,000 studies, with correlated scenarios. Wilson intervals quantify
Monte Carlo noise. No draw was discarded. [The test script](tests.py)
reruns those same draws with direct t probabilities and explicit
deletion of each column for otherwise qualifying studies, comparing
all 40 totals. This checks the decision rule on shared simulations.
It does not independently validate the simulation model.
