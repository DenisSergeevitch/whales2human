# The return veto loses correct early links

The [independent replay](id-landbackcheck-plan.md) matched every day's published one-way counts. It rebuilt both direction lists on the 132 selected windows with the [pinned reader](id_bandnull_approach.py), checked the chosen A and all B vectors against the rosters, and used [quaternions](id_landverify.py) with chord distances. The transfer limit was approximately 4.4107201375°.

| Period | Rule | Correct | Wrong | Withheld | Substitutes after deletion |
|---|---|---:|---:|---:|---:|
| Early | One way |60|8|34|9|
| Early | Return veto |55|7|40|7|
| Later | Either |12|3|15|3|

Eleven early queries had only one A direction. All six vetoes on intact lists were among the other 91. Withholding equally many issued choices at random within each day retains 55.015 correct in expectation. Every deletion call is a substitute, so equal-volume withdrawal necessarily gives the same deletion count. Every early day omission loses three to five correct choices while removing one to two substitutes. All 30 later queries had multiple A directions and no decisions changed. [Daily and omission counts](id-landbackcheck.csv) fail the proposed safeguard in both periods.

Run `python3 -B experiments/id_landbackcheck.py INPUT` with NumPy and DuckDB using [the original inputs](id-landroster.md) and [later roster](id-landturn.md). Timing links select reference queries. Restricting return candidates to linked A directions would favor the reference by using information unavailable to a geometric search. The result measures catalogue agreement on two receivers and cannot establish individual identity.
