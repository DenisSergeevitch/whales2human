# Five full-scan checks of artificial clock recovery

[Plan](id-clockcheck-plan.md) · [Code](id_clockcheck.py) · [40 results](id-clockcheck.csv)

The [#3534 checker](https://github.com/raphaelorlev/whales2human/blob/428d7b2b1f33cab9f8283542b01faa92f9d2f515/experiments/interleaved-clock/check.py) independently searches both directions by indexing two elapsed-time coordinates. We fixed five pair indices before scoring to limit runtime, then scanned all offsets for each of the eight conditions per pair. All five original additions matched the checker's own seeded arrays exactly.

The extended search recovered three original additions (7, 14 and 27). Pairs 0 and 21 each reached only two separated minutes. Neither deletion condition reached three minutes. The only recovery with changing delay was pair 14 at −0.5 ms/s. Neither approach reached three separated minutes on an unmodified list pair, and the single-omission baseline recovered no insertion. These five deliberately spaced pairs check the implementation only. The reused dates and artificial perturbations preclude an independent population estimate or inference of animal absence.

## Replay

Use Python 3.11 and NumPy 2.3.5. Place the [S429C supplement](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt from Tiago A. Marques and the original tag teams including DSWP, and the pinned check.py by @raphaelorlev linked above, in the same external input directory. Run `python3 -IB experiments/id_clockcheck.py "$INPUTS"`.

The wrapper checks the reviewed script's SHA-256 before executing its data loader and function definitions in memory. The loader verifies the source hash. The wrapper skips its batch loops and adds an instrumented copy of its plant function to recover the exact pre-union copies and selected indices. It preserves the original random draws and changes only the copied marks specified in the [loss plan](id-clockloss-plan.md). The CSV contains aggregate minute counts and recovery indicators.
