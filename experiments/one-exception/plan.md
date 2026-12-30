# Would the stopping guarantee survive one extra omitted start?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

This exploratory extension reuses all 14 S19A date groups in
[#4420](https://github.com/DenisSergeevitch/whales2human/pull/4420).
That analysis and [the independent review](https://github.com/DenisSergeevitch/whales2human/pull/4420#pullrequestreview-6533021861)
give the erasure cost and the audit risk at a uniform cap of one
omission per internal gap. A local follow-up already found an unsafe
first look when **every** gap could admit three. Here the severity
of a single violation is unknown. A feasible null completion with
one exceptional gap and a probability above 5% of crossing the old
boundary would distinguish failure under one additional omission
from failure only under widespread or larger violations.

## Hold everything else fixed

Use the [original plan](../audit-packets/plan.md), including the
S19A file from Assayag, Gero, Paradise and Diamant (SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`)
and [@ormeilu's register at the original plan](https://github.com/weals-theater/whales2human/blob/b1f6551717c0d907dc21574312bab981ee4df44e/tools/encounters.csv)
(LF SHA-256 `16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21`).
Report only aggregates. Terms for the source annotations remain unclear.
Use the [both-role cutoff](../audit-packets/cut-plan.md) as primary
following the [withdrawal of the earlier advice](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254).
Require 2,829 packets in 216 fixed blocks and 1,258 switches. Repeat
without the largest original date (1,563, 145, 697). Repeat both
analyses under the historical cut (2,863 and 1,597). These are separate
designs on overlapping data.

Keep the original advance allowance of 0.2 s, deletions, role changes,
possible reordering and the same definition of a defective packet.
Within blocks allow at most one missing start per gap between corrected
survivors, **except** that one such gap in the whole roster may have two.
The null is total corrected switches minus the sum of block shuffle
expectations at most zero.

## Tests and stopping conditions

1. Reproduce the old thresholds 78 and 45 and the adjacent positive
   scores. A proposed transferable bound is that deleting E excess
   omissions cannot increase switches and loses less than 2E of
   shuffle expectation when E is positive. Prove or refute this.
   Use exact rational arithmetic to bound the revised minimum number
   of defective packets from below. Seek a matching, directly verified
   reconstruction at fixed times, starting from the old optimum at
   one fewer packet and trying a second missing bit inside a charged
   gap. If bounds differ, run an exact optimization tracking use
   of the exceptional gap or report the remaining interval. Check
   the bound on short binary strings. Report a failed construction too.
2. Freeze each old sequential rule at its old threshold K. In the
   notation of [the original proof](../audit-packets/risk.md), cross
   when q(0,t,f) + q(floor(K/4),t,f) >= 40 q(K,t,f) on the reference
   support. Draw unseen packets uniformly without replacement. Keep
   conditional sensitivity at least 4/5 given the packet and every
   reached history. Compute exact probabilities with independent
   sensitivity 4/5 on defective packets and zero false positives, the
   attaining model by downward closure. Verify old risks and first
   clean looks. Compare the first clean look alone to **ever** crossing
   at the revised erasure cost, then recalibrate the same family to
   that cost. Check full crossing by two counts of random orders.
3. Call the old guarantee defeated only with an attainable null and
   a full crossing probability strictly above 1/20. Call it retained
   only with a proved worst-case upper bound at most 1/20. Otherwise
   leave it unresolved. Report every design separately. No claim about
   actual omissions, measured reviewer sensitivity, named whales,
   listeners or biological turn-taking follows from this exercise.
