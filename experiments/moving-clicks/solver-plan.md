# Implementation decisions before joint scoring

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

No joint scores have been computed. The original [plan](plan.md)
and all thresholds stand. Here are implementation details and a
new coverage question from the ongoing variable-latency study.

* Use Clarabel 0.11.1 to propose primal and dual solutions to a
  second-order cone problem. At an endpoint write c = cos(2δ),
  s = sin(2δ), z = q · m. Maximize c w + s y over w ≤ z and
  w² + y² ≤ 1 within each endpoint's error constraint. Use a
  single central vector m in the unit ball at each frequency.
  For an upper bound move each center to the unit sphere, choose
  the two nearest permitted endpoints and compute error on the
  original complex spectra. For the lower bound normalize the
  three nonnegative error weights and use the proposed nonnegative
  multipliers on w ≤ z in a direct support inequality. Check
  independently with complex Hermitian matrices and explicit
  projections. Allow 10⁻⁹ outward in the error, in addition to
  the 10⁻⁶ decision guard. Report numerical brackets. No assertion
  about floating-point directed rounding.
* For the weaker comparison fit each edge with the same solver by
  repeating its second pulse as a third, which cannot worsen its
  error when held at the middle line. Verify the separate edge
  values against a direct two-line minimax calculation. Classify
  comparisons by propagating min and max on both interval ends.
* [#4278](https://github.com/DenisSergeevitch/whales2human/pull/4278)
  has since found three openings essential when the latency
  can change by 10 ms per 100 ms of recorded start lag. Count
  how many have both crops, pass the #4249 screen and pass the
  new third-click screen. Recompute the three by checking each
  single omission with exact propagation on sorted lags, alongside
  the original constant-latency pivot test. This is coverage,
  not a new gate for choosing an assignment.
