# Does the order of pulse spacings predict which way a click slips?

@SeiOkami with OpenAI Codex. New test related to [T02](../theories/current/shared-rhythm.md)
and [the array test](../theories/current/array-pace.md). Here the cue is the
ordering of **two pulses within a click** relative to the same measure on
another click. We need no estimate of the other train's pace.

## Before scoring

Use [Mevorach et al. (2025)](https://doi.org/10.1038/s41598-025-23733-1),
Project CETI [IPI_dataset.xlsx](https://github.com/Project-CETI/Predicting-Mesoscale-Movements-of-Sperm-Whale-Units-in-the-Caribbean-Through-Social-Dynamics/blob/547f93d41a4d0c8fc4fa2dc1bd36a9dd1d3aef0c/IPI_dataset.xlsx),
SHA-256 `8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e`.
I saw the paper, headers, sample file/time fields, name conflicts, date,
recording and row counts, time ranges, duplicate counts and marginal pulse
distributions and estimator agreement. No return test or timing contrast yet.
The paper classified social units. I found no use of this workbook or this
test in the project ledger or PR titles and descriptions through #118.

Develop on **2022**, reserve **2023** by whole date, exclude July 8 (birth)
and all earlier years. No fitting. Use systematic recordings for the main
test. Separately repeat in singleton-targeted first-click recordings as an
assignment stress test. Multiple dates may include the same animals.

## Rule

If a second source A slots a click into a regular series B, a longer
inter-pulse interval (IPI) in A might elicit a little more waiting by B,
a shorter one less. Predict a **5% later** return for longer and **5% earlier**
for shorter, relative to B's clock. This is a directional conjecture,
not a way to measure rank, identity or receipt.

- Group by trimmed recording name. Omit names with conflicting sheet,
  date or type. Within file, sort numeric times (seconds), discard all
  marks within 20 ms of any other mark including ties as possible copies
  or echoes. Use phase IPI in [1.5, 5.5] ms. No cross-file histories.
- At 20 ms after each retained A, take the immediately preceding retained
  mark as B. Require absolute IPI difference ≥0.40 ms. Take the last
  two earlier marks within ±0.20 ms of B's IPI. Both consecutive B gaps
  (older u, recent v) must be 0.30–1.50 s and differ by at most 20% of u.
  Set p = v + 0.5(v − u). Require A to be 0.08 s to 0.70p after B.
  No next mark enters eligibility beyond the 20 ms isolation check.
- Score the **first** subsequent isolated mark within ±0.20 ms of B's
  IPI by B + 2 s. Count missing separately. Never infer silence. Compare
  absolute error from B to this mark for p, signed 5% adjustment of p,
  its reverse and constant ±5% adjustments. Score every forecast, including
  repeated targets, and count distinct returns. The control averages the
  signed rule's error over every nonzero cyclic shift of cue signs in time
  within file and 0.5 ms B bins (floor). Hold singleton groups fixed and
  count cases where signs can actually change. This is a diagnostic, not
  an online predictor. It keeps the local pace, target and recording fixed.
- Report the same scores restricted to cases where a second IPI estimator
  (cepstrum or autocorrelation) is within 0.10 ms of phase for both A and B.
  Also check first clicks. Angle, reflections, missed marks or detector
  splitting **one** whale could create both roles. Shared foraging could
  change both rates. Without paths or tags we test a recorder prediction
  only. Even clean timings cannot establish that A reached B in time.

## Decision and replay

Compare mean absolute error in ms within date, then give dates equal weight.
Report paired gains (baseline minus signed), exact two-sided sign test over
non-tied dates and the gain without the busiest date (earliest on ties).
Require ≥10 scored dates and ≥100 returns with ≥20 of each sign on reserve,
else inconclusive. Retire the timing rule if gain ≤0. Retain a candidate
only for ≥2 ms gain, sign p < .05, positive gain without the busiest date
and under estimator agreement, beating every control including rotations
with ≥20 switchable cases. Other results are inconclusive. A similar gain
in first clicks would undermine attribution. No biological promotion.

Freeze code before reserve. Run `python3 -I experiments/pulse_order.py IPI_dataset.xlsx --year 2022`
then `--year 2023` with openpyxl 3.1.5. Report per-date opportunities,
attrition and wins/ties/losses, with `--details` for all row locators,
errors and missing returns. Independently reconstruct the key counts.
No tuning on 2023. A better test would need independent sources and paths.
