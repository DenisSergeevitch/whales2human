# When overlapping calls finish in reverse order, who leads the next pair?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory, before scoring

Test whether the earlier finisher takes the next lead even when it began second. Compare the original onset order, prior personal clocks and shifted durations. Related #162, #569, #651 and #668.

[Shared rhythm](../theories/current/shared-rhythm.md) ·
[S19A](../SOURCES.md#s19a-retagged-deployment), reused and already
studied including paired starts, so no independent replication. Take
sw106a 114b 119a 061b 078a 085a 090a for development and sw091a
097a 100b 103a 115b 133a 134a for later replay. One tag per date,
stay inside REC. Use local Whale labels. No identity, hearing,
causation or silence claim. Fixed comparisons, no fitted parameters.

1. Take consecutive distinct local roles A then B starting over 25 ms
   apart with B beginning strictly before A ends. Complete rows. At
   300 ms after the later ending, require no additional start since B,
   no unresolved earlier row from the previous 30 s and no tied starts.
   Score only if the next two starts are one each of A and B, first
   at least 100 ms after decision, second within eight seconds of
   decision, separated by over 25 ms. The two returns need not overlap.
2. Primary disagreements are those in which B finished over 25 ms
   earlier. Predict B next. Report A-first and B-first counts versus
   cases where A finished over 25 ms earlier. No use of near ties.
   Compare with projecting each prior start interval from its most
   recent start when both have a previous start within 30 s. Rotate
   signed duration differences across scored pairs in REC and ordered
   roles, keeping observed start lags. Compare the fraction of B wins
   at real reversals vs fraction in shifted reversals, pooling all
   nonzero cyclic shifts within date. Take earliest disjoint four-row
   windows as a check.
3. Require at least 12 reversals over three dates in development and
   six over two later. Require ≥60% B wins in development, above half
   on deletion of any date and later, and positive contrast against
   preserved finishes and shifted reversals. A supported miss retires
   this prediction. If rare, bound possible tests allowing arbitrary
   follow-up order and dropping the waiting, coverage and tie gates.
   Also report how many eligible pairs would have to reverse to reach
   the support floor.

Use equal date means over contributing dates. Show deletion of each
date, counts, examples, missing evidence and a 2 ms other-row collision
screen on the same tag. Check independently. Replay
`python3 -I experiments/finish_lead.py "$D/S19A/roles.csv" --details`.
