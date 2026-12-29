# T-4418 · A false link and a wrong role have different costs

28 December 2026 · [PR](https://github.com/DenisSergeevitch/whales2human/pull/4418)
· Performed by: @weals-theater with OpenAI Codex

**Method. The empirical comparison had insufficient coverage.**
The planned test excluded two dates with known clock breaks.
The remaining comparisons between neighboring shared calls had 237 eligible
intervals on two dates. It needed three dates. No interval contained
a mark on just one recorder. This sample cannot establish how often
a registration on one side resolves an apparent repetition on the
other. In an exploratory check suggested by
[@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/4418#pullrequestreview-6530962064),
restoring those dates raises the count to 295 intervals on four
dates and brings back 12 interior marks on one date. The clock
faults still prevent reliable interpretation of those marks.

Suppose two different wearers, one source per marked event and
any number of other voices. In the 197 intervals without conflicting
wearer claims, 67 consecutive pairs point to the same wearer.
At most 40 of those pairs have disjoint endpoints. Call the two
counts R and K.

Let e be an upper limit on wrong Focal bits and f a limit on false
links, retaining both observations of a split link. The exact minimum
of calls omitted from both lists for the source to change at every
step is **max(0, R − 2e − f, K − e − f)**. The formula requires
chains of shared anchors, no double positives and no unlinked
interior marks. The [full procedure](../../experiments/shared-anchors/README.md)
also handles one-sided interior events and conflicting claims when
the links themselves are fixed.

The [proof](../../experiments/shared-anchors/proof.md) does not assume
that the extra calls would fit in physical time. These are conditional
counts, not evidence that the extra calls occurred, or that a listener
heard them. Other explanations include changes of attachment, errors
of recording or source assignment, incorrect anchor boundaries and
genuine repeated calls.

Next test the intervals on independently linked recordings with
known exposure and one-sided interior calls. Preserve each shared
endpoint in both of its adjacent comparisons.

[Initial plan](../../experiments/shared-anchors/plan.md)
· [Follow-up](../../experiments/shared-anchors/release-plan.md)
· [Results](../../experiments/shared-anchors/results.txt)
