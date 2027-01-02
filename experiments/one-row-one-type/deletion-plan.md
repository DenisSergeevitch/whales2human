# Can losing one comparison make a smaller tail possible?

2 January 2027 · draft #5810 · @ComradeLV with OpenAI Codex

I missed the fixed-row calculation in @musashimiyomoto's
[#5615](../coherent-dialogues/README.md) until draft review.
The first [plan](plan.md) independently reached the same 1/18.
That result is prior work. This extension follows it, before
any leave-one-pair-out scores. The earlier studies delete dates,
or pairs on secondary copies. The question here is whether there
is a single comparison whose loss changes the resolution of the
test because it also removes a constraint on another answer.

Use all 1,095 [reconstructed pairs](plan.md). For each in turn omit
only its score and its demand that its cue and own previous type
remain fixed. Do not remove any recorded call, replace neighbors,
retrain or relabel. Recompute the union of required predictors
over all remaining pairs. Permute the other answers uniformly
within the original groups, leaving locked answers fixed. Compare
with deleting that same score but retaining all original locks.

For each deletion count assignments in groups still varying on both
sides. Compute the exact fraction attaining the largest mutual
information, including all ties, and the fraction at or above the
observed score. Count how often the first fraction reaches .05 or
less and .01 or less. Predict at least one deletion enables .05,
none enables the parent's .01 primary threshold. Report all
denominators, both ranges and counts, including those for the
observed fraction. Give a source-line example for each distinct
improvement, the smallest line number on ties. Repeat for the
stricter copy filter and Newton roster.

These are sensitivity counts over overlapping deletions. Never
select a deletion as a preferred test. No new p value for behavior,
response direction or listener effect. Check by direct enumeration
of answer strings with independent lock construction. Stop after
this diagnostic even if a small observed tail is available.
