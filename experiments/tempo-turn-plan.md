# When A reverses tempo, which side of the turn does B follow?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory, before scoring

Compare the same two B openings against opposite changes in A before and after B returns. Only the earlier direction was available in time. Related #12, #61, #310 and #583.

[Shared rhythm](../theories/current/shared-rhythm.md) ·
[S19A](../SOURCES.md#s19a-retagged-deployment), reused and already
studied including paired starts, so no independent replication. Take
sw106a 114b 119a 061b 078a 085a 090a for development and sw091a
097a 100b 103a 115b 133a 134a for later replay. One tag per date,
stay inside REC. Use local Whale labels. No identity, hearing,
causation or silence claim. Fixed comparisons, no fitted parameters.

1. Use five consecutive starts A B A B A with A nonfocal throughout
   and B focal throughout. This orientation prevents reversing the
   question automatically in the next window. Require distinct roles,
   untied starts, first intervals observed, each next start within
   eight seconds and at least 100 ms after the preceding second mark.
   At the fourth onset predict B's first interval will move in the
   direction of A's preceding change. No B call may still be running
   from its prior entry. Require the corresponding A history too.
2. Keep opposite strict changes in A (a peak or trough in first
   intervals), known only after the fifth opening. B can agree with
   only one side. Credit half for an unchanged B. A win for the future
   direction has no causal interpretation. Compute agreement with the
   earlier direction. Compare all nonzero cyclic shifts of B changes
   within REC and ordered role pair among eligible peaks and troughs.
   This preserves prevalence. Report peak and trough results, hard
   cases with all three changes at least 5 ms, and earliest disjoint
   five-row windows.
3. Require 20 turns over three dates in development, eight over two
   later, else that panel is inconclusive. Require ≥55% in development,
   above half after any date deletion and later, and a positive gain
   over rotations on shared support. A supported miss retires the
   prediction. Bound support with just alternating labels and a turn
   inside the eight-second windows if the clean sample is scarce.

Use equal date means over contributing dates. Show deletion of each
date, counts, examples, missing evidence and a 2 ms other-row collision
screen on the same tag. Check independently. Replay
`python3 -I experiments/tempo_turn.py "$D/S19A/roles.csv" --details`.
