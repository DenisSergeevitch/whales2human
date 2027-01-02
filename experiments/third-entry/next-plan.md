# Challenge the next-start result

25 December 2026. Exploratory, after [timing.txt](timing.txt).
One of eight vs 45 of 61 B-next cases is a new diagnostic.
It might reflect competing opportunities from more active sources.
Random number rotations also change how many entries can be scored
and which blocks supply them. Do not use this as a discovery test.

* Rebuild the original and strict-third opportunities in separate
  code with Decimal times. For known matched cases score the first
  start within four seconds exactly as in [timing-plan.md](timing-plan.md).
  Tabulate both outcomes for FORK and others. Report B-next among
  cases with any next start, no B already underway (previous B
  complete and ended before t), same phase of the previous B
  (still running vs over, omit incomplete), no prior call sharing
  a click with the entrant within 1 ms, and at least two starts
  each by A and B in the history. Remove each date.
* Keep the entire observed set of contributing blocks for the main
  comparison and both known arm counts in **each** block. Use
  the overlap-screened circular label rotations above, keeping
  offsets with those same counts. Enumerate the product of
  possible offsets, reporting the number of distinct choices of
  first entries and of outcome contrasts. Count the fraction at
  or below the observed difference for B by four and B-next
  separately. Do it again without the overlap screen. Include
  identity. If the control has no freedom say so. Test the
  strict-third subset separately with its own blocks and counts.
  Conditioning on the observed comparison also has a cost. These
  checks reuse the outcomes and do not measure biological error
  rates. No change in the primary decision.

Replay with `python3 -IB experiments/third-entry/next.py "$D"`.
