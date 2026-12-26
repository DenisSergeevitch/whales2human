# A shared clock admits both role assignments when range can change

All three connected runs admit both assignments. Only the ten-event run requires changing horizontal separation. Its smallest feasible span is **1.04–1.06 m listed and 40.37–40.39 m reversed** (outward rounded). Neither span is a measured trajectory. No speed constraint or independent source label is available here.

| S19A A rows | switches | listed offset relative to −2000 s (ms) | reversed offset (ms, same origin) | minimum span listed / reversed (m) |
|---|---:|---:|---:|---:|
|2667–2674|7|−339.404 to −59.083|−337.782 to −57.623|0 / 0|
|2686–2695|9|−409.785 to +18.860|−408.104 to +15.884|1.04891–1.05661 / 40.37924–40.38825|
|2697–2699|2|−460.647 to +59.879|−448.919 to +61.886|0 / 0|

[Plan](id-bandnull-jointpath-plan.md) · [intervals](id-bandnull-jointpath.csv) · [one feasible construction per run and role](id-bandnull-jointpath-witness.csv)

## Scope and calculation

[#3193](https://github.com/SeiOkami/whales2human/blob/cebecc98d82c78b853865dbb5b91bc91f9033903/experiments/recheck-reciprocal-surface-path/README.md) considers individual switches. This control relaxes only the common horizontal distance in the companion connected-run calculation. Independent reconstruction of the April 1 sw091a/b roster gives 88 timing candidates, 60 unique aligned links and 19 switches on 23 links. The isolated switch starting at A row 2612 drops out. The remaining 18 switches share 21 events on one date. Each event receives one range and one path choice even when used twice. Each run and role assignment has its own fitted offset.

For offset z in metres relative to the anchor, write l for the relative observed lag times 1500, d for absolute depth difference, D for owner depth and s for +1 on A or −1 on B. The permitted slant distance is s(l−z)+2rD ±1.5 m, intersected with [d,∞), where r is 1 for an own reflection and 0 otherwise. The other arrival is direct. Reflection includes the direct option's offset ray, so intersecting the reflected rays gives the exact offset interval when ranges are free. The first mark on each local clock selects pressure at floor(10t), clipped at zero.

For a cell of offsets take the union of possible horizontal ranges separately for each event, retaining both paths. This can only lower the required span. The shortest segment touching each union can slide right until an interval upper endpoint binds. Enumerate these endpoints as left edges and take the nearest attainable point to the right in every union. Repeat at the cell midpoint for an achievable upper bound. Bisect the cell with lowest bound until within 0.009 m. Direct substitution checks every witness at 1 ms lag tolerance. A separate numerical check tightening 0.009 to 0.0001 m returned nested brackets around 1.0562 and 40.3882 m. These are floating-point bounds under fixed model inputs. Precision of computation does not reflect depth or clock accuracy.

Run from repository root with Python, SciPy and the three hash-checked public inputs under S19A and S06.

```sh
python3 -IB experiments/id-bandnull-jointpath.py ../inputs
```

Source at the assigned tag, point depths, fixed sound speed and zero drift are assumptions. Fits cannot establish caller identity, resolve the path or support inference across encounters.

## Run exclusion

[Comparison](id-bandcopy-blindpath.md) · After excluding the whole tested run from clock calibration, the eight and ten events still link using the outer gaps. The three-event run loses its following reference. The two tables describe the same recordings.
