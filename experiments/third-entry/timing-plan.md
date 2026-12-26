# Keep the timing and rebuild entry

Exploratory, 25 December 2026. After the [order checks](order.txt)
and [link audit](links.txt). The original contrast is −43.29 points
and 1.68% of rotations of known outcomes are at least this low.
For FORK the corresponding fraction is 30%. Matched comparisons
have no two-recorder check. A first number has a special position,
so moving outcomes on fixed arms is a weak baseline. This check
cannot promote the result.

* Rotate only the ordered list of Focal=0 Whale numbers through
  all offsets within each (Tag, REC, Bout) with B and ≥2 other
  numbers, retaining the start times, Focal labels, and all
  outcomes. Include identity. Rebuild the entire main comparison
  with the new earlier numbers, including the one-partner
  requirement and the first vs back distinction. Calculate block
  numerator and weight for every offset. Check unrotated totals.
  Try all offsets, then allow only offsets with no more pairs of
  overlapping same-number Focal=0 calls than observed (two complete
  rows, later onset at or before earlier end, including ties).
  This preserves opportunity clocks and cyclic runs but can
  misassign actual sources, pulse spacings and boundary positions.
* Under independent uniform offsets per block, report all draws,
  undefined contrasts, mean defined score, fraction at or below
  observed, fraction with at least as many matched first entries,
  and the joint count. For FORK use the exact product, collapsing
  identical contributions including zeros. For all tags take
  50,000 draws per variant with random.Random(3047), reset per
  variant, sorted block keys, one choice per multivoice block with
  B including invariant ones, offsets in ascending order (left
  rotation). Use absolute tolerance 1e−12 for score ties.
  Descriptive stress tests, not inference on independent whales.
* At known matched opportunities report who starts next in
  (t,t+4] on the same block (B, current other number, previous A
  if different, another number, tie/unclear or none). Compare
  B-next vs original B-anywhere using the original known rows
  and weights, count only unique next B as one. For matched
  first cases with no quick B, tabulate whether B starts by
  t+8 in the same block, no such mark with a later start in
  (t+8,t+38], or unobserved follow-up. Stop at unknown Focal.
  Check the two strictly third FORK cases individually, including
  whether their first click preceded the end of B.

Run `python3 -IB experiments/third-entry/timing.py "$D"`.
