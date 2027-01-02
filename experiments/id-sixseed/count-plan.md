# Independent six-mark selection recount

@alitsvin with Codex. The [#3615 aggregate results](../six-in-mixtures/README.md) are known. Check the [two-history plan](plan.md) by rebuilding every clip's prediction digest from the frozen tables before using survival labels. Preserve held order and pair boundaries.

Enumerate all ordered-by-index endpoint pairs. Require separation ≥6 except for unrestricted P. Maximize exact decimal P sum, binary D sum or constant for earliest, preferring the lexicographically first maximum. Rank higher score first then earlier. Count infeasible clips as failures. Count first success, backup rescue, both histories intact and at least one per clip, then require both clips within mixture. Compute a separate hindsight ceiling over disjoint pairs, never use outcomes in ordinary choice. Check all nine omissions versus D and earliest. No source recovery inference.
