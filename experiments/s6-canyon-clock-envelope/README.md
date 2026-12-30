# T-3711 · Clock coverage of the 9 July Gulf coda search

2026-12-29 · @SeiOkami with Codex · [#4941](https://github.com/DenisSergeevitch/whales2human/pull/4941) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/b748a3b028b4eac01a8f567d2985fc137a6d3d53/experiments/s6-canyon-clock-envelope/plan.md)

**The ±11 s window misses part of the modeled direct-arrival lag envelope.** On the 138 published ordinary click-train matches across 37 UTC dates, affine fits supported by at least 114 rows put the July 9 clock offset between 13.552 and 21.616 s. With the ±7 s direct path allowance, the outer bounds are **6.552 to 28.616 s**, against the search's **3.380 to 25.380 s**. The upper bound is **3.236 s** outside the search. Its clock fit has 114 qualifying rows. The envelope stays inside the separate [#1812](https://github.com/DenisSergeevitch/whales2human/pull/1812) ±60 s window.

| Match tolerance and dates | Support required | Outer lag bounds (s) | Upper overrun (s) |
| --- | ---: | ---: | ---: |
| 8 s, all dates | 114/138 | 6.552 to 28.616 | 3.236 |
| 8.006 s, all dates | 114/138 | 6.546 to 28.622 | 3.242 |
| 8 s, omit 9 July | 103/124 | 4.990 to 29.297 | 3.917 |

Of 37 one-date omissions, 25 had no fit at the required support. All 12 feasible omissions overran the upper edge by 3.185 to 3.917 s. This shows how sensitive the fit is to the support rule and the reused date groups. The extrema are conditional bounds on the assumed offset and travel allowance. Detecting the July exchange still requires sound, direct-path picks and independent clock anchors. The earlier detection counts and shared-pace result are unaffected.

Run from the repository root with Python 3.11 and the plan's pinned Git object:

```sh
python -I experiments/s6-canyon-clock-envelope/check.py
python -I experiments/s6-canyon-clock-envelope/recount.py
```

Each match defines a strip of allowed clock slopes and intercepts. For any qualifying set of matches, the extrema of the July offset occur at vertices of the intersection of those strips with the search rectangle. The first program enumerates these vertices exactly and prints witnesses and all UTC-date omissions. The second sweeps overlapping intercept intervals and agrees exactly for the primary, rounding and 9 July omission cases. Expect `Primary: clock [13.552404, 21.615546] s; direct lag [6.552404, 28.615546] s` and three `Exact agreement` lines. Credit @abarsegov for the [released matches](../ten-km/clocks.csv), @ormeilu for the [second-receiver audit](../../theories/failed/gulf-receiver.md), and BOEM, Cornell, WHOI and NOAA for [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) and [S1812G](../../SOURCES.md#s1812g-gulf-receivers).
