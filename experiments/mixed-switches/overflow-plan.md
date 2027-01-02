# If a supposedly single slot can hide an extra event

Performed by: @weals-theater with OpenAI Codex.

Dated local sensitivity after [the minimum-cost check](minimum.md).
The cap-one designs and their worst error pairs are known. Check
only the same complete roster and the frozen (x,y) values (.032,.013)
at q=1/4 and (.031,.020) at q=1/2. Keep the error, monitoring and
independence definitions of the [initial study](plan.md). The small
margin below .05, especially for the second design, motivated this
post-result calculation.

Quantify departure by B = sum over original slots of max(0,m−1),
where m counts missing starts in the slot. B=1 permits one double
and no other crowding. Separately test the quite different meaning
of one violation in which one arbitrarily large packet is allowed.
Use q^m as the conditional bound throughout.

For B=1 through six in order, or until a strict failure is found
for each design, seek both a sufficient upper bound and a concrete
admissible violation. Predict at least one design already fails with
one extra and both fail by six. Report the first strict failure
and last proved safe budget separately. No forced classification
if the bounds leave a gap.

* For a block with b extra events, removing its b extras leaves a
  capacity-one problem with no more changes. If e additions of a bit
  are desired in the original problem, at least e−b must remain.
  Use the [endpoint formula](minimum.md) with e replaced by e−b
  for each bit as a lower bound on switches, omitting impossible
  occupancy requirements if that relaxes the problem. Keep the
  actual full composition in the score and m≤n+1+b. Allocate upper
  bounds on b and on both other error counts by dynamic programming.
  If using downward-rounded negative scores, demand rigorous sign
  intervals as before. Use the full cap-one boundary to limit M,
  since adding allowances cannot invalidate an earlier witness.
* Write f(m) = 1−y+y q^m. A true completion at (E,M) with extras
  at most B has pass probability at most (1−x)^E times
  f(1)^(M−a−1) f(a+1), a=min(B,M−1), for M positive. Concentrate
  the extras by the same product inequality as before. Treat M=0
  separately. Check every potentially unsafe E and M by monotonicity.
* For a lower bound, take a cap-one assignment having at least
  one inserted copy of a chosen bit in a block. Replace one such
  copy by b+1 consecutive copies of that bit. This leaves its switches
  unchanged. Re-optimize the exact score with one such packet in
  the whole roster, or use explicit block relaxations verified by
  a constructive calculation. Occupied slots other than the packet
  remain single. The probability product above is then attainable
  with independent audit escapes. If necessary try multiple packets
  with a fixed partition of at most six extras. No individual fits
  or identifiers in the outputs.
* Validate local relaxations and the one-packet optimum by direct
  enumeration on binary words up to length three, including empty
  slots and either bit, for b=1,2. Check calculations by integers.
  For one unbounded slot seek a simple sufficient number of insertions
  with a provably nonpositive total by adding a balanced two-run
  string at the end of one singleton, without changing any listed
  role. The numerical results are conditional and give no evidence
  of how many such slots exist.
