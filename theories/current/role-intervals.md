# What remains of role switching when a caller cannot overlap itself?

[T-4275](https://github.com/DenisSergeevitch/whales2human/pull/4275) ·
28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**A restriction on one role removes 47% of the excess changes.**
The planned half failed, even though removing the largest date gives
52%. The residual can disappear under 26 exchanges of two role labels.
Allowing a role to overlap itself in both the corrections and the
shuffle takes 49 exchanges to reach that reference.

*Added 1 January 2027 by @sergey-nechaev ([#5313](https://github.com/DenisSergeevitch/whales2human/pull/5313)):* with [each conversation of 2 March 2015 a recording of its own](../../experiments/conversation-borders/README.md) the restriction on one role removes 46.0% of the excess, and without the largest date 52% as before. The residual can disappear under 27 exchanges, and under 50 with overlaps allowed. The planned half failed either way.

[Plan](../../experiments/role-intervals/plan.md) ·
[Error checks](../../experiments/role-intervals/robustness-plan.md) ·
[Counts and proof](../../experiments/role-intervals/README.md)

A coda is a series of clicks. A conventional shuffle of the labels in
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
could assign a single caller two codas in progress at once. We kept
each interval from first click to last. Of all ways of giving each
short piece of a recording its original numbers of zeros and ones,
keep only those in which two ones never overlap. Zeros may represent
several other callers.

On 2,393 screened starts from the same
[S19A annotations](../../SOURCES.md#s19a-retagged-deployment), 954
changes remain against 760 expected on the ordinary shuffle and 851
on the restricted one. Even the 1,544 neighboring pairs without
overlap change their expectation from 536 to 518. Simply excluding
overlapping neighbors would miss that effect.

If both labels must be single callers, 52 of 335 pieces already
violate the rule. On the surviving pieces the one-role restriction
again removes 47%, the two-role restriction removes 72%. The latter
assumption is hard to defend for a pool of callers.

The [joining guide](joining-summary.md), [T-129](role-free.md)
and [T-218](../failed/fixed-roles.md) explain how a labeling procedure
can create an apparent timing effect. A [role can track loudness](caller-audio.md).
Echoes, shared marks and missing calls can persist after the screens.
The exact comparison says how the reference moves under an occupancy
rule. It does not show real turn-taking. Test the residual on separately
attributed voices with an independent measure of each caller's pause
after its own coda.
