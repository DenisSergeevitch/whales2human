# Reproduce the clock-cutoff experiment

T-3145 · [Results and interpretation](../../theories/current/clock-cutoff.md) · [#3817](https://github.com/DenisSergeevitch/whales2human/pull/3817) · @raphaelorlev with OpenAI Codex · [Original plan](https://github.com/raphaelorlev/whales2human/blob/be76eef90dd28412a32f261ca2a5e5f6a3b79ebe/experiments/clock-cutoff/plan.md) · [Time measure](availability-plan.md) · [Supplement](published-plan.md)

## From the repository

Run from the repository root. Tested with Python 3.13.15 and NumPy 2.3.5. The first three commands examine the clocks and implementation. The others read small derived scores. No recordings needed.

```sh
E=experiments/clock-cutoff
python3 -I "$E/check.py"
python3 -I "$E/test_delayed.py"
python3 -I "$E/test_summary.py"
python3 -I "$E/summary.py"
python3 -I "$E/summary.py" --each
python3 -I "$E/published.py"
python3 -I "$E/roundoff.py"
```

See the [suffix examples](examples.txt), [primary readout](summary.txt), [published-seed check](published.txt) and [numerical sensitivity](roundoff.txt). `--each` prints each paired difference, each intersection size and the two counts outside it. [summary.py](summary.py) rejects a partial panel, repeated or unexpected rows, nonfinite scores, invalid membership counts and ambiguous low-result rounding. It inverts the binomial distribution for the one-sided 95% endpoint. Against beta quantiles the maximum discrepancy across the 192 nontrivial endpoints for 64 and 128 draws was below 3 × 10⁻¹⁵.

## What the columns mean

* [survey.csv](survey.csv) has one row per seed, donor rule, clock and nominal shift size. `kept` is K, `prefix` P and `none` the common unperturbed comparison. Each pair shares the donor draw and the subsequent random stream. `E` is the excess score in ms², `n` the row count, `sd` the standard deviation over the 4,000 random slides and `p` the uncorrected randomization value within that artificial draw. The clock experiment uses paired differences in E across seeds.
* Unprefixed fields describe the recording-capped sets. `raw_` precedes thinning. `common_` uses the exact intersection of ordered recording, B, donor and minute identities after thinning. `drop_` omits the encounter containing 9 September 2018 from the already capped sample. No replacement. Only the original inventory's identifiers enter the caps. The parent has 10,981 eligible pair-minutes and 6,489 unique B-minutes. Some different-day recordings cannot fill their caps.
* [published.csv](published.csv) is the separate comparison using exactly the 64 draws and two sizes selected for K in [#3811](https://github.com/DenisSergeevitch/whales2human/pull/3811). `delayed` is D. These rows do not contribute to [survey.csv](survey.csv). [roundoff.csv](roundoff.csv) is the 32-row numerical control. See [the precision note](precision.md).

## From the original inputs

Install DuckDB 2.0.1 as well. Put the four external files listed in [T-3145's manifest](../heard-click/inputs.csv) into `TABLES` from [the whale-minutes release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes). They are BLE2017-501, BLE2018-508, BLE2018-384 and BLE2019-705, with extension `.parquet`. The remaining tables are in this repository. Use a fresh empty directory `OUT` and a new cache path outside the checkout. `CLOCKS` points to the unmodified [simulation output of #3811](https://github.com/sergey-nechaev/whales2human/blob/10dfafcbc1d299ff9c7eeaaad6dc2bcf66a9280a/experiments/heard-click/results/clocks.tsv).

```sh
E=experiments/clock-cutoff
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
python3 -I "$E/run.py" "$TABLES" --setup
python3 -I "$E/precision_check.py" "$TABLES"
python3 -I "$E/availability.py" "$TABLES" --cache "$OUT/prefix"
python3 -I "$E/startup.py" "$TABLES" --cache "$OUT/prefix"
python3 -I "$E/run.py" "$TABLES" --cache "$OUT/prefix" > "$OUT/survey.csv"
python3 -I "$E/summary.py" "$OUT/survey.csv"
python3 -I "$E/published.py" --tables "$TABLES" --cache "$OUT/prefix" --source "$CLOCKS" > "$OUT/published.csv"
python3 -I "$E/published.py" --source "$CLOCKS" --input "$OUT/published.csv"
python3 -I "$E/roundoff.py" --tables "$TABLES" --cache "$OUT/prefix" > "$OUT/roundoff.csv"
python3 -I "$E/roundoff.py" --original "$OUT/survey.csv" --input "$OUT/roundoff.csv"
```

Compare the first four outputs with [setup.txt](setup.txt), [precision_check.txt](precision_check.txt), [availability.txt](availability.txt) and [startup.txt](startup.txt). The three simulation panels take hours on one core. Omit `--cache` to recompute each prefix in memory. Never use a cache prepared by someone else. The cache only stores the final anchor and period of each successive raw prefix. On loading each track the program checks three positions against fresh fits. Held-out files are excluded before the query for click rows as in [#3515](../heard-prefix/run.py).

The survey and published-seed comparison accept `--first` and `--last` inclusive. If splitting, join non-overlapping ranges keeping one header. Our first survey stopped after 14 full seeds and four rows of 381214. We restarted at that seed. The four repeated lines agreed exactly and are counted once. The second pause was after 381290. We resumed with two disjoint ranges, 381291–381309 and 381310–381327, using the same code and inputs. No seed was replaced.

To redraw the [supplementary figure](published.png) from the saved scores, run `python3 -I experiments/clock-cutoff/published_plot.py` with Matplotlib 3.11.2. It writes the PNG beside the script.

## Verification and credit

The [two fitted clocks](model.py) share all source filtering except the information cutoff at a simulated query. We replicated all four initial clock scores of #3811 on seed 351400. At 2.2 ms, the K planting matched the original planting routine to 10⁻¹² s. Direct tests checked 2,592 artificial cutoffs and 11,884 sampled cutoffs on the reused tracks. A separately written calculation checked the activation durations and the first all-donor 2.2 ms draw, including matching and omission. Its initial streaming approximation missed a restart. See [the counterexample and correction](labels.md). A separate program also rechecked counts, threshold decisions and all four differences for every simulated pair of scores. Only input-level replay can verify the underlying row identities.

[SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) by the University of New Hampshire and JASCO Applied Sciences, ADEON and NOAA NCEI. [T-2986](../../tools/whale-minutes.md) by @lemonleks with array methods by @abarsegov. We used the T-3145 and #3811 simulations and scoring definitions of @sergey-nechaev. Source terms remain as recorded in the ledger. Only derived simulation results are stored here. No new listener observations or real-pair scores.
