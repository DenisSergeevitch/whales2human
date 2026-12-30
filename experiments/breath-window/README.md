# T-4324 · Recount the two Azores drawings

[Result and limits](../../theories/current/breath-window.md) · [First plan](https://github.com/ormeilu/whales2human/blob/f58fddb6ae7c659ff98eb464f510222dab69ab02/experiments/breath-window/plan.md) · [Added UTC check](plan.md#28-december-2026--after-the-svg-count-before-the-second-drawing). Both counts ran locally before the draft. The shorter-duration margin check came afterwards.

Use Python 3.10+ and Poppler with SVG support (tested with 26.12.0). Save [Oliveira's thesis](https://repositorio.uac.pt/server/api/core/bitstreams/b366b2b2-319f-4bde-b4c5-8b9baf2b7972/content) outside the repository. From the root, with the PDF saved as `../thesis.pdf`, run

```sh
python3 -I experiments/breath-window/audit.py ../thesis.pdf
python3 -I experiments/breath-window/check.py ../thesis.pdf
python3 -I experiments/breath-window/test_audit.py
```

Both programs verify the [S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins) digest. To check the coverage comparison manually, verify the unpacked [S4324B](../../SOURCES.md#s4324b-respiration-rates) PDF against the ledger. Read Table S3 and the horizontal axis of Fig. S2 on PDF pages 3–4. Compare the names and durations with Tables II.I and III.I and the printed origins on thesis PDF page 50. No rates were digitized. No manual mark placement.

## Expected results

The SVG program reads 113 orange outlines for A, 48 distinct columns and 13 columns within B's nominal duration. Six columns hit two windows. The paired origin is 960 seconds. B's seventh window has no next dive in the panel. Times below are rounded elapsed seconds on B, with one column about 63.92 seconds. Entries are drawing locators, not raw events.

| Window | III.2 capped span | A columns inside | II.1 capped span | Distinct A positions inside II.1 |
| --- | --- | --- | --- | ---: |
| 1 | 2823–3271 | none | 2863–3403 | 0 |
| 2 | 6339–6850 | none | 6320–6860 | 0 |
| 3 | 9662–10046 | none | 9703–10187 | 0 |
| 4 | 12666–13206 | none | 12603–13143 | 0 |
| 5 | 15926–16437 | 333, 334 | 15987–16470 | 2 |
| 6 | 18546–19058 | 369, 370, 372, 373 | 18588–19110 | 2 |
| 7 | 21742–22282 | none | 21787–22327 | 0 |

For III.2, each output row after the controls gives the common clock radius, edge padding in columns, then minimum and maximum windows hit at one shift, union of window numbers and fixed pairs across shifts. At ±60 seconds the nominal and expanded counts are both 2 throughout. Shrinking by two columns gives 1–2 and fixed pairs (6,372) and (6,373). At ±300 seconds the nominal and expanded counts both range from 1 to 3, with windows 5, 6 and 7 possible. No fixed pair survives shrinking. Without the cap the nominal matches stay the same but the expanded maximum at ±60 rises to 3. Moving all marks earlier by 20 minutes hits only window 1 and later hits only 4, with or without the cap. The early subset drops window 7 and the late subset drops 1. Both give 2/6 nominally.

The independent program reads compressed PDF objects directly. It counts by minimum distance to either edge, without the SVG or offset sweep. It reproduces the seven spans, six nominal matching columns and two secure columns in III.2. In II.1 it finds 167 fills at 40 distinct horizontal positions. Only one of the four positions inside the windows clears 60 seconds plus 122.07 seconds of drawing error. The controls hit the same two windows as in III.2. The four synthetic tests include a window whose matching mark switches, incompatible clock shifts and a closed interval hit at only one point.

**Extra check on the early cut.** For each sixth-window time t, subtract 60 seconds and both panels' one-unit errors from the nearer-edge distance. Also require clearance from 19018 s, subtracting 60 s and A's unit for an exact end or both units for an uncertain one. Take the smaller clearance. The strongest III.2 margin changes from +66.6 s to +66.6 or +26.8 s respectively. In II.1 it changes from +18.2 to −36.4 or −73.6 s. These are assumption checks, not measured error distributions.
