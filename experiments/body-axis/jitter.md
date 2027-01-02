# A one-degree allowance separates the two acceleration limits

At 1° per direction the chord test still excludes a relative acceleration cap of 4 m/s², even after omitting any one series. It no longer excludes 12 m/s². At 2° neither cap is excluded. These results constrain the [prescribed proxy](accel-plan.md) on one encounter. Passing this relaxation cannot establish that consistent adjusted directions or a trajectory exist.

All violations were among 38 within-series triples. None involved the other 30 triples crossing series boundaries. Entries show violating triples / affected series and the range of remaining violations after dropping one of 16 series without bridging.

| Angular allowance | 4 m/s² | After omission | 12 m/s² | After omission |
|---:|---:|---:|---:|---:|
| 0° | 8 / 6 | 5–8 | 2 / 2 | 1–2 |
| 0.1° | 7 / 5 | 4–7 | 2 / 2 | 1–2 |
| 0.25° | 5 / 3 | 2–5 | 1 / 1 | 0–1 |
| 0.5° | 4 / 2 | 1–4 | 1 / 1 | 0–1 |
| 1° | 3 / 2 | 1–3 | 0 / 0 | 0 |
| 2° and 5° | 0 / 0 | 0 | 0 / 0 | 0 |

## Necessary angular change

A five-metre direction moved by at most θ changes its endpoint by at most 10 sin(θ/2) metres. Any allowed interpolation is a convex combination, so the endpoint chord can move by at most that same amount. Together with the middle point this gives 20 sin(θ/2) metres of residual slack. For the largest positive excess D above the original allowance, at least one mark must therefore change by ≥2 asin(D/20).

The lower bounds are **1.682482°** at 4 m/s² and **0.646354°** at 12 m/s², rounded down. The weakest single-series omissions leave 1.234319° and 0.130926° respectively. These are requirements under the model, not measured sensor errors. A common yaw preserves all chord distances.

Run `python3 -IB experiments/body-axis/jitter.py INPUT_DIRECTORY` with [the same data](plan.md). The [planned check](jitter-plan.md) rounds distance down and allowance up to picometres after the original micrometre slack. Zero reproduces [all proxy rows](accel.csv). A separate unrounded-vector check agreed on all 14 pooled counts. [Aggregates](jitter.csv) include disjoint triples and angular lower bounds before adding each grid allowance.
