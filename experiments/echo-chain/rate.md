# The same mean spacing permits many false calls

Changing uniform intervals from 360–940 ms to 160–1140 ms keeps the mean at 650 ms. At the unchanged 250 ms veto, false two-source calls rose from **0/512 to 261/512**. Every wider cell exceeded the 5% ceiling. All 509 two-source passes survived. The [challenge](rate-plan.md) fails on specificity.

| Omission | Speed (m/s) | Wider exclusive passes | False calls | Two-source calls |
|---|---:|---:|---:|---:|
| 5% |0|127|113|128|
| 5% |2|127|112|128|
| 35% |0|31|19|127|
| 35% |2|27|17|126|

Each row has 128 minutes per regime. [All counts and worst omissions](rate.csv) include failed parent passes as abstentions. The original replay retained 507/512 two-source cases. The new distribution permits emissions closer than the assumed floor and changes dispersion. Different train lengths also move subsequent random draws. Reused seeds give dependent scenarios. The synthetic veto needs an independently supported spacing bound before any field use.

Run `python3 -IB experiments/echo-chain/rate.py` with Python 3.11. The [script](rate.py) verifies [@eugeneasib's generator](../echo-dependence/simulate.py) and locally overrides only the emission interval draw. No external data or threshold search.
