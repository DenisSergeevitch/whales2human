# Eight fourth matches against one expected on comparable openings

[Plan](id-echonull-plan.md) · [Code](id_echonull.py) · [Aggregates](id-echonull.csv)

Of 16 near pairs passing the three-click screen, **nine** had a
different recording in the same deployment with the later call's
click count and both opening intervals in the same respective 10 ms
bins. Eight continued at the fixed lag. Substituting just the next
interval from such a call gives **1.00 expected** on those same nine.
Dropping any one evaluation recording while retaining the donor pools
leaves 5–7 excess matches. Six of seven supported recordings are from
PHR B 13. None of the three passing PHR B 15 pairs had donor support.

| Near pairs | Supported | Recordings | Distinct calls in pairs | Distinct donors | Observed | Expected |
|---|---:|---:|---:|---:|---:|---:|
| Count and opening bins | 9/16 | 7 | 18 | 26 | 8 | 1.000 |
| Count only | 16/16 | 13 | 32 | 820 | 15 | 0.151 |

The broader comparison uses 1,860 donor opportunities with reuse.
The 1–3 s control has just one passing pair in one recording and cannot
support an omission check. Each pair contributes its fraction of
matching donors to the expectation. Linearity allows repeated donors
and shared draws. No independent-trial probability is inferred.
Opening bins preserve coarse rhythm only. Length uses later information,
and the fixed detector list retains the [known artifacts](distil-echoes/plan.md).
The excess does not distinguish echoes from other repeated detections.

Run `python3 -IB experiments/id_echonull.py` from the repository root.
The script checks the original [Pacific table](distil-echoes/pacific_calls.csv)
by @Tenischev in [#2975](../discoveries/distil-echoes.md), derived from
NOAA Pacific Islands Fisheries Science Center [SPIPAN200](../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality).
It subtracts the common first lag from all lags before comparison,
which leaves their deviations from the median unchanged.
