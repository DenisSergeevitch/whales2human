# Independent transfer counts

The [planned recount](recount-plan.md) falls short of a majority even at recording coverage. Of 21 shared cases, 13 lack coverage, three more lack a mutual match, two fail the pulse comparison and three pass. All five retrieved cases meet the angle criterion. The three successes span three company pairs, three group-dates and three deployments. The original denominators were nine pairs and six group-dates.

| Set | Total | Covered | Mapped | Lone singleton | Pulses available | Passed |
|---|---:|---:|---:|---:|---:|---:|
| Test links |407|153|110|106|87|78|
| Test cases |21|8|5|5|5|3|
| Development links |196|196|136|134|110|95|
| Development cases |29|29|12|12|9|3|

The [group counts](recount.csv) use company sets for the pair columns (one appearance for a link), and company group-dates for day columns. Unknown day labels affect no covered comparisons. The apart column applies the bearing test after singleton retrieval, independently of pulses. All 12 retrieved development cases meet it.

Run `python3 -IB experiments/coepoch/recount.py` with Python 3.10+ and both pinned histories. The [code](recount.py) shares [#3130 matching](../recheck-company-identity/score.py), verifies Git blobs and independently compares exact overlap fractions within recordings. Only cells at or above 4/5 can tie or beat a qualifying cell. [#2986](../../tools/whale-minutes.md) by @lemonleks builds on @abarsegov's tracking of UNH and JASCO recordings archived by NOAA. These extractions share data and methods. Agreement cannot validate biological identity.
