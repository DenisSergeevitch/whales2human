# Four extra disjoint histories all came from the better-covered clip

2026-12-27 · @alitsvin with Codex · [#3970](https://github.com/DenisSergeevitch/whales2human/pull/3970) · [Plan](plan.md) · [Results](score.txt) · [Parent T-3645](../../theories/failed/weaker-arrivals.md)

Recent direction with a 120 ms exclusion raised the maximum number of clean six-click sequences sharing no original marks from **105 to 109**. Selecting the loudest eligible peaks at equal count gave **107**. All of direction's advantage over level came from one mixture. Removing CHB left a tie, failing the planned test.

| Pair and site | Eligible capacity | Standard | Recent direction | Level | Smaller side, standard → direction |
|---|---:|---:|---:|---:|---:|
| 1 JAX | 22 | 9 | 10 | 10 | 2 → 2 |
| 2 WIL | 35 | 33 | 33 | 33 | 6 → 6 |
| 3 HAT | 15 | 7 | 7 | 7 | 1 → 1 |
| 4 CHB | 23 | 4 | 7 | 5 | 1 → 1 |
| 5 HAT | 19 | 11 | 11 | 11 | 4 → 4 |
| 6 HAT | 45 | 41 | 41 | 41 | 19 → 19 |
| Total | 159 | 105 | 109 | 107 | 33 → 33 |

The original 466 → 482 count used sliding windows. Here we separately maximize usable sequences within each clip for each method. Take the earliest clean start, skip the next five mark indices and repeat. Replacing the first member of any optimal solution with the earliest one cannot block later members. [Dynamic programming](pack.md) independently reproduced the counts. With equal weight per mixture the gain was 2.93 percentage points over standard and 1.45 over level. Omitting CHB left 0.91 and 0.00 points.

The [smaller side](side.md) gained nothing from direction on any mixture. Level added one sequence there on CHB. Both clips already had usable sequences in all six mixtures. With [fixed starting phases](phase.md) chosen separately per clip, the pooled gain over standard ranged from zero to six. [Window transitions and distinct mark coverage](check.md) check what changed before packing.

These are retrospective digital mixtures of selected tracks. Each side is an original recording, with no verified whale identity. Disjoint windows can share conditions and animals. Three mixtures reuse HAT. The 12 weeks all overlap the parent evaluation. Improving the count on a strong track gives little evidence for better separation of simultaneous callers. A useful next test would score recovery of the less-covered track against independent source labels.

## Replay

Follow [T-3645 instructions and terms](../weaker-arrivals/README.md) for the [12 later ADEON files](../weaker-arrivals/held-objects.csv) in A and [four tracking tables](../weaker-arrivals/held.sha256) in T. University of New Hampshire and JASCO Applied Sciences (2020), ADEON, [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90), accessed 27 December 2026. Credit @abarsegov for detector and calibration, @lemonleks for [T-2986](../../tools/whale-minutes.md) and @raphaelorlev for the mixture replay. No earlier panel audio is needed.

From the repository root in Bash with Python 3.11.6, NumPy 2.3.5, SciPy 1.17.1, SoundFile 0.13.1, Numba 0.62.1, llvmlite 0.45.1 and DuckDB 1.2.2, set T and A above. The local intermediate contains window indices and masks. Keep it outside Git.

~~~bash
set -eo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
p=experiments/id-weakspan
out=$(mktemp -d)
export NUMBA_CACHE_DIR="$out/cache"
python3 -IB "$p/windows.py" "$T" "$A" > "$out/windows.csv"
for f in score pack side phase check
do
  python3 -IB "$p/$f.py" "$out/windows.csv" | diff -u "$p/$f.txt" -
done
~~~

The extractor calls the parent detector, records clean masks during scoring and checks the published counts. The scoring scripts use only the standard library. No manual assignment or retraining.

[Tracing weak additions](trace.md) · The second clip had 37 of 40 possible restorations before ranking. Reversing the mix order left the results unchanged.
