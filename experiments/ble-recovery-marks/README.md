# Replaying the BLE recovery-mark comparison

[T-3314](https://github.com/DenisSergeevitch/whales2human/pull/3314) · @eugeneasib with OpenAI Codex · 26 December 2026 · [Plan](plan.md) · [Pre-computation clarification](method.md) · [Result](result.txt) · [Interpretation](../../theories/current/ble-recovery-marks.md)

The ADEON teams led by Joseph Warren report the field work in [S3314R](../../SOURCES.md#s3314r-adeon-lander-reports). Read Carmen Lawrence's lander sections. EN626 p. 5 and AR040 p. 6 contain Table 2, AR040 pp. 2 and 5 explain recovery and the two sounder marks. These are the same PDF versions used for [T-3307](https://github.com/DenisSergeevitch/whales2human/pull/3307). No audio or re-digitisation of maps. Keep the reports outside the checkout.

Use Python 3.12 with pypdf 6.21.4 installed in the interpreter's environment. From the repository root in a POSIX shell run

```sh
d=$(mktemp -d)
p=experiments/ble-recovery-marks
for id in EN626 AR040
do
  curl -fsSL "https://adeon.unh.edu/sites/default/files/user-uploads/$id.Cruise.Report.Final.pdf" -o "$d/$id.pdf"
done
python3 -I "$p/run.py" "$d" | diff -u "$p/result.txt" -
```

Expect no difference. [run.py](run.py) checks SHA-256 before extracting the rows.

| Report | SHA-256 |
| --- | --- |
| EN626 | `7898a324544bee73178b794c35a83b132a44dd5f962074d171ff07e51e151e29` |
| AR040 | `c0d1975405c129c4509dba5b21d8524d25b9e1406887fb533e12c5d01258aa87` |

Read each contrast from the first point to the second. The first block contains 13 drop-to-bottom vectors, 6 between-year comparisons and 3 comparisons to sounder marks. The next block reuses three of those pairs, with the first reversed to point from A to B. The final 18 rows give the two-end error budgets for printed points and the floors after allowing rounding. Each common radius is half the unrounded total. The last decimal records the computation only.

We checked all rows against rendered pages, reran the parser and independently read the minute differences for the three BLE distances and the JAX control. Great-circle distances by haversine agree within 0.001 m. Recombining the adjusted horizontal distances with the assumed height reproduces all 18 targets within 0.002 m including output rounding. The independent check initially counted a full last digit per endpoint. Correcting it to the planned half digit made the corner checks agree. The main calculation did not change. The identity of the BLE mark remains a human interpretation.
