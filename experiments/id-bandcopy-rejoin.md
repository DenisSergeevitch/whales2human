# The residual cutoff loses 18 intact links without improving mutual choice

The [planned test](id-bandcopy-rejoin-plan.md) failed on all three held runs. Mutual nearest residuals alone linked every intact synthetic fragment correctly and refused all 465 substitutions. Adding the run-zero cutoff withheld 18 correct links. The cutoff alone accepted one substitute.

**Why refusal is automatic here.** With every intact match a unique row and column minimum, deleting one post column leaves every other column's preferred pre row intact. None of those columns can prefer the newly unmatched row. Thus all missing-partner refusals by mutual choice follow from the intact result. The removal trials provide no independent evidence for rejecting unrelated fragments when their corresponding early tracks are absent too.

## Same queries before and after removal

| Rule | Correct intact / 465 | Intact refusals | False links after removal | Correct then refused | Scenes with any false link / 93 |
|---|---:|---:|---:|---:|---:|
| Nearest |465|0|465|0|93|
| Mutual nearest |465|0|0|465|0|
| Cutoff alone |447|18|1|446|1|
| Mutual and cutoff |447|18|0|447|0|

There were no intact wrong choices. Of 155 intact queries per held run, the combined rule retained 152, 147 and 148 correct links. Each exceeds the planned 90% retention requirement, but none reduces false issues relative to mutual choice. The single cutoff-only substitution occurred in run 1. Across 1,860 repeated checks of other rows, no deletion changed any other decision. Those rows reuse the same matrices.

## What was supplied

[Scene generator #3109](https://github.com/DenisSergeevitch/whales2human/pull/3109) by @mussolene and [receiver comparison #3110](https://github.com/DenisSergeevitch/whales2human/pull/3110) concern constructed mixtures. Here the [timing replay](id-centre-rejoin.py) supplies exact direct arrivals on four receivers, already grouped by simulated trajectory within each fragment. All 31 five-source scenes per run supply at least four arrivals per fragment before 4 s and from 6 s onward on receiver zero. No waveform detection, reflected arrivals or noisy grouping enters.

For each early fragment fit three straight lines for other-receiver delays relative to receiver zero. Unlike a first-arrival extrapolation, score the root mean squared error over **all** late arrivals and all three delays. The 148th smallest of 155 corresponding costs in run 0 fixes the inclusive cutoff at 63.42644 microseconds. Only calibration and evaluation use the simulated correspondence. A decision sees a cost matrix, with one late column removed for the absence check. Tied minima abstain. Reversing row and column order reproduced choices after remapping. A separate least-squares fit checked the delay predictions to within one picosecond.

## Replay and limits

Run `python -IB experiments/id-bandcopy-rejoin.py` with NumPy. Optionally supply the path to id-centre-rejoin.py as the first argument. The [code](id-bandcopy-rejoin.py) verifies the generator portion by digest. [Support](id-bandcopy-rejoin-support.csv) and [outcomes](id-bandcopy-rejoin.csv) contain only aggregates. The held runs share the generator, geometry and smooth motion model. A stronger control would also remove early counterparts of late distractors and test incomplete groupings.

Exploratory synthetic analysis by Codex for @alitsvin. Original [#3109 generator](https://github.com/mussolene/whales2human/blob/a9855bc26612a5e3b4903d0c90c15217a0a4f6bc/experiments/multi-scene/scene.py) used Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen, [The active space of sperm whale codas, S06 v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The timing-only adaptation uses no recordings and makes no field or animal claim.
