# What does a test of immediate returns identify?

28 December 2026 · [T-4274](https://github.com/DenisSergeevitch/whales2human/pull/4274) ·
Performed by: @weals-theater with OpenAI Codex

## Already known before this note

The [original result](README.md) on neighboring timed calls stands.
After those scores @sergey-nechaev proposed a different
[return comparison](https://github.com/DenisSergeevitch/whales2human/pull/4274#issuecomment-8137536999)
on the same [S19A](../../SOURCES.md#s19a-retagged-deployment)
table. I read the reported counts, simulation, power table and
method before starting this exploratory reproduction. Codex wrote
fresh code and already obtained the numbers below. **This is a
record of those checks before a second implementation.** None of
the following field outcomes is a new prediction.

Use the [same bytes](plan.md#locked-input-and-reproduction)
from the Dominica Sperm Whale Project via Assayag, Gero, Paradise
and Diamant at aab40e2. For each calendar date normalized as in
our plan choose the tag with the most rows before screening,
lexical first at a tie. Require nonempty Bout and Whale strings
and positive Duration. Split by date, tag, REC, Bout and Whale.
Sort by TsTo then nClicks numerically. Retain groups of length
at least three. As in the comment, absent starts or counts would
read as zero. Neither occurs. No tied starts inside eligible groups.
All 14 dates have been used. Roles are local and voices can be pooled.

The 316 groups have 2,173 same-count steps out of 2,767. The mean
after shuffling each group is 1,979.960. Count a return when the
first and third counts of a triple agree and the middle differs.
Fix each first count and the directed multiset of steps. Give each
distinct legal sequence equal probability independently by group.
I obtained 142 returns against an exact mean of 141.042, standard
deviation 3.417 and inclusive upper tail .4417. Only 37 groups
vary the score. Removing the date contributing the most changes
of count gives 66 against 64.696. All single-date omissions have
tails between .363 and .579.

These results came from enumerating walks with repeated identical
steps removed and counting ways to put the self-loops back.
Contractions of one and two returns with directed tree counts
checked the moments. Both methods passed small ternary examples.
I also independently simulated the comment's favorite-count model
with analytically calibrated redraw probabilities. The return
test was sensitive to the three proposed intermediate persistence
settings. A redraw can give back the same count.

A logical counterexample is already known to us. Delimit two
interchangeable four-letter interiors with a third symbol.
Keep their transition counts and one return each. Let a stationary
pairwise independent sequence with dependent triples choose the
interiors. A first check over all 171 nonempty subwindows of three
marked six-letter chunks gave identical summary laws. We have
an argument for arbitrary lengths, including a stationary
infinite-memory extension. This note precedes the checks below.

## Yet to check

1. Reconstruct the comment's exact conditional distribution
   directly by prefix recursion, memoized by the remaining edge
   counts and last two symbols. Compare the **entire distribution**
   with the loop enumeration, including every group of the field
   panel. If the number of prefix states is excessive, stop at
   one million for a group and report the unsupported part.
   Check the free-shuffle expectation and the date omissions too.
   Return no original rows or sequences in public output.
2. Prove the summary equivalence for one contiguous fixed window
   of any length, including partial interiors and any stationary
   positive first-order source on the three symbols. Test the
   cancellation on an asymmetric transition matrix and for gaps
   sharing delimiters. Check a tiny case with direct enumeration.
   Try to distinguish the laws using **three** shorter window
   counts jointly. A difference for the single-window summary
   refutes equivalence. A third-window difference is required
   for the proposed memory witness.
3. Check stationarity and genuinely unbounded memory by two
   explicit positive-probability histories with the same long
   suffix. Restrict the claim if the dependence survives only
   in an unobserved variable. Preserve the observed negative
   result on the original local exchanges.

No outcome here can establish a biological memory length,
speaker identity or a recipient. No new sample or translation check.
