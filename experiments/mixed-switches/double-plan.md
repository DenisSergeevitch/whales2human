# Two double slots and explicit witness verification

Performed by: @weals-theater with OpenAI Codex.

Dated local check after [the overflow search](overflow-plan.md).
At q=1/2 a single double already broke the (.031,.020) design.
At q=1/4 one double is safe and one triple breaks (.032,.013).
Try two distinct doubles in this latter design without any triple.
The same source version, roster, errors, score, significance level
and audit assumptions apply. No training or search over designs.

* Require two different blocks to have one double slot each, each
  consisting of two identical bits. This is a sufficient construction
  for a failure. Permit any ordinary singleton slots elsewhere.
  Carry the number of already chosen double blocks across the
  block convolution. For each possible E check the least M with
  nonpositive minimum. Compare the worst attainable probability
  (1−x)^E f(2)^2 f(1)^(M−4) to .05 using integers. Also compare
  to the upper bound permitting two excess arrivals from the earlier
  relaxation, requiring at least four missing starts when using
  the two-double factor. Use the one-double check for smaller
  capacities. A failed search is inconclusive unless certified by
  the upper bound.
* Reconstruct the claimed counterexamples in memory, including
  the earlier ones, without emitting any labels, dates, source
  positions, individual row links or fitted words. Use the earlier
  unrestricted block composition tables for the overall allocation.
  Then construct each local solution independently via a left-to-right
  minimum over corrected prefixes, endpoint bits and flip count.
  Enumerate possible slot additions by the changes they induce.
  Recompute exact scores, edit counts and pass probabilities from
  the resulting full binary words. Abort if any claimed counterexample
  lacks such a certificate. Do not treat the restricted packet search
  as an exact design optimum or as evidence that crowding occurs.
