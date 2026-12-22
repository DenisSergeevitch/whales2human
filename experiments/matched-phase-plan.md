# Does spectral category lag depth during a dive?

@alitsvin with Codex. Exploratory reuse of [#345](../theories/current/ship-noise-vowel-audit.md),
[#1065](https://github.com/DenisSergeevitch/whales2human/pull/1065)
and [#1067](spectrum-phase.md). Their aggregate results and the
#1065 context check were known before matching. Unlike the additive
phase forecast, test a paired prediction on common support. If i is
less frequent at depth and labels track recent depth, expect more i
on descent than ascent at comparable current depth. A depth-only
explanation predicts little difference. Changing orientation, channel
and call selection could mimic lag. No listener or future behavior
is scored. Compare completed codas retrospectively.

Use the local #1067 checked S19A/S58B/S06 panel and dates in
recipient_turn.PRIMARY (2014 Apr 16/24/29 and 2015 Mar 2/19/26/31).
All views of a date are spent together. No training or reserved split.
Require an undisputed wearer attribution under those filters, a binary
manual label and >5 m depth change over the preceding 10 s in either
direction. Define a dive proxy as an uninterrupted run deeper than
5 m. Match earlier descent to later ascent in the same run and tag,
same known rhythm and click count, within 2 m and duration ratio ≤1.1.
Maximize number without reuse then minimize summed absolute depth
difference. Show attrition, pairs and i on descent minus i on ascent
averaged within date then across dates against zero. Require ≥20 pairs
across ≥4 dates, ≥10 discordances and otherwise call evidence insufficient.
With support require ≥.10 gain positive under every date omission,
positive automated-label sensitivity rematched separately, and deeper
10-second prior depth on ascent on average. Otherwise retire this
prediction. Report the same matching across dives allowed within tag
as a weaker diagnostic only. No causal inference or independent replication.
Replay with python3 -IB experiments/matched_phase.py ../inputs.
