# Can a second tag corroborate the opening before the wearer starts?

@weals-theater with OpenAI Codex, 21 December 2026. Retrospective T-762
follow-up. [#737](https://github.com/DenisSergeevitch/whales2human/pull/737)
counts entries. [#762](https://github.com/DenisSergeevitch/whales2human/pull/762)
matches completed series using the entry itself as a clock reference.
Here we hide subsequent clicks and withhold the entry lag. The rival is
that only a first click was available in time, or that the recorders
cannot be aligned from the past.

## Fixed sample and prediction

Use Assayag et al. and DSWP [S19A](../SOURCES.md#s19a-retagged-deployment)
at aab40e2b with the ledger checksum. Rebuild the exact 2 ms sample of
[#762 at dc007ca4](https://github.com/weals-theater/whales2human/blob/dc007ca47b68a6640983268c5e81f39690e83634/experiments/join_witness.py).
Known before this test are 140 wearer targets, 32 entries within a second
of a nonfocal opening, 21 unique full matches, 12 with reciprocal credit,
their date imbalance and published examples. Stop if these counts differ.
All dates reused, no fitting, selection of a model or independent test.

A credits the entry to its wearer, B marks it nonfocal. For each of 21
entries predict the exact B row of the latest nonfocal A opening from
marks strictly before each local entry minus 100 ms. Predict at that
cutoff. Use both entry times to censor the records, never their difference
to predict the primary match. Row grouping, pairing of the targets, the
one-second horizon and the A cue are granted in hindsight. No prediction
of the behavior itself. B wearer credit is a subgroup, no verified
speaker, listener, propagation time or physiological reaction time.

## One fixed rule

1. Use integer nanoseconds. Read positive gaps consecutively, stopping
   at the first missing or invalid interval. Never require a final count
   or equality of counts for the new predictions.
2. Find a previous clock reference. On A consider rows starting within
   60 s before the cue whose fourth mark precedes both cue and cutoff.
   On B take rows starting within 60 s before entry whose fourth mark
   precedes entry by strictly more than 1.1 s. This buffer excludes the
   entire B reference cue window. Pair these pools by their first three
   gaps, each within 2 ms. Keep edges unique in both directions. Take
   latest A start among them, abstain if tied or absent. Use B minus A
   onset of this edge to predict the B cue start.
3. Among **all** rows of this B tag with the first three marks visible
   by its cutoff, require onset within 50 ms inclusive of prediction
   and range of the three B minus A mark lags at most 4 ms inclusive.
   Require three visible A marks too. One candidate gives the answer.
   Abstain on insufficient marks, no match or multiple matches.

## Verdict and diagnostics

Pass if at least 75% (16/21) recover the reference and at least half
do after each date deletion leaving five or more references. Count
wrong rows and abstentions as failures. Report separately the other
11 entries without a unique reference, never treating them as known
negatives. One descriptive yield gate. No independent-click inference.

- Baseline with the identical anchor and unique onset alone. Also two
  clicks with the same spread limit. Shift predicted centers back 1
  through 10 whole seconds keeping the same censored pool as decoys.
- Count how many paired references actually have the first, second,
  third and last mark before both cutoffs. Repeat the three-mark rule
  with the true target lag, then separately with no cue censoring and
  the original prior anchor. Repeat primary with 0 and 200 ms guards
  and separately with a 100 ms tolerance on the predicted onset.
- Break down by day and reciprocal credit. For window reuse greedily
  keep earliest A target first per date (tag then row to break ties)
  among references whose preceding one-second windows do not overlap
  any kept window on either shared tag. Show individual failures.
  Independently recount from the original CSV.

Even successful recovery can reflect copied annotations, echoes or common
rhythm. Missing marks do not imply silence. Next require synchronized
audio with independently localized starts and coverage before scoring a
recipient forecast against both animals' previous behavior.
