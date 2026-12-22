# Does a repeated handoff preserve the pause after the last click?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory, before scoring

On alternating starts compare repeating the signed A-end to B-start pause with repeating the onset lag as A changes duration. Score only forecasts that diverge, with a personal B clock and duration controls. Related #69, #138, #274, #376, #409 and #611.

[Shared rhythm](../theories/current/shared-rhythm.md) ·
[S19A](../SOURCES.md#s19a-retagged-deployment), reused and already
studied including paired starts, so no independent replication. Take
sw106a 114b 119a 061b 078a 085a 090a for development and sw091a
097a 100b 103a 115b 133a 134a for later replay. One tag per date,
stay inside REC. Use local Whale labels. No identity, hearing,
causation or silence claim. Fixed comparisons, no fitted parameters.

1. Use consecutive A B A starts within eight seconds per step,
   complete rows with unique starts, distinct roles, no self-overlap.
   At 200 ms after the second A ends require B's previous row ended
   before the decision and no further start since A. Score when the
   next start is B between 100 ms and eight seconds after decision.
   A repeated first pause may be negative (prior overlap).
2. Repeat either B's prior signed delay from the last click of A
   or its prior delay from A onset, relative to the current anchor.
   Clip both to the scoring window. When predictions differ by at
   least 100 ms expect the end anchor to save 20 ms in absolute
   error over onset. Report unclipped cases, longer and shorter A,
   same-count A pairs and earliest disjoint four-row windows.
3. Compare the midpoint, B's prior period if an earlier B in the
   preceding 30 s exists, and all nonzero circular substitutions of
   A duration changes across scored REC and ordered roles. Apply
   substituted change to the raw onset forecast before clipping.
   Separate B predictions already overdue. Report all small
   differences too. Require 20 disagreements over three development
   dates, eight over two later. Require target gain in development,
   positive under any date deletion and later, and lower development
   loss than midpoint and substitutions on common support. Supported
   failure retires this rule. Insufficient support stays inconclusive.

Use equal date means over contributing dates. Show deletion of each
date, counts, examples, missing evidence and a 2 ms other-row collision
screen on the same tag. Check independently. Replay
`python3 -I experiments/pause_anchor.py "$D/S19A/roles.csv" --details`.
