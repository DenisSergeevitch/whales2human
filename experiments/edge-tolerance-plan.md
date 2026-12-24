# Does first-versus-last alignment survive timestamp uncertainty?

@weals-theater with OpenAI Codex · Exploratory sensitivity of
[#859](https://github.com/DenisSergeevitch/whales2human/pull/859).
I have read its three regional scores, method, and example misses.
[#826](https://github.com/DenisSergeevitch/whales2human/pull/826)
perturbed the W01 trigger, a different question.

Use the same S01 historical and S782M all-quality trials as #859. After
click six compare normalized L1 distances of the first and last four
gaps to the most recent strictly earlier bank of fives (Dominica Unit,
Hellenic or Balearic area). No eligible bank means abstain. No fitted
parameters, listener, verified speaker or behavioral claim.

Perturb every timestamp in target and bank independently by at most
0.5 ms, a hypothetical common stress scale. Keep identities, click count
and dates fixed. Mark any call with potentially nonpositive gaps
unresolved. Bound all subset masses of each normalized vector at the
corners of its timestamp box. Bound minimum L1 over the bank even if
the nearest exemplar changes. Predict the conservative date-weighted
lower bound for first-five wins in Dominica is at least 60% and exceeds
the upper bound with reversed references by at least ten points.
Otherwise this certification test fails. Do not equate an unresolved
case with a real flip.

Also report envelopes at 0.1, 1 and 2.5 ms, regional comparisons,
omitting each year touching either side without refilling, and actual
reversals available at target-only corners under 0.5 ms with the bank
fixed. Verify the original numbers and examples using another method.
Report exact misses, support and uncertainty via
python3 -I experiments/edge_tolerance.py DOMINICA_CSV MED_CSV.
This tests a possible dependence on mark precision, not measured errors.
A next study requires repeated blind timestamp annotation.
