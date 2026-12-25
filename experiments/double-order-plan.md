# After two starts by A, does B reproduce their opening order?

@weals-theater with OpenAI Codex · 2026-12-21 · exploratory, before scoring

Test whether two B openings repeat the order of two consecutive A openings once B's first opening is known. Contrast copying the order with reversing it, own history and keeping B unchanged. Related #92, #161, #271, #310, #664 and #697.

[Shared rhythm](../theories/current/shared-rhythm.md) ·
[S19A](../SOURCES.md#s19a-retagged-deployment), reused and already
studied including paired starts, so no independent replication. Take
sw106a 114b 119a 061b 078a 085a 090a for development and sw091a
097a 100b 103a 115b 133a 134a for later replay. One tag per date,
stay inside REC. Use local Whale labels. No identity, hearing,
causation or silence claim. Fixed comparisons, no fitted parameters.

1. Take three consecutive starts A A B, within eight seconds per
   step, distinct roles, untied starts, complete A rows, no A
   self-overlap. Require A's second opening available at least
   100 ms before B's first start. At B's second mark forecast
   B's next first gap. No further onset through decision. Condition
   on B's next marked start 100 ms to eight seconds later with
   both first gaps available, no self-overlap or tied target.
   Other calls may intervene. Report consecutive A A B B alone.
2. Transfer half of the signed log ratio of A's openings to B's
   first log gap. Compare absolute log error with B unchanged,
   reversing the order, and using B's median of up to three most
   recent log openings through decision within 30 s. Compare all
   nonzero cyclic shifts of A contrasts within REC and ordered
   roles. Show straight vs reversed ordering wins, ties, A changes
   of at least 10%, and earliest disjoint four-row windows.
3. Require 20 trials over three dates in development, eight over two
   later. Require .005 lower absolute log error than repetition in
   development, positive after each date removal and later. Require
   lower development loss than reversal, median and substitutions on
   shared support. A supported miss retires this rule. If scarce
   report the number of consecutive A A B starts with any timely
   second B before timing quality gates. Test for shared trends
   by comparing the contrast to B's preceding change in history.

Use equal date means over contributing dates. Show deletion of each
date, counts, examples, missing evidence and a 2 ms other-row collision
screen on the same tag. Check independently. Replay
`python3 -I experiments/double_order.py "$D/S19A/roles.csv" --details`.
