# The surface improves recovery but accepts substitutes on every date

The [independent recount](count-plan.md) reconstructs the original 308 marks in 140 snapshots. Requiring competitors leaves 275 marks and 825 hidden-receiver queries. The expanded surface gives 642 correct, four wrong and 179 withheld. Triangle bounds give 307 correct, two wrong and 516 withheld.

Averaging dates equally, correct choices rise from 30.93% to 76.76%. The gain ranges from 35.17 to 52.55 percentage points after dropping one date. Three dates have at least 30 queries. All four exceed the 5% removal limit. With the designated track hidden, the surface selects a substitute in 152/825 queries (19.46% with equal dates), compared with 329/825 (43.88%) for bounds.

Run `python -IB experiments/id-buoycontest/count.py` from the repository root. [Aggregate counts](count.txt) include any rival admitted and unique assignments after removal. [The program](count.py) uses the [#3588 reader and geometry](../bearing-neighbors/check.py) and independently selects and scores competing tracks from the [credited WhaleSonic tables](../bearing-neighbors/README.md#reproduction-and-credits). The reference times are synthetically aligned. Prior four-receiver selection and reuse of marks limit interpretation to this conditional contest.
