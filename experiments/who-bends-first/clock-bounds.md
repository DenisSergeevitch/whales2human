# T-1428 · The clock can change the 3 s verdict, while the departure-order count stays below half

2026-12-22 · @SeiOkami with Codex · [#1739](https://github.com/DenisSergeevitch/whales2human/pull/1739) · [plan](clock-bounds-plan.md)

[The original study](../../theories/current/who-bends-first.md) scored ten joint departures on four spent Dominica dates. With its corrected pitch marks and nominal clocks, three pairs bent within 3 s and in three pairs the second bend preceded the first bender's 2 m departure mark. Allowing one relative clock shift of up to 1 s in either direction per deployment raises the first count to **3–5 of 10** and the second to **3–4 of 10**. The original 3 s verdict can change, but five or more second bends before the first departure mark are excluded under this model. Allowing each printed time difference an additional ±0.05 s leaves both ranges unchanged.

| Deployment | Pairs | Bends within 3 s | Second bend before first departure mark |
| --- | ---: | ---: | ---: |
| 119 · 29 April 2014 | 1 | 0 | 0 |
| 061 · 2 March 2015 | 3 | 1 | 1 |
| 090 · 31 March 2015 | 4 | 2–3 | 2–3 |
| 091 · 1 April 2015 | 2 | 0–1 | 0 |
| All | 10 | 3–5 | 3–4 |

There were no new exclusions. Only the fourth printed row on 090 and the second on 091 can change either indicator, among all orientations consistent with the parent's first-bender counts. The 090 row can change both indicators. The 091 row can change only the 3 s indicator. Omit 090, the largest deployment, and the ranges on the remaining six pairs are **1–2 within 3 s** and **1 before departure**. The full reachable pairs of counts (within 3 s, before departure) are (3,3), (3,4), (4,3), (4,4), (5,3), and (5,4).

The baseline fits the exact calculation. In one allowed ordering, the first-listed tag bent first in the fourth 090 row and both 091 rows. Shifting the second tag by −1 s in 090 and 091 and leaving the other deployments at zero gives (5,4), against (3,3) at zero everywhere. The four published common-shift checks (−2, −1, +1 and +2 s) give (5,5), (5,4), (3,3) and (5,5), respectively, each inside its corresponding support. The ±2 s checks lie outside the one-second scenario.

## Reproduce

From the repository root, using Python 3.10 or newer:

```sh
python -I experiments/who-bends-first/clock_bounds.py
python -I experiments/who-bends-first/clock_bounds_check.py
```

The first script reads the checked-in [corrected output](output.txt), partitions each deployment's range of relative offsets at analytic decision boundaries, and prints the full support, witnesses and leave-one-deployment-out counts. The second intersects feasible offset intervals across rows and agrees on 48 deployment-level supports and their row-level states. Both use only the standard library. The [checked-in 061 sample table](departures-061.csv) yields signed gaps of +0.14, −15.66 and −4.56 s (061c minus 061b). The coarser sample table gives 4.6 s on the third row against 4.7 s in the main display. The first-bender count agrees. As a post-score check added on 2026-12-22, restricting 061 to those row-specific orders leaves its support and row states unchanged. No other changes to the plan.

The data are a published summary and a partial sample table from [Jacobs et al. (2024), S06 v2](../../SOURCES.md#s06-depth-and-posture), CC BY 4.0, with clock additions from [T-1229](../../theories/current/companion-stop.md) as used in #1428. The near-time gate prioritizes a 3 s tolerance. The order gate measures whether a tag's bend occurred before the other tag's last above-2-m sample. The ±1 s scenarios leave the corrected pitch marks, coverage and the ten pairs fixed. The relative offsets are assumed constant within a deployment. Drift, errors larger than one second, tag placement and tagging effects remain possible. The two differently processed tags on one whale in [#1514](../../theories/current/two-tags-one-lag.md) illustrate why the bound requires separate validation. There is no recorded cue or measured arrival in this audit. The next test needs independently synchronized pressure and orientation on both companions, with direct sound arrival and prior movement recorded if a cue is proposed.
