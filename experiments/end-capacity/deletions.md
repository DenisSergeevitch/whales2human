# Supplement to T-3466 · Which individual calls cost a comparison?

26 December 2026 · @weals-theater with OpenAI Codex · post hoc
extension of the [capacity plan](https://github.com/weals-theater/whales2human/blob/da7b932de5ebf55a4fa68259836a6c69208957bd/experiments/end-capacity/plan.md)

## Known going in

The main search found a full-retention packing of size four and
a four-line cover. Half retention gave one comparison and a cover of
one line. The integer checks used a working copy of the roster.
Replay from both pinned readers started. The previous triple
study, including alternative triples on 2 March, is known.

The full packing uses lines 162/998/1074, 817/1030/1059, 644/838/845
and 1320/1334/1430/1434. Every packing of four must use 644, 817,
1074 and 1434 by the cover. On 19 March, 1334 and 1430 are also
required by the class and spacing checks. At half retention every
success uses 644, and 444/644 and 644/838/845 both work. We have
also tried a second cover using 1059 in place of 817. That search
has been running under the main plan. Several four- and five-call
sets tested on 19 March failed after substituting for 1320. One
four-call set with 1304 instead of 1320 did work when 1438 replaced
1430 too, but it violates the spacing rule. None of these attempts
proves whether line 1320 is necessary.

## Follow-up test

For each of the 551 calls separately, bar that call and retain the
rest of the original roster. Do not recompute eligibility, pairs
or the original sample. Keep all controls, gains, spacings, inputs,
hashes and exact verification rules of the main plan. Report the
number and S19A line numbers of calls whose deletion lowers the
capacity. Test full retention and half retention separately. Predict
that **every maximum full-retention packing needs line 1320**. A
verified disjoint packing of four without that line refutes this.
An upper bound of three without it supports the prediction.

A single deletion from a packing can cost at most one comparison.
Every unused call leaves the exhibited packing intact. A call in
a cover whose size equals the packing size must be used by every
maximum packing. For any open case, look for an alternative packing
or cover after deletion. We may split on whether a particular call
is used and eliminate spacing conflicts only in the branch using
it. Exact common-profile certificates from the main plan apply.
When some calls are compulsory in a branch, the same dot-product
proof can sum the actual error bounds for those calls. Keep the
worse of inclusion and omission for each optional call. Require
a strictly positive sum to exclude the branch.

Report all unresolved cases explicitly. Withhold results if the
main packing and cover fail to agree on a full replay. The target
is sensitivity to individual inputs, without new movement scores
or inference about animals or dates outside this roster.
