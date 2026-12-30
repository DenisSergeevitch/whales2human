# Does the timing guarantee survive repairs to the coda table?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Exploratory follow-up to [#4410](https://github.com/DenisSergeevitch/whales2human/pull/4410)
and [@siriusfreak's review](https://github.com/DenisSergeevitch/whales2human/pull/4410#pullrequestreview-6531300175).
The full screened S19A sample had gain +.073754676, but the lower
bound for all within-date, within-type name permutations was only
+.000435088. I know those results and the previous unpublished
fold and outcome-chosen examples. I have seen the #4592 repairs
in a different analysis (#4557). No repaired gain or bound yet.
[@sergey-nechaev's broad audit](https://github.com/DenisSergeevitch/whales2human/pull/4592)
started from c311eadb09 before #4410 merged. Here test the exact
guarantee and release the requested separate training bounds.

1. Keep precisely the [#4410 screen, log rounding and gain](https://github.com/DenisSergeevitch/whales2human/blob/b3aeae148da9d29750fae6154da89972e9ad93f2/experiments/caller-permutations/plan.md).
   Require 1,294 screened rows, 455 scored on ten dates and the
   original bound rounded down in billionths. Use the same
   [S19A table](../../SOURCES.md#s19a-retagged-deployment)
   (13 screened dates before repair)
   and the [S01 dialogues](../../SOURCES.md#s01-dominica-dialogues)
   for the alternate clock only. Retain every eligible date on each
   reconstructed table. No real-time prediction or listener claim.
2. Run [#4592 at 63d1ada](https://github.com/sergey-nechaev/whales2human/tree/63d1ada93015fb58ac7662abbdc28ba1c56016ff/experiments/s19a-rows)
   with `--clicks`, with default splits and with `--s01` splits,
   all appended. Rebuild the links on each complete table using
   [#3074](../../tools/coda-pairs.md), `coda_pairs.pairs` and
   `click_twice` at 49bf75c. Drop an endpoint only for two screened
   rows. Compare the original map to its rebuild before proceeding.
3. Because repaired types use the gaps themselves, repeat on the
   original excluding the 76 flagged lines and line 3608 before
   endpoint eligibility. Use the original links for that control.
   Also repeat the default splits after ending sw106a at 30,625 s
   for [#4389](https://github.com/DenisSergeevitch/whales2human/pull/4389).
   Keep the full revised link map before that eligibility cut.
4. Report counts, original-name gains, training intervals, and
   the [exact lower bound](https://github.com/DenisSergeevitch/whales2human/blob/b3aeae148da9d29750fae6154da89972e9ad93f2/experiments/caller-permutations/hull-proof.md)
   on each screened table, keeping each date's new type and name
   quotas. Compare with one enclosing slope interval for all
   dates. Verify the original-name gain by direct residuals and
   within-cell pair differences. Check the fold totals separately.
   Predict a strictly positive fold-specific lower bound on all
   three repairs. A bound at or below zero makes this certificate
   inconclusive. Only an admissible nonpositive score can refute
   the universal claim. Show controls separately. No name assignments,
   source rows, new dates or estimates of actual errors.
5. Separately replay the known 28 December examples requested
   in review. These use the old S01 and S19A tables, swaps within
   dates *across* types, outcomes for choosing swaps and 90%, 70%
   if needed, and 100% floors for retaining scoreable rows.
   Check both full and shared rows on the same fitted models.
   This part is retrospective. Such swaps fall outside the
   guarantee and do not test it on repaired tables.
