# Additional controls for the same labeling test

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Dated before scoring, after writing the [initial design](plan.md).
The predictions and samples for the decisions stand.

1. An exclusion based on both labels being one depends on the very
   assignments being shuffled. As a sensitivity check, keep the same
   rows only if they also lack any cross-tag S19A link in the paired
   list, including part zero. Apply this removal at the same time as
   all other flags. Split and test as before. Report this stricter
   comparison separately. None of the screens can detect all errors.
2. On the primary panel split the sums of observed changes and of both
   reference means between adjacent pairs with and without strict
   interval overlap. Show also how often two successive labels must
   differ in **every** admissible labeling. This separates fixed
   contributions from differences in their weights.
3. How many opposing label errors could erase any residual? For the
   primary single-stream model and separately where both streams are
   constrained, use only the screened pieces on which the observed
   order is admissible under that model. Keep the roster, intervals,
   piece boundaries and counts in each piece fixed. Allow any corrected
   labeling satisfying those same constraints. A pair of corrections
   changes one zero to one and one one to zero in the same piece.
   Only the final labeling has to be admissible. Minimize the number
   of such pairs to reach S at or below that model's reference mean.
   Report zero if already reached. Give the preceding best S, check
   an attaining assignment privately and repeat after excluding the
   same largest date. Compare with unrestricted corrections to the
   unrestricted reference on **identical support**. This is a different
   budget from the unrestricted individual flips of #3974.
4. Independently of exchanges, omit each single listed start in turn
   from the primary screened admissible pieces as a hypothetical
   false report. Close up the sequence, always keeping the same piece,
   even across a newly exposed long gap. Discard empty pieces. Recount
   roles and compute both new reference means from scratch. Give
   the range of S−F and of 2(F−U)−(S−U) over these cases. No re-screening
   or reinstatement, no simultaneous edits. This checks local leverage
   conditional on the original selection, not the entire error process.
