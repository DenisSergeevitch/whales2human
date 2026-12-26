# T-3555 · Can independent gap deviations plus drift explain more than the covariance?

Performed by: @weals-theater · OpenAI Codex · [PR](https://github.com/DenisSergeevitch/whales2human/pull/3555) · 26 December 2026

**The planned departure did not replicate across the two catalogues.** An exact check can remove a separate straight-line trend from each four-gap call while allowing differently distributed independent deviations at every position. Both primary intervals included zero. A positive result could still arise from moving just one annotated click. A zero result cannot identify the production process.

[First plan](plan.md) · [Aggregate results](results.txt) · [Independent verification](verification.md) · [Two counterexamples](math-note.md) · [Post hoc design sensitivity](power.md)

## Why test this

[#2955](../../theories/current/cross-ocean-coda-adjacent-gap-corr.md) measured adjacent residuals. [#3523](https://github.com/DenisSergeevitch/whales2human/pull/3523) removed unequal gap variances and common pace from a quadratic contrast. [@abarsegov's counterexample](https://github.com/abarsegov/whales2human/blob/fb2d4a78182b8253773ab76ddb78de6f8d65813c/experiments/gap-drift.md) fits the average four-gap covariance with independent position noise plus a linear trend that can depend on those deviations. We reproduced feasibility of both average covariances, all one-unit deletions, 103/121 Pacific cells and 104/124 Dominica cells on that original roster. Here we ask whether a necessary condition for the **whole distribution** survives. As planned, remove linked Dominica rows before forming cells.

## The identity in four steps

1. Take the natural log of the four intervals. Apply the first-difference operator twice to get the two curvatures U. Constant and linear components vanish even when they depend on the deviations.
2. In this plane the four independent deviations move U along the columns of the second-difference matrix. Evaluate its characteristic function F, the mean complex phase at a given frequency, on two lists of eight frequencies. [The plan](plan.md) specifies the lists by toggling one perpendicular offset per column.
3. Multiply F within each list. For any one independent term the related toggle leaves its phase unchanged and exchanges the lists. Its entire contribution therefore cancels in the comparison. Each product is real because frequencies come in opposite pairs. The null difference is zero at every frequency scale h. This uses neither a covariance estimate nor a division by F.
4. Each product uses eight different calls. Across all assignments, each row can contribute to at most one slot. [factor.py](factor.py) starts with the empty assignment and updates sums over subsets of the eight filled slots once per row. Normalize the full slot sum by n falling 8. [check.py](check.py) instead removes repeated indices by a signed sum over set partitions. Under independent, identically distributed retained rows within each cell the difference is unbiased.

**Reusing a row can manufacture a difference.** Under asymmetric three-point independent deviations with ten calls, multiplying eight empirical means has expectation −0.000410 at h=1. The distinct-call expectation is zero. [Exact summation and simulation](verification.md) agree. This is an example of finite-sample bias. It does not estimate bias in the real cells.

## Result on reused annotations

Each row below is a separate catalogue. There is no pairing across oceans. Within each archive give cells equal weight within date, dates equal weight within a recording unit and units equal weight overall. A cell has at least ten five-click calls with the same date, group and type. Only 31 March and 1 April 2015 count as one unit. The intervals are descriptive unit resamples. Both primary means change sign on deleting a unit or year.

| h = 1 | Calls | Cells | Positive units | Difference | 95% interval | Plug-in difference |
|---|---:|---:|---:|---:|---:|---:|
| Pacific | 5,427 | 121 | 48/87 | +0.000062 | −0.003614 to +0.003519 | +0.000338 |
| Dominica | 5,140 | 118 | 33/71 | +0.000084 | −0.001191 to +0.001370 | +0.000109 |

At half scale the Pacific interval excludes zero on the positive side but the Dominica mean is negative. At double scale both intervals include zero. Pooling types gives +0.005609 and +0.004284. It changes the rosters, permits different templates to mix and still leaves zero inside the Dominica interval. No sensitivity check replaces the primary outcome.

The 926 cell and panel rosters and all input lines agreed across both parsers. Maximum absolute discrepancies were below 10⁻¹⁴ for the distinct-call score and 5 × 10⁻¹⁵ for the plug-in. The synthetic tests check all 40,320 permutations of eight rows, arbitrary call-specific slopes and intercepts, and row-order invariance.

## What remains uncertain

* Every Gaussian projection satisfies the identity, even with covariance impossible under the independent model. At the other extreme, changing two middle log gaps in opposite directions and moving only the third click of an equal-gap sequence can both produce **exactly −1/16**. [Proof](math-note.md).
* [Post hoc precision](power.md) uses independent synthetic data with the actual cell sizes. For one specified Gaussian noise level, moving the third click by ±2 ms on a 100 ms template shifts the mean by less than 0.05 archive standard deviations. At ±20 ms the change exceeds 15. These scales cannot be read as real annotation error rates.
* Calls may cluster by animal and time. Type assignment and duplicate exclusions can depend on the measured intervals. The independence benchmark applies to the retained conditional law. A discrepancy could arise during selection. An informative next test would obtain independent click picks and type labels without reusing the same interval residuals. No caller, recipient, hearing or meaning inference.

## Replay

**Sources.** [S02](../../SOURCES.md#s02-pacific-codas), Taylor A. Hersh, Shane Gero, Luke Rendell, Maurício Cantor, Lindy Weilgart and colleagues and Pacific field teams (2022), [OSF v2](https://osf.io/download/9hwmj/?version=2). As in [#926](https://github.com/DenisSergeevitch/whales2human/pull/926), restoring CRLF line endings on this [LF copy](https://github.com/iulia-costea/whale-coda-dynamics/blob/3cac041bd1950c8092e2c6e1645104f2f2a92811/data/raw/PacificCodas.csv) verified the full OSF checksum. [S01](../../SOURCES.md#s01-dominica-dialogues), original fieldwork and annotation by the Dominica Sperm Whale Project, [Sharma et al., Project CETI (2024)](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv). Separate table licences unclear. No source rows published. [#3074](../../tools/coda-pairs.md) by @lemonleks supplies the paired-row guard.

Python 3.12.16, NumPy 2.3.5. From repository root set P and D to the private Pacific and Dominica CSVs and O to a new private directory. The cell ledger records original line numbers. Keep it outside the repository.

~~~sh
set -eu
E=experiments/gap-factorization
python3 -I "$E/factor.py" "$P" "$D" --cells "$O/cells.jsonl"
python3 -I "$E/check.py" "$P" "$D" --compare "$O/cells.jsonl"
python3 -I "$E/test-factor.py"
python3 -I "$E/test-check.py" --simulate
python3 -I "$E/precision.py" "$P" "$D"
python3 -I "$E/test-precision.py"
~~~

To use the statistic with another reader, pass a finite n × 4 array of natural log gaps and h to `evaluate` in [factor.py](factor.py). It returns the distinct and plug-in differences. Use n ≥ 8 mathematically and the planned minimum ten for this study. Group and validate measurements before calling it. Prespecify h, any trend to remove, sample units and failure rule.
