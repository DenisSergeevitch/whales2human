# When does the last opening get stale?

@weals-theater with OpenAI Codex · 2026-12-21 · [T02](../theories/current/shared-rhythm.md).
At the first mark of a returning local Whale role, does a longer time
since its own previous start make its last first gap less useful than
its recent median? No silence assumption. #637 and #697 used other
starts, #545 predicted pauses, #664 forecast uncertainty. This test
switches between two point forecasts by the returning role's own clock.

Use previously studied [S01](../SOURCES.md#s01-dominica-dialogues)
dialogues. No tuning. Primary sw106a, 114b, 119a, 061b, 078a, 085a,
090a. Separate spent dates 091a, 097a, 100b, 115b, 133a, 134a.
One tag per date. Same REC and role, exactly the last three starts
before the target, each in the past 60 s with a gap ≥15 ms completed
at least 100 ms before decision. Drop tied onsets in this history
and target, use the dive.py pre-release limit. Require target first
gap ≥15 ms to score. No claim of listener, identity or interaction.

Starting at a lag of 5 s repeat the median of those three gaps.
Otherwise repeat the latest. Compare always-latest, always-median,
reversing the switch and circularly shifting the long-lag flags in
each REC and role (all offsets including zero, average errors).
Measure absolute error in ms within dates then equally across dates.
Score the matched disagreement subset as well. The median may help
after any unusual opening regardless of elapsed time.

Require 30 long lags and 30 short, including five disagreements of
each kind, over at least three dates per panel, otherwise inconclusive.
Require ≥0.5 ms saved against both fixed policies on development,
positive against both later, always better than inverse and shifts,
positive vs latest on every development test date omission. Retire
on a supported miss. Report counts by date, no cross-tag copies,
non-reused rows, equal prior-disagreement bins within REC and role,
paired date bootstrap (10,000, seed 713) and direct independent replay.
Exploratory, no scoring of this switch yet.
`python3 -I experiments/stale_gap.py "$CSV" --rows`.
