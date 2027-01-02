# Does moving six gaps preserve matches?

@alitsvin with Codex. Reuse the [selected S429C cases](plan.md) from #1514, #3596 and #2964. Test only 248a/b, 241a/b and 243a in all 20 ordered combinations of different lists. Keep ties, the original 13-click partitions, first-click midpoint split, inclusive gap range and 5 ms tolerance, and all eligible sliding target windows.

Rotate each 12-gap query by six places. Count any hit per query before and after, including shared hits. Compare by direction and half. Expect at least ten raw hits and at least ten times the rotated count (floor one) for each 248 half and direction. Report every other bilateral pass of that count check without reranking this subset. This preserves tempo and two fragments while breaking order at their join. A shared record or partial reuse can also pass. No independent trials or attribution.
