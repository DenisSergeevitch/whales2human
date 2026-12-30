# How far can dependence alone move the false alarm rate?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

Follow-up to the [original plan](plan.md), after counting 1,798
rejections among 1,901 common phases of the 16 repeated blocks and
seeing the field summaries. No new observations. Only the same
synthetic clocks with 16 blocks, ten marks per role in each,
period two seconds, both durations .05 s. Their admissible relative
offsets are 50 through 1,950 ms inclusive. Single-block scores have
counts 899 at −9, 102 at 0, one at 1 and 899 at 10. The nominal
test uses the independent-block law and inclusive two-sided tail
at most .05, with no other criterion.

Can the probability of rejection attain **both zero and one**
if only the individual offsets are uniform and blocks may depend
arbitrarily? Test two explicit constructions. An arbitrary coupling
is a mathematical stress test. No claim that independent whales have
these joint phases.

1. Draw one integer u uniformly from 0 to 1900. For block j from
   0 to 15 take rank (u + floor(1901j/16)) modulo 1901. Use offset
   50 ms plus rank in milliseconds. Expect zero rejections.
2. Use the same ranks and a single independent fair sign. The first
   103 ranks map in order to the offsets with scores 0 or 1, sorted
   by offset. For all other ranks choose the offsets with score
   −9 for the negative sign or 10 for the positive sign. In order
   of offset, repeat each twice. Expect every draw to reject.

Enumerate every u and sign. Verify the uniform marginal for every
block and every offset, and score each sum using the same reference
as before. A failed marginal defeats that construction. Report the
range of sums, largest and smallest nominal fractions and rejection
counts. No search for a different ordering if either prediction fails.
