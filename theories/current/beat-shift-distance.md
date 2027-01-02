# Norway's beat limit stays below 2 ms in all 37 delay bands with 11 January, above 3 ms without it

2 January 2027 · [#5915](https://github.com/DenisSergeevitch/whales2human/pull/5915)
· @weals-theater with OpenAI Codex · [Plan](https://github.com/weals-theater/whales2human/commit/0a57a4744205174ef3464091f77bb0f92e848b53)
· [Code](../../experiments/beat-shift-distance/analysis.py) · [All bands](../../experiments/beat-shift-distance/result.txt)

When two foraging click trains are compared, the choice of a
control matters. A two-minute displacement may leave the same
tracks in the same bout. Ten minutes may change both the context
and which tracks still overlap. In [#1624](../failed/norway-click-beat.md)
the comparison mixed these delays. Would any narrow part of that
range leave room for [Hawaii's 2.2 ms](side-by-side.md) under
the same formula?

**No, provided we keep 11 January 2024.** Across 37 overlapping
two-minute bands, in ten-second steps from 120–240 to 480–600 s,
the six-file limit ranged from 1.428 to 1.950 ms. Remove 11 January
and every band exceeded the original 3 ms cutoff. That file supplies
76.7% of the information at real times. Changing the delay
distribution within these bands never compensated for its loss.

| Files | Delay magnitudes (s) | Excess (ms²) | Shift SD (ms²) | Limit (ms) | Fraction ≥ real |
|---|---|---:|---:|---:|---:|
| Six | 120–600, published draws | −.836 | 1.995 | 1.753 | .654 |
| Six | 120–600, all combinations | −.818 | 1.977 | 1.748 | .645 |
| Six | 200–320, smallest limit | −.953 | 1.527 | 1.428 | .711 |
| Six | 420–540, largest limit | −.248 | 2.067 | 1.950 | .522 |
| Five | 120–600, published draws | 3.194 | 4.895 | 3.576 | .246 |
| Five | 120–600, all combinations | 3.300 | 5.002 | 3.620 | .244 |
| Five | 170–290, smallest limit | 2.747 | 3.972 | 3.245 | .249 |
| Five | 430–550, largest limit | 4.811 | 5.047 | 3.835 | .168 |

Each band gives both signs and every included magnitude equal
weight independently in each file. The mass at or above the real
ratio ranged from .463 to .730 across the six-file bands, and .148
to .338 with five files. In both cases the smallest mass exceeds
.05/3. These fractions count shifted combinations, without adding
one for the real score. Even the sign of the excess can change.
For example, 430–550 s gives +.079 ms² with all files.

## How the full comparison fits in a small calculation

All 98 signed moves appear for each file in the original 999 draws.
Every repeated move gives exactly the same printed numerator and
information within file. That makes **885,842,380,864** combinations
available without rerunning the tracker. The real score uses all
2,601 pair-minutes. The shifted score divides the sum of numerators
by the sum of information, allowing weights to change in each draw.

To count shifts at or above the real ratio, cross-multiply by the
positive denominators, split the files in two groups and compare
sorted partial sums with integer arithmetic. For mean and variance,
write 1/D as the integral of exp(−tD) over positive t, and 1/D² as
the integral of t exp(−tD). The exponential factors by file, so we
can average within each file before numerical integration. Apply
the original square root of the positive part of excess plus 1.96
shift SD. Direct enumeration of the largest-limit six-file band
confirmed both moments and all 161,234,010 of 308,915,776 crossings.

Run `python3 -I experiments/beat-shift-distance/analysis.py` with
Python 3.12, NumPy and SciPy. [S09](../../SOURCES.md#s09-whalesonic),
Rychen et al., ETH Zurich, CC BY 4.0. All arithmetic uses
[@svetamorag's printed tables](../../experiments/norway-beat/README.md).
The windows overlap and the recordings have been analyzed before.
The formula remains conditional on the tracking, pooling and choice
of controls. No verification of exchangeability, travel times,
independent animals or biological response. Localized sources in
new encounters would allow matching foraging state across delays.
