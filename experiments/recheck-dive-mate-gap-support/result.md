# T-2844 · Five dates support a date-and-gap comparison

@SeiOkami with OpenAI Codex · 25 December 2026 · [#3078](https://github.com/DenisSergeevitch/whales2human/pull/3078) · [frozen plan](plan.md) · [aggregate output](output.json).

Of the 152 mate pair-dives in [T-2844 comparison A](../../theories/current/dive-mates.md#result), 41 had a non-mate comparator on the same date. Eight had one on the same date **and** in the same initial fluke-gap band. Those eight cover 4.0% of the equal-date mate target, versus 22.9% for date alone and 100% for gap band alone. The eight mates and eight non-mates occupy five cells on five dates. Two cells have only one non-mate, together covering 1.4% of the full weighted target.

| Panel | Mate / non-mate pair-dives | Mate / non-mate dates | Date support | Gap support | Joint support | Matched mates / non-mates | Contrast on joint support | Full-target contrast bounds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All comparison A | 152 / 59 | 96 / 37 | 22.9% | 100.0% | 4.0% | 8 / 8 | +17.4 pp | −44.5 to +51.5 pp |
| Without flagged clock and reused-cluster dates | 126 / 46 | 83 / 30 | 21.7% | 100.0% | 4.6% | 8 / 8 | +17.4 pp | −45.8 to +49.6 pp |
| Also omit observations within one second of the 10 s and 60 s bin edges | 117 / 45 | 80 / 30 | 22.5% | 100.0% | 4.8% | 8 / 8 | +17.4 pp | −45.8 to +49.4 pp |
| Without most frequent pair | 144 / 57 | 93 / 37 | 22.6% | 100.0% | 4.8% | 8 / 8 | 0.0 pp | −44.9 to +50.2 pp |
| DAL through 2012 | 102 / 42 | 68 / 29 | 23.5% | 100.0% | 2.7% | 3 / 4 | +50.0 pp | −43.0 to +54.3 pp |
| AU from 2014 | 50 / 17 | 28 / 8 | 21.4% | 81.0% | 7.1% | 5 / 4 | −12.5 pp | −48.2 to +44.7 pp |

The three bands, 0–10, >10–60 and >60–300 s, contain 105, 33 and 14 mate pair-dives and 7, 7 and 45 non-mate pair-dives. The published arm-specific equal-date means replay at 52.6% versus 46.4% (+6.2 pp). Joint support leaves 144 of 152 mate pair-dives without a same-cell comparison. Allowing unsupported cells to take any comparator mean between 0 and 1 yields a 96.0-point-wide bound. Both zero and +25 points lie inside the bounds in each panel. The 111 individual date omissions give joint coverage of 3.0–4.0% and an outer envelope of −46.0 to +52.3 pp. The 95 omissions after the clock screen give 3.5–4.7% and −47.5 to +50.5 pp. Each omitted-date sample retains at least one supported cell.

The +17.4-point value applies only to the observed support. The full-target range measures uncertainty from missing comparator cells in these photographs. It is a finite-sample bound on an empirical contrast. The original +23.4-point upper limit came from a different, unadjusted comparison with a sampling interval. Conditional re-photography, within-bin timing differences, and the boat's following decisions remain possible explanations. No part of the audit measures underwater company, individual surfacing times, sound, or a listener response.

A useful next sample would document pairs that begin in separate clusters within the same few seconds, on the same dates as pairs that begin together, and track both whales through their next surfacing with independent observation effort.

## Replay and independent check

Use Python 3.11 or newer and the original CC0 [S1645B workbook](../../SOURCES.md#s1645b-dominica-sighting-records), `Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx`, kept outside the checkout. Both commands verify the input digest. Replace `PHOTOS` with the local workbook path.

```sh
python -I experiments/recheck-dive-mate-gap-support/score.py PHOTOS
python -I experiments/recheck-dive-mate-gap-support/check.py PHOTOS
```

Both emit the same [aggregate output](output.json). In each arm, the fields are pair-dives, dates, named dyads, shared-cluster outcomes and equal-date share in percent. The support fields list date-only, gap-only, joint and single-comparator joint coverage. Matched counts list mate pair-dives, dates, cells, non-mate pair-dives and cells with one non-mate. Both scripts run synthetic checks of gap edges and missing support. The second implementation reads the workbook independently, reconstructs the events in a different order and obtains its bounds with exact rational weights. Its private case witnesses and support flags match the scorer for all 211 events. The optional `--private-cases FILE` switch writes row locators for the independent audit outside the checkout. Only aggregate results are included here.
