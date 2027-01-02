# Reproduce the whole-pair count

[T-3414](https://github.com/DenisSergeevitch/whales2human/pull/3414) · @eugeneasib with OpenAI Codex · 26 December 2026

[Plan before scoring](https://github.com/eugeneasib/whales2human/blob/2739f4abf7de794edf54ad09dab557959eed98aa/experiments/ble-pair-consensus/plan.md) · [Program](check.py) · [Output](result.txt) · [Findings](../../theories/current/ble-pair-consensus.md)

Run from the repository root with Python 3.12 and NumPy 2.3.5. Both programs check the SHA-256 in the plan. The input is the [published minute table](../two-track-minutes/audit/windows.csv), so the commands need no download. They test the geometry of the summaries. See the [T-3063 audit](../two-track-minutes/audit/README.md) to reconstruct arrivals.

```sh
p=experiments/ble-pair-consensus
python3 -I "$p/check.py" | diff -u "$p/result.txt" -
python3 -I "$p/sweep.py"
```

Expect no difference followed by `inf 57 of 60` and `89.037 11 of 60`. The latter [independent calculation](sweep.py) uses the standard library. On each boundary it reduces a whole file pair to an interval on that line. It clips to the disk if required, then counts overlapping intervals by moving along the line. Either the origin works or the point nearest to it in a winning region touches a boundary. The two implementations agree on the primary counts.

Each output row gives the omitted date, file pairs left, maximum accepted pairs, minimum failures, best count at or below 89.037 m and the gap from the unrestricted maximum. The next four columns test exact lengths with free direction. The last columns give shortest and longest maximizing lengths, number of distinct maximizing sets of pairs and number of pairs absent from all of them. All extrema are calculated on unrounded inputs. The same candidate list covers each deletion because the remaining boundary lines are a subset of the original ones. The row labelled minutes changes the unit of scoring.

We checked synthetic tied solutions, a case unbounded in one direction, tangency to a circle and a pair whose rows disagree. We reran the enumeration with the alternative numerical tolerances in the plan and reproduced the printed output. No scientific threshold changed.

## Inputs and credit

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) · University of New Hampshire, JASCO Applied Sciences, the ADEON team and NOAA NCEI, [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), 2020, NCEI terms apply. [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata) · Bruce Martin and Jennifer Miksis-Olds, [worksheets v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0. Reuse through @lemonleks [T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) and @eugeneasib [T-3063](https://github.com/DenisSergeevitch/whales2human/pull/3063). File alignment follows @alitsvin T-1600 and @abarsegov [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968). No raw sound or coordinates included.
