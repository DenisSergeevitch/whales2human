# Audit of pulse measurements after review

[T-497](../theories/current/switch-flag.md) · @weals-theater with OpenAI Codex · 2026-12-21

We have seen the [first report](https://github.com/weals-theater/whales2human/blob/f2dc64f084ca2cd4b0b0a3634ae65d31fa14a169/theories/current/switch-flag.md)
and [@siriusfreak's recount and suggested checks](https://github.com/DenisSergeevitch/whales2human/pull/497#pullrequestreview-6437218924).
The reviewer disclosed prior work in #71. All checks below are exploratory.
Keep the [original rule](switch-flag-plan.md), including exact decimal
joins, strict changes over 0.10 ms, both S01/S19A releases and all
original counts. No new dates, caller labels, training or prediction
of a listener's behavior. Assess a flag at the end of the second coda.

1. A spuriously low per-coda median could inflate a single recorder's
   apparent advantage. Apply the reviewer's 2 ms floor to **each** of
   the four recorder/coda medians. Drop the whole transition if any
   is below the floor. No bridging or relabeling. Show excluded rows,
   lost switches and repeats, and the same three decisions on the
   same surviving pairs. Low medians alone cannot prove an error.
2. For both primary and all transitions show pooled hits, false
   flags, sensitivity minus false-positive rate (J), and the planned
   equal-weight mean of J over dates with both classes. Include daily
   counts at 0.10 ms. Sweep 0.00 through 0.30 ms in steps of 0.01
   on both samples before and after screening. Keep strict inequality
   and the shared sign. Report rankings and the counterexample's
   threshold margin. Do not select a replacement cutoff.
3. Vary one precision decision at a time and together. Relax only
   the S01/S19A inter-click gap comparison to an absolute tolerance
   of 0.000001 s per gap. Separately recompute medians and differences
   in ordinary binary floating point without rounding. Check rows
   2544 and 3493/3587 → 3494/3588, list affected transitions and
   denominators. Preserve the original S01 alignment and timeline.
4. Compare the change of the median B-minus-A arrival lag over all
   matched clicks to the first-click change on the flagged repeat.
   Report the reviewer's timing subset (absolute median-lag change
   above 0.3 ms for a switch, at most 0.2 ms for a repeat) as a
   label-conditioned diagnostic only. Count distinct primary switch
   codas and assess clustering by splitting the ordered retained links
   on the same tag pair at A-start gaps over 120 s. Show the range of
   J differences when dropping one such group at a time on the mixed
   primary date, without making a claim about independent trials.
   Abstain when either class is missing. Check the decisive counts
   independently. A verdict still needs two mixed dates in the
   primary sample and an independent reference for biological claims.
