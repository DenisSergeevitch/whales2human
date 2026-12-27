# Half-angle check of BLE delay magnitudes

[Independent plan](id-raycheck-plan.md) · [Code](id_raycheck.py) · [Magnitude design](id-raydelay-plan.md) · [Corner design](id-raypath-plan.md)

With lower and higher elevations a and b, cancelling the common sine term in (sec b − sec a)/(tan a + tan b) gives sin((b−a)/2)/cos((a+b)/2). Multiplying by 2H/c predicts seconds. The check used scalar trigonometry and explicit products of distinct query bundles within day. No primary output table or prediction code was used. The preliminary rounded comparison was visible in the study plan.

All 77 pairs in 71 queries had positive elevation sums and finite geometry. October 29 and November 3 each had one query, leaving 75 pairs in 69 queries on six dates for reassignment. Average within query first, then within date, then equally across dates. Errors below are milliseconds.

| Vertical | Magnitude, six dates | Reassigned | Reduction after single-date omissions | Magnitude, eight dates | Signed, eight dates |
|---|---:|---:|---:|---:|---:|
| Published tilt | 47.294 | 183.990 | 99.232–151.222 | 46.708 | 57.630 |
| Mast | 47.240 | 184.373 | 99.512–151.744 | 46.695 | 57.597 |

The other-date median baseline had 135.073 ms error across eight dates. With published tilt the reduction ranged from 67.082 to 95.615 ms after omitting one date from the fixed scores. November 2 had the largest daily magnitude error at 107.337 ms. All six comparable dates individually favored geometry over reassignment.

**Order matters.** At either tilt, 69 pairs had the higher direction later and eight were reversed. With independent ±3° perturbations and the vertical held fixed, the four corner predictions bracketed 59 of the 69 correctly ordered observations. Using magnitude alone would add five reversed cases for 64 of 77. These brackets provide a tolerance check only. Shared detections, path selection and calibration using echoes limit interpretation. Individual sources remain unverified.

Recreate the [#3536 panel](https://github.com/alitsvin/whales2human/blob/abaf0519ed30f53521e770f6b42581c596fae5b7/experiments/id-landfork.md#replay) from the credited [ADEON inputs](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). Run `python3 -IB experiments/id_raycheck.py "$INPUTS/fork.json"` for daily and aggregate values using the standard library.
