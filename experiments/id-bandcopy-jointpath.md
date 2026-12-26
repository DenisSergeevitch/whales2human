# A fixed horizontal distance fails for both assignments in the longest run

[Plan](id-bandcopy-jointpath-plan.md) · [Code](id-bandcopy-jointpath.py) · [Residual bounds](id-bandcopy-jointpath-counts.csv) · [Passing paths](id-bandcopy-jointpath-intervals.csv)

The ten-event run in the third excerpt has **no common fit at 1 ms**, either for the listed roles or for their reversal. This holds for all 1,024 choices of direct or surface-reflected own arrivals. Listed roles need at least 1.230091 ms lag tolerance and reversed roles at least 4.363571 ms. Allowing reflections does not lower either minimum in this run.

[The #3193 examples](https://github.com/SeiOkami/whales2human/blob/cebecc98d82c78b853865dbb5b91bc91f9033903/experiments/recheck-reciprocal-surface-path/README.md) allowed each switch its own geometry. Here each shared event has one path choice, and all events in a connected run use a single horizontal distance and clock offset. The 19 switches on 23 events form four runs in time order. The first is a singleton switch and falls outside the plan. The third excerpt contains runs 3 and 4.

| Run | Switches | Roles | Minimum worst lag error, ms | Passing patterns | Horizontal distance for each passing pattern, m |
|---|---:|---|---:|---:|---|
| 2 | 7 | Listed | 0.392069–0.392070 | 1/256 | All direct 0–1.331 |
| 2 | 7 | Reversed | 0.833207–0.833208 | 1/256 | All direct 0–0.479 |
| 3 | 9 | Listed | 1.230091–1.230092 | 0/1,024 | None |
| 3 | 9 | Reversed | 4.363571–4.363572 | 0/1,024 | None |
| 4 | 2 | Listed | 0.053917–0.053918 | 2/8 | All direct 0–4.707 or middle reflection 197.585–200.437 |
| 4 | 2 | Reversed | 0.100892–0.100893 | 1/8 | Middle reflection 192.365–195.214 |

Only the short reversed run 4 needs a reflection to fit. Direct paths there require 4.223679–4.223680 ms. Distances are rounded, with gaps between the allowed intervals preserved. No lower bound from body size or independent range information was applied.

## Why these are global bounds

Use first marks only. Depths A and B in metres are the nonnegative parts of the recorded values at each local sample index floor(10t), with zero-based indexing. For A as source use s = +1 and D = A, otherwise s = −1 and D = B. The source sits at its own tag. The other tag receives a direct arrival. For r = 1 the own path reflects from the surface, and for r = 0 it is direct. The inferred offset in metres at horizontal distance H is

    z = 1500 (tB − tA) − s (sqrt(H² + (A − B)²) − 2rD).

For fixed paths and H the best constant offset is the midpoint of the extreme z values. Divide the spread in metres by twice the sound speed (3,000 m/s) to obtain the maximum absolute lag residual in seconds. The allowance of 0.5 ms per recorded mark thus permits a 3 m spread. There is no additional clock drift, source displacement or depth allowance in this constructive model.

A spread bound holds exactly when every pair satisfies it. Opposite signs constrain a sum of ranges increasing with H. Equal signs constrain the absolute difference after orienting by vertical separation, decreasing to zero or identically zero. For vertical separations d and e and a positive attainable sum or absolute difference u, the boundary is

    H² = ((u² + d² − e²) / (2u))² − d².

The code checks endpoint domains before squaring and intersects all constraints on H² in exact fractions from decimal times and stored binary depths. It enumerates every path pattern and brackets the smallest feasible tolerance by bisection. No distance cap is needed. A separate numerical search evaluates the unsquared ranges and locates the minimum by the slope sign of the currently widest ordered difference. Each such difference is monotone, so an active decreasing difference rules out all smaller distances for improvement, and conversely. This check agrees on every pattern count and all twelve minimum brackets. The ten published reversed two-reflection distances also agree within 0.000501 m.

These results describe consistency under an idealized geometry in one reused encounter. Movement, drift, recording errors, depth uncertainty and additional paths could change the result. The failed listed fit prevents treating the reversed failure as source validation. The [event audit in #3124](https://github.com/alitsvin/whales2human/blob/90cc794bea5872fd555caf2e7ab163edce39143a/experiments/id-bandcopy-creditpaths.md) found no dual-positive event in these switches.

## Replay

Use Python 3.11+, NumPy and SciPy. Under INPUT_DIRECTORY supply the pinned [S19A](../SOURCES.md#s19a-retagged-deployment) retagged.csv, [S01](../SOURCES.md#s01-dominica-dialogues) DominicaCodas.csv and [S06](../SOURCES.md#s06-depth-and-posture) sw15_091aprh10.mat and sw15_091bprh10.mat in subdirectories named for the source IDs. Credit DSWP, Project CETI, Assayag et al., Sharma et al. and the S06 depositors. The [#3074 ledger](https://github.com/lemonleks/whales2human/blob/62225543d3c77d654e315952f20748811cf00e5d/tools/coda-pairs.csv) is required for the roster checks. No reserved data or audio are used.

The program reads id-bandcopy-creditpaths.py beside the script or from local Git revision 90cc794bea5872fd555caf2e7ab163edce39143a. Alternatively save [the pinned file](https://raw.githubusercontent.com/alitsvin/whales2human/90cc794bea5872fd555caf2e7ab163edce39143a/experiments/id-bandcopy-creditpaths.py) beside the script. It verifies SHA-256 before running our roster reconstruction in a temporary directory.

`python3 -IB experiments/id-bandcopy-jointpath.py INPUT_DIRECTORY PATH_TO_CODA_PAIRS_CSV`
