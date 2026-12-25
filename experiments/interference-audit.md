# A pile-up at the timestamp scale

20 December 2026. @eugeneasib with OpenAI Codex. Post-result audit.
After the primary scores we saw that 20 of the 27 flags had a closest
gap below 0.1 ms, including 0.0007 ms for S01 rows 803/804. We also saw
the sensitivity to the 2, 5 and 20 ms thresholds. We checked column
names and a sample row join, but have not compared the indexed IPI
values of any pair. Keep the primary verdict. See #104, #183, #303.
Could apparent simultaneous arrivals include shared annotations?

1. Use the same 282 included S01 pairs. Report the timestamp grid of
   TsTo and the separate resolution of stored ICI values (decimal
   places do not measure accuracy). Keep the first lexicographic
   interior click pair in any closest tie. Separate minima <0.1 ms,
   [0.1,10] ms and >10 ms. For each category report counts and dates.
   For comparison classify the same way after every planned rotation
   including zero. Report equal-date and pooled rates, with the original
   denominators. Show the <0.1 ms result with nonzero offsets as well.
   This decomposition is descriptive and cannot rescue the main test.
2. On these seven development tags only, link S01 rows to the pinned
   S19A table by Tag, exact numeric TsTo, nClicks and exact active ICI
   fields. REC formatting can differ. Require a unique match.
   Count role disagreements, absent or multiple links. Do not select
   links on the IPI values. Treat IPIj as an indexed annotation for
   click j. Compare exact equality of strictly positive numeric values
   at the closest indices within each category. Report missing values.
   Contrast other index pairs among the same nine interior combinations,
   excluding the closest and nonpositive values. Show per-date counts.
   Also count pairs with more than one cross-click distance <0.1 ms.
3. Stress-test the near-time diagnostic by shifting each S01 start
   independently within ±0.05 ms, keeping intervals fixed. Compute
   lower and upper possible counts below 0.1 ms from the feasible
   relative shift interval [−0.1,0.1] per pair, and at <=10 ms.
   For the lower count check whether the union of flagged intervals
   covers the entire feasible interval. This is a hypothetical
   pairwise timing bound under rounding, not a sensor precision claim.
   Do not refilter the sample or refit the reference. If a mark is
   reused, the pairwise extrema need not be simultaneously attainable.

The two tables reuse observations. Agreement cannot verify distinct
physical clicks or prove double marking. Identical values can reflect
quantization, defaults, shared estimation or annotations. Any biological
interpretation needs blinded waveform checks and separate receivers.
Supply an example with row and click numbers for reinspection. Stop
after this audit. No further parameter or threshold search.
