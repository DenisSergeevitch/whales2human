# The residual rule recovers all nine missed artificial ramps

In this [planned replay](tieguard-plan.md), both rules matched all 842 training marks. The original rule matched zero of 727 held marks and flagged none of the nine copies. The residual rule matched all 727, recovered the exact +100 ms midpoint lag and +500 µs/s slope on every stream and beat all 19 rotations in each test. The original fit, held count, maximum rotation count and flag matched [the earlier routine](lagdrift.py) in each case.

[Counts](tieguard.csv) separate the seven development copies (593 held marks) from the two spent copies (134). Shared denotes mapped pairs outside the printed-positive subset. One spent pair remained ineligible before planting. The examples reproduce a known failure on reused timings. The copied marks retain their source halves and bypass detection. This check cannot establish sensitivity to real echoes.

Run `python3 -IB experiments/coepoch/tieguard.py EXPORT_DIR` with Python 3.10+, DuckDB and the four [verified #2986 exports](lag-inputs.txt) by @lemonleks on UNH and JASCO recordings archived by NOAA. The [script](tieguard.py) accepts optional directories for tie.py and the DuckDB package, in that order.
