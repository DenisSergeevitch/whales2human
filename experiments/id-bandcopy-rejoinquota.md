# Equal issuance separates fewer total errors from fewer links to the entrant

The [planned test](id-bandcopy-rejoinquota-plan.md) failed. Under turnover the combined mutual and cutoff rule made fewer false links than independent linear selection in **eight of twelve** held run and timing comparisons. Four tied, all in runs 2 and 3 with clean or 0.1 ms timing. At 1 ms it reduced total errors from 342 to 232 while increasing links to the entrant from 84 to 95.

## Turnover at equal volume

Each row sums three separately matched run budgets across 2,325 query occurrences, including 465 whose true continuation was removed. Triples follow the order **mutual plus cutoff / independent linear / stationary last delay**. Entrant and departed counts overlap.

| Grid | Issued per method | All false | Departed accepted | Linked to entrant | Surviving track switched to a different survivor |
|---|---:|---:|---:|---:|---:|
| Exact |1788|0 / 1 / 168|0 / 1 / 85|0 / 0 / 38|0 / 0 / 63|
| 0.1 ms |1782|2 / 3 / 172|2 / 3 / 83|1 / 1 / 38|0 / 0 / 69|
| 0.5 ms |1686|79 / 150 / 185|40 / 71 / 79|41 / 38 / 45|15 / 54 / 78|
| 1 ms |1667|232 / 342 / 267|97 / 151 / 98|95 / 84 / 67|78 / 138 / 124|

At 1 ms the combined rule links 38 departed and 57 surviving queries to the entrant. Independent linear links 31 and 53. The combined rule also has more errors than the stationary comparator in run 3 alone, 104 versus 96. Lower pooled error does not guarantee safer newcomer handling.

## Intact scenes

| Grid | Issued of 465 per method | Mutual plus cutoff errors | Independent linear errors | Stationary errors |
|---|---:|---:|---:|---:|
| Exact |447|0|0|22|
| 0.1 ms |445|0|0|24|
| 0.5 ms |411|5|18|27|
| 1 ms |392|26|46|42|

## Comparison and checks

Use [the turnover generator and decision rules](id-centre-rejointurn.md) on supplied direct arrivals. For each timing rate, intact or replacement condition, and held run separately, count mutual linear choices below or at the run-0 cutoff. Fill that many places from the smallest independent row minima, with repeated selection of a post allowed. All costs use RMS over the same late events and three receiver differences. The stationary control repeats the last early vector. No evaluation labels choose the quota.

No candidate minimum tied. Repeated variants produced ties at some quota boundaries. For each outcome the lower bound keeps the smallest possible contributions inside the boundary block and the upper bound the largest. [Run-level results and bounds](id-bandcopy-rejoinquota.csv) report marginal extrema, summed over held runs for pooled rows. Total false counts are invariant. Only 0.5 ms linear turnover in run 1 has variable error composition. For example, pooled departed acceptances range from 71 to 72. The same correct and total error counts hold throughout.

Run `python -IB experiments/id-bandcopy-rejoinquota.py` with NumPy. An optional first argument specifies the directory containing the pinned id-centre-rejointurn.py and id-centre-rejoin.py. The [code](id-bandcopy-rejoinquota.py) checks helper hashes. All 32 reference aggregate rows reproduced the shared results. This is a batch comparison across dependent simulations. In each scene the same entrant appears in all five replacements.

Exploratory [#3398](https://github.com/DenisSergeevitch/whales2human/pull/3398) engineering audit by Codex for @alitsvin following @mussolene's [#3109](https://github.com/DenisSergeevitch/whales2human/pull/3109) and [#3110](https://github.com/DenisSergeevitch/whales2human/pull/3110). Original scene work credits Jacobs et al. [S06 v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The replay uses no recordings. Imperfect grouping and new geometry remain untested. No field or animal inference follows.
