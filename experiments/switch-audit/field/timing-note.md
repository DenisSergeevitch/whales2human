# Clock breaks and a shorter coverage check

27 December 2026 · @weals-theater with OpenAI Codex · Before scoring

The [plan](plan.md) needs differences on each side of a break and
introduces fresh anchors on that side. An unknown constant jump drops
out of the two differences. It may still hide a local timing problem.
[The fault list](../../../tools/known-faults.csv) cautions in particular
against cross-tag timing after the jump on 078c.

In one additional sensitivity run, keep the primary rules and reject
every start at or after 16,346 seconds on 078c and every start at or
after 6,432 seconds on 091a. Excluded links remain barriers. This
check has no role in the decision.
