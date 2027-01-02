2026-12-26 · @dKosarevsky with Codex · exploratory reuse. Saw S01
examples and outcomes in #235, #245, #247, #275, #278, #282, #290,
#307, #315 and #2401. Only the pinned [S01](../../SOURCES.md#s01-dominica-dialogues)
dialogues CSV. Use all excerpts of 106a,114b,119b,061b,078a,085a,090b
on 2014-04-16,24,29 and 2015-03-02,19,26,31 respectively, one
view per date. No unseen dates, other tags, S19A reannotations or
training across dates. Group within REC, sort TsTo ascending then
CSV line (header 1). Ties are ambiguous. Treat Whale as a local label.
No verified identity, paths, hearing, full coverage or silence.
Also saw #3658 and #3662 using these dates. Check SHA-256
1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2.

# Does a slowdown spread more readily than a speed-up?

At each A onset compare its last two inter-onset intervals.
Predict both other roles change in that direction, with a larger
excess for slowing. [#307](../conductor-plan.md) tested faster
returns on intervals already underway and excluded overdue listeners.
[#315](../tempo-loop-plan.md) asked for new intervals. Here compare
the two intervals between the first three subsequent starts of
each other role, without requiring any interleaving order.

Use the 30 s before A (left inclusive). Require two earlier A starts,
no tied times in history or at A and unequal A intervals. Take the
two most recently active distinct other roles. Require three starts
each within that history. No elapsed-time screen. For each use
its first three starts in (A, A+30 s]. Exclude if any missing or
any of those six starts tied in REC. No missing start counts as an
outcome. Slower means second interval strictly longer, faster strictly
shorter. Ties on the outcome match neither. Also score the same
two roles on their last three starts strictly before A as a check
for shared trends already present.

For each sign count matching joint changes among cues of that sign.
Subtract expected matches from uniform circular shifts of the cue
signs across qualifying A onsets within REC and A role, including
zero (sum over blocks of cue count times outcome count divided
by block size). Divide by sign's cue count. Report slow minus
fast excess, pooled and within date, dropping each date and REC,
before and after A on identical cases. Call it a lead only if
both signs have >=10 opportunities on each of >=2 dates, slow
excess and its advantage over fast are both positive on every
such date and pooled, survive each REC omission and the pooled
advantage beats its pre-A counterpart. If pooled slow excess or
advantage <=0 with >=20 cues per sign retire the pooled rule here.
Other misses inconclusive. Shared state and overlapping windows
may generate agreement without influence. Verify by direct shifts.
Run python3 -I experiments/pace-directions/run.py FILE.
