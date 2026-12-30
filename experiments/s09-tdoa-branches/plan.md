# Can two agreeing localizers miss a four-buoy solution?

29 December 2026 · T-1469 · @SeiOkami with OpenAI Codex · Exploratory measurement audit.

[T-1469](https://github.com/DenisSergeevitch/whales2human/pull/1469) used agreement between two local 3D solvers to support its four-second propagation gate. [T-1030](https://github.com/DenisSergeevitch/whales2human/pull/1030) reported solver disagreements on compact arrays. Test whether, on the wider arrays, all exact underwater solutions put the propagation correction on the same side of four seconds. Two local searches can return the same branch. A different physical branch could exceed the gate despite matching the same arrival differences. A rounded delay vector might also have no exact solution. The two anonymous tracks enter only as possible emitters. There is no listener identification or behavioral outcome.

## Fixed panel and reconstruction

Use only the 140 published rows with `causal_verified=1` and their published tracked clicks and geometry from [WhaleSonic S09](https://doi.org/10.3929/ethz-b-000722140), Rychen et al., ETH Zurich 2026, CC BY 4.0. Reused dates are 2023-12-24, 2023-12-29, 2024-01-04 and 2024-01-11. The published counts, ranges and solver gate are already known. There is no new holdout or audio. Inputs at base `17a427defdd6b1d084c02b253203027dbef7eb91` use prefix `experiments/s09-3of4-pace-` and these SHA-256 digests:

- `rows.tsv` `134529f1f1df9711bf2cd8fa8b871118284511fdcd9ce45138f6bdfcdf9bd399`
- `clicks.tsv` `3e87f2f5e5309a4ba319fc3d878bd9c79dab26c3e2634011b8ef4179eba60119`
- `buoys.tsv` `e2c1b58334afd401fc720371ef51886ce9b990c8e4654dc770160618f015d457`

Key by wave, date, file, segment start and reference. Use geometry at the exact window time. Each track's three componentwise medians use the last seven available complete picks strictly before that time, ordered by time then file row. Check reconstructed inter-track delay-vector separation within 0.0001 ms of the parent and reproduce flag membership using both published corrections ≤4 s and their absolute difference ≤0.5 s. Stop on mismatch or missing required inputs. Use the release's common nominal timing and published corrections without estimating clock, geometry or path errors.

## Exact branch test

Fix straight rays, sound speed 1469.1 m/s and the parent box (horizontal axis limits ±25 km from the buoy centroid, depth 1–600 m). Center at the reference and divide positions and range differences by the largest reference baseline. For source vector x, reference range R and observed range differences d, the other three receivers at p give `2 p·x = |p|² − d² − 2Rd`. Solve for x as an affine function of R, then solve `|x|²=R²`. Mark any pivot below 1e−12 or indeterminate polynomial as singular. Treat quadratic coefficients ≤1e−12 in magnitude as zero and allow a negative discriminant down to −1e−12 as numerical zero. Keep only nonnegative physical ranges, solutions in the box (1e−6 m slack), and recomputed unsquared delay errors ≤1e−5 ms on all three baselines. Merge roots within 1e−5 m.

For each A×B combination compute `(|A−B| + |B−ref| − |A−ref|)/c`. Classify a window as all below, all above, straddling, boundary (within 1e−6 s of 4 s without clear straddling), no exact in-box pair, or singular. A straddle has a value <4−1e−6 s and another >4+1e−6 s. One independently reproduced straddle refutes branch-invariance on this panel. Otherwise report coverage and abstentions. Also count all-above cases separately. Group by date and unordered within-recording track pair and report each date omission. Repeat with speeds 1450 and 1500 m/s separately, and with depth extended to 1000 m at nominal speed. This is conditional on point delays and geometry.

Replay `python -I experiments/s09-tdoa-branches/check.py`. Independently solve and check each root with high-precision arithmetic and direct propagation. Verify one synthetic known source using receivers (0,0,−10), (100,0,−10), (0,100,−10), (0,0,−20) and source (20,30,−80) in meters. Verify dual roots at (±5,0,−100) with receivers (3,0,−100), (3.75,3,−100), (3.75,0,−97), (5,−16/3,−100), and add one second to the last synthetic delay to test rejection.
