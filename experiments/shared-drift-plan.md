# Does one opening predict the common tempo change of two returning roles?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory, before scoring

Predict the geometric mean opening of two other roles when both return. Separate a common shift from convergence by asking whether A predicts movement even outside their previous range. Related #668, #310, #684 and #583.

[Shared rhythm](../theories/current/shared-rhythm.md) ·
[S19A](../SOURCES.md#s19a-retagged-deployment), reused and already
studied including paired starts, so no independent replication. Take
sw106a 114b 119a 061b 078a 085a 090a for development and sw091a
097a 100b 103a 115b 133a 134a for later replay. One tag per date,
stay inside REC. Use local Whale labels. No identity, hearing,
causation or silence claim. Fixed comparisons, no fitted parameters.

1. Preserve #668's order-blind eligibility. At 600 ms from A onset
   require its second mark, no new start or onset tie and a clean
   30 s history (unique starts, complete earlier rows ended before A).
   Use latest two distinct other roles B and C. Score when the first
   return of each is 0.1–12 s after decision, more than 25 ms apart,
   with both first intervals recorded. Other starts may intervene.
   We already know the 77 and four orders from #668. This is a new
   paired acoustic endpoint conditional on both returns.
2. Predict the mean log opening gap of the two returns. Start at the
   mean of each role's last log gap. Move it one quarter toward A's
   log gap. Compare absolute error on the same cases. Also use each
   candidate's own median log gap over the last three within history
   (or all available). Replace A by all other issued A openings within
   REC and role, averaging alternative losses per case. Check whether
   both move toward A, particularly if A was outside their range.
   Break out cases where a role had already started its next return
   before the other's opening completed. Take earliest cases not
   reusing either return and bound sensitivity to repeated targets.
3. Require 20 pairs across three development dates. Success needs
   .005 lower mean absolute log error than persistence, positive gain
   dropping any date and on disjoint returns, beating the median
   history and substituted A on shared support. A supported miss
   retires this fixed rule. Later dates descriptive only given #668.

Use equal date means over contributing dates. Show deletion of each
date, counts, examples, missing evidence and a 2 ms other-row collision
screen on the same tag. Check independently. Replay
`python3 -I experiments/shared_drift.py "$D/S19A/roles.csv" --details`.
