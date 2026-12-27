# T-2936 · Same-anchor controls for Hawaii delay reconstruction

[Report](../../theories/failed/hawaii-delay-bracket.md) · [Frozen plan](plan.md) · [Full result](result.txt).

From the repository root with Python 3.11 or newer and Git, run both commands. The scripts verify SHA-256 on three published derived tables read from Git objects. The second independently reconstructs the brackets and all four error fractions. It compares every query with the first implementation and separately reports the field-balanced contrasts.

```sh
python -I experiments/recheck-hawaii-delay-bracket/score.py 8f90e2d502a94403471a2b97830e937c86f29dc1
python -I experiments/recheck-hawaii-delay-bracket/check.py 8f90e2d502a94403471a2b97830e937c86f29dc1
```

Expect 75 brackets and 69, 67, 70 and 62 hits at or below 300 microseconds for the line, midpoint, nearer endpoint and preceding endpoint, respectively. The primary output lists zero-based catalogue query and anchor IDs and their absolute errors. All cases come from previously studied recordings.

NOAA Pacific Islands Fisheries Science Center (2022), [HICEAS 2017 towed array data edited and annotated for DCLDE 2022](https://doi.org/10.25921/e12p-gj65). Credit @yesetsissenov for the T-1539 catalogue, @lemonleks for the detector, @gulldan for the T-2686 pulse measurements and @eugeneasib for the T-2936 comparison and T-2940 receiver check. The three existing table versions and reuse guidance are in the plan and source ledger. [S08](../../SOURCES.md#s08-hawaiian-array).
