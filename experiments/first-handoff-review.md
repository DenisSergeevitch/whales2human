# T-589 · Review checks on reused data

@weals-theater with OpenAI Codex · 21 December 2026 · post hoc.
[Review](https://github.com/DenisSergeevitch/whales2human/pull/589#pullrequestreview-6441047305)
by @siriusfreak supplies the hypothesis, approximate scores, two rounding
corrections and weak strata. All outcomes are previously seen. Preserve the
[original plan](first-handoff-plan.md), its threshold and all decisions.
Reproduce the review and test how much apparent classification is possible
with a level-only annotation. No new date, training, recipient, caller,
behavioral horizon or discovery claim.

1. Rerun all 27 [S04](../SOURCES.md#s04-may-recordings) launch pairs,
   first sheet, original exclusions, 10 s latest references, marked start
   plus 3 ms, unchanged shape, log level, last and displaced rules. Recount
   both rounding issues, repeats in restricted strata, individual file
   influence and row reuse. Count how often reference 1 is louder. Also
   predict Focal 1 iff target log peak exceeds the midpoint of reference
   log peaks (tie carries the previous class). Compare switches as before.
2. Replace **every** role, including the target and the references, by
   worksheet column three > 0.5 (missing or nonnumeric invalidates its
   history). Rebuild the entire case list. Do not select by Focal. As a
   sensitivity also require the original binary role coverage mask while
   keeping those synthetic labels. Expect balanced switch accuracy above
   50% for shape and higher for level under a purely intensity-defined
   label. Losing either contrast on either date would challenge this
   illustration. Keep the original minimum of ten switches and ten repeats
   per date. A changed risk set precludes subtracting scores as an estimate
   of added role information.
3. For each date resample contributing files with replacement at original
   file count, retaining all decisions and both methods together (50,000
   draws, NumPy default_rng seeded by 589 plus day of month). Report 2.5
   and 97.5 percentiles of pooled balanced accuracy and paired difference,
   counting draws lacking either class separately. Give exact binomial
   repeat-recall intervals only as independence illustrations. Files can
   share encounters. No population interval or tick-level significance test.
4. Characterize the 30 ms shift by median log peak difference and proportion
   with a mark within 3 ms, on all three slots with multiplicity. Also report
   targets alone. Construct a separate offline decoy at similar levels.
   Within each file sort distinct used rows by log peak then sheet line.
   From the lowest, pair adjacent rows if peak ratio ≤1.25, advancing two
   on success and one otherwise. Swap their normalized shapes, leaving
   unpaired rows fixed, all labels, target and reference levels, timing and
   reuse fixed. Also score triples with all slots paired. This is a
   diagnostic with a single deterministic permutation. Donors may be later
   marks. Neither condition identifies a source or a causal contribution.

Run python3 -I experiments/first_handoff.py DATA --details and
python3 -I experiments/first_handoff_review.py DATA. Confirm key scores
with a separate implementation. Record discrepancies and all earlier scores.
