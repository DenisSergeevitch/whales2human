# One role map per scene still permits opposite signs

@eugeneasib with OpenAI Codex · [Plan](plan.md) · [Program](check.py) · [All dates](result.txt) · [Coda choice](../../theories/current/coda-choice-summary.md)

The ten-label gain could range from **−0.011051 to +0.009520 bits per start**, even requiring the same role decisions for all forecasts in one scene. Changing assignments independently for every forecast would give a wider interval of −0.013949 to +0.012597. Neither calculation establishes which whale spoke.

## What varied?

Start with the reduced panel of the [partner-history test](https://github.com/eugeneasib/whales2human/blob/9f2246a21cf67143ad1fb1c40417c0f4385c348d/experiments/partner-history/plan.md). Hold the date-trained label frequencies fixed. Exclude whole dates with [T-3074](../../tools/coda-pairs.md) links, plus 31 March 2015, before constructing the panel. This leaves 1,284 starts on eight dates. It avoids the exchanges in [T-3435](https://github.com/DenisSergeevitch/whales2human/pull/3435), [T-3437](https://github.com/DenisSergeevitch/whales2human/pull/3437), [T-3444](https://github.com/DenisSergeevitch/whales2human/pull/3444) and [T-3445](https://github.com/DenisSergeevitch/whales2human/pull/3445).

Reconstruct individual marks inside each tag and REC. Thirteen rows lacked complete usable intervals for this step. A shared mark within 1 ms or a similar delayed pattern makes a pair eligible for a hypothetical exchange of its two recorded roles. These are timing screens, motivated by [T-2524](../../theories/current/second-voice.md). Neither a shared pulse nor an echo is verified. Of 115 candidate pairs in scenes with targets, four reused rows and 46 fell outside the 12-pair cap. We enumerated 4,804 scene maps across the remaining comparisons, including the unchanged map in each scene.

Keep the **same starts** across all maps, with the target role unchanged and enough completed history under every assignment. This loses 75 starts, so the unchanged gain on this subset is −0.002471 bits instead of the parent's −0.006634. Of 1,209 retained starts, 447 have a positive gain under every map and 700 always lose. The other 62 include ties or sign changes. Individual signs can remain stable while the equal-date conclusion changes. One date has 974 starts and another has just one.

## Exact for the retained pairs

For each scene we added the log probability gains for all retained starts under each map before taking minima and maxima. Since the training tables stay fixed and no role carries across scenes, the minima can be attained simultaneously by taking the minimizing map in each scene. The same holds for maxima. Sum within each date, divide by the common target count and weight dates equally. The independent interval instead selects a different map per start. These are deterministic sensitivity bounds, not confidence intervals.

| Pair selection | Kept | Observed | Coherent lower | Coherent upper |
|---|---:|---:|---:|---:|
| Within 1 ms or delayed pattern | 1,209 | −0.002471 | −0.011051 | +0.009520 |
| Within 2 ms or delayed pattern | 1,209 | −0.002471 | −0.011051 | +0.009520 |
| Within 5 ms or delayed pattern | 1,183 | +0.000154 | −0.012389 | +0.017684 |
| Artificial consecutive pairs from start | 1,116 | +0.002793 | −0.028937 | +0.303743 |
| Artificial consecutive pairs from end | 999 | +0.019273 | −0.009744 | +0.299065 |

Dropping one date at a time gave extremes of −0.025760 and +0.026419 in the primary test. Artificial swaps deliberately admit implausible changes. The cap, greedy pairing, restriction to swaps and retrospective requirement of support under all maps preclude bounds for unrestricted assignments. The shared-clock and sensor problems in earlier studies remain. Independent role annotations would be needed to decide which maps are credible.

## Replay

Python 3.12 and NumPy 2.3.5, from this repository root. Review the [parent program](https://github.com/eugeneasib/whales2human/blob/study-141-partner-history/experiments/partner-history/check.py) first. Checksums cover that module, the source table and the LF-normalized pairing ledger. The rolling array implementation reproduces the parent gain at every retained unchanged start, checks the looser interval, checks relabeling two-role scenes and verifies addition on a small Cartesian product.

```sh
set -eu
d=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/eugeneasib/whales2human/study-141-partner-history/experiments/partner-history/check.py -o "$d/parent.py"
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$d/time.csv"
python -I experiments/role-envelope/check.py "$d/time.csv" tools/coda-pairs.csv "$d/parent.py"
```

[S19A](../../SOURCES.md#s19a-retagged-deployment) · Dominica Sperm Whale Project fieldwork, Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, [2026 paper](https://doi.org/10.1080/09524622.2026.2684665). @lemonleks supplied the T-3074 crosswalk. Repository terms do not settle separate data rights. Only aggregate diagnostics shared.
