# The ten-event reversal still requires at least 29.86 m of horizontal span

[Plan](id-bandcopy-jointpath-drift-plan.md) · [Code](id-bandcopy-jointpath-drift.py) · [All 30 comparisons](id-bandcopy-jointpath-drift.csv) · [Original variable-distance analysis](https://github.com/alitsvin/whales2human/blob/c0409f51716c059dd8ad7ec97bed8a162067aedd/experiments/id-bandnull-jointpath.md)

For the longest run, allowing each clock a 200 ppm error budget still leaves a **29.86 m lower bound** on the horizontal span required by the reversed roles. Listed roles already have a solution within 1.057 m at zero drift. Thus the minima differ by at least 28.80 m even if the expanded errors must come from consistent clocks, provided that zero drift remains allowed and the clocks stay within the envelope. Neither span measures actual movement.

## Minimum horizontal span in the relaxed model

Only the ten-event run requires varying horizontal distance at zero drift. Both the eight-event and three-event runs admit zero span under both assignments in every row. The table shows outward-rounded computational brackets for the ten-event run.

| Drift budget | Largest lag allowance (ms) | Listed (m) | Reversed (m) |
|---|---:|---:|---:|
| None | 1 | 1.0561–1.0563 | 40.3881–40.3883 |
| Per mark, 100 ppm | 2.810315 | 0 | 35.1259–35.1261 |
| Per mark, 200 ppm | 4.620630 | 0 | 29.8636–29.8638 |
| Relative, 100 ppm | 1.905220 | 0 | 37.7566–37.7568 |
| Relative, 200 ppm | 2.810440 | 0 | 35.1252–35.1254 |

Let a and b be the two first-mark times' absolute distances in seconds from their respective run midpoints, halfway between the first and last starts. The primary allowance is 0.001 + k(a+b) seconds, adding k times elapsed distance separately to each mark. The tighter relative version uses 0.001 + k max(a,b). We borrow only the two rates from [#3193](https://github.com/SeiOkami/whales2human/blob/cebecc98d82c78b853865dbb5b91bc91f9033903/experiments/recheck-reciprocal-surface-path/README.md).

The extra error can change independently at each event. This grants more freedom than a single linear drift. In particular, zero span for the listed roles under expanded allowances need not be achievable with a physical clock. The bounds hold with the same first marks, point depths, source at its tag, one direct or reflected own path per event, direct far path and 1,500 m/s propagation. There is no independent clock calibration, speed limit, verified emitter or replication beyond this one encounter.

## Verification

The program checks all six original zero-rate offset intervals and span brackets before computing nonzero rates. It uses the shared [#3201 first-mark loader](id-bandcopy-jointpath.py). Depth samples are fixed at their measured indices. With a fixed offset, each permitted slant distance interval maps to a horizontal interval per path. For a cell of offsets, allowing every event to choose any offset in that cell can only lower the required span. Find a shortest segment touching every event's union by trying each upper endpoint as the segment start. At the cell midpoint use one offset for all events to bound the relaxed minimum from above. Bisect the cell with lowest bound until the gap is at most 0.0001 m before output rounding.

A common integer scale represents the decimal times, stored binary depths and budgets exactly. Integer square roots round horizontal endpoints outward. Clamping midpoint solutions to the exact intervals costs at most two scale units in span. Zero is certified by intersecting squared intervals. Direct substitution verifies the constructed ranges. More printed digits describe computation alone.

Use the [same input layout and pinned roster helper](id-bandcopy-jointpath.md) as the constant-distance replay. Keep the original variable-distance CSV beside the script or make Git revision c0409f51716c059dd8ad7ec97bed8a162067aedd available locally. No new audio or reserved data are needed.

`python3 -IB experiments/id-bandcopy-jointpath-drift.py INPUT_DIRECTORY PATH_TO_CODA_PAIRS_CSV`
