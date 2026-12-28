# Does each competing direction need its own delay?

The [earlier replay](id-landforward.md) found persistent delays on
76 of 85 supported links. That analysis kept only unambiguous timing
links on these #3139 recordings. Here an early AMAR384 group must have
multiple AMAR705 timing partners. A common delay across directions
could explain apparent persistence even when shifting by ten seconds
breaks the effect. Compare the original delay with the actual delays
of other early partners for this very query.

Use the [ambiguous panel](id-landfork-plan.md) before 5 November.
Keep the first qualifying 384 group per file pair. Freeze detections
in the first half, assign the second half to those axes by the
[existing rule](id-landholdtime-plan.md) and count one-to-one
matches within ±15 ms, requiring at least six for a pass.
For every ordered pair of distinct 705 partners i and j, test
i at its own median lag and at j's median lag. Use all ordered
pairs and repeat on pairs with ≥6 later marks on each of the
three axes. Also report the supported pairs with absolute lag
difference >30 ms, for which the lag windows cannot overlap.
Report the number of ordered pairs but average within query first,
then across queries within each date and finally equally across dates.
Show both and neither pass, the two discordant outcomes, daily results
and omission range. One query is one recording pair. Repeated groups,
paths and shared clocks can induce dependence across recordings.

Require ≥20 queries on ≥5 dates for the supported disjoint comparison
and a positive own-minus-exchanged difference with equal date weights
even omitting each single date. Otherwise descriptive or failed.
This is a test of time alignment conditional on direction selection,
not of animal identity. No score on the ambiguous panel inspected.
