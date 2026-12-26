# hear-overlap-split

Splitting interleaved codas on the [S62R](../../SOURCES.md#s62r-remote-codas) remote recordings. Result page: [theories/failed/overlap-split.md](../../theories/failed/overlap-split.md). Plan: [plan.md](plan.md), kept as written; two of its statements are corrected on the [result page](../../theories/failed/overlap-split.md#corrected-26-december-2026) (known dates, earlier splits of the same rows).

Inputs: the 33 first-sheet XLS files and 33 WAV files of S62R in one folder `$D` (`*.xls` and `wav/*.WAV`). `split.py` checks all 66 against [paired-opening.sha256](../paired-opening.sha256) and stops on any mismatch. No source data is in the repository.

```sh
bash experiments/hear-overlap-split/replay.sh "$D" | cmp - experiments/hear-overlap-split/score.txt
```

[replay.sh](replay.sh) runs the scripts below in turn and wrote [score.txt](score.txt). About one minute. No manual step. Python 3.13.14, NumPy 2.5.5, SciPy 1.18.1, soundfile 0.14.0, xlrd 2.0.2, pandas 3.1.2.

```sh
python3 -I experiments/hear-overlap-split/split.py "$D"            # plan: (A) splitting, (B) audio
python3 -I experiments/hear-overlap-split/split.py "$D" --wide     # dated note 1: 348-pair reading
python3 -I experiments/hear-overlap-split/recount.py "$D"          # separately written recount of (A) and (B)
python3 -I experiments/hear-overlap-split/posthoc.py "$D"          # post hoc: duplicate rows, echo-like pairs
python3 -I experiments/hear-overlap-split/stereo027.py "$D"        # post hoc: channel delay on CETI22-027
python3 -I experiments/hear-overlap-split/posthoc_review.py "$D"   # post hoc, first review: wider grid, exclusions, size-matched chance
python3 -I experiments/hear-overlap-split/posthoc_controls.py "$D" # post hoc, later reviews: known and inferred days, features, harder controls, tracker, echoes, stereo lag
```

Key lines: `(A) test recall R1 - R0 = -0.0108  95% group bootstrap [-0.0276, +0.0121]` → FAIL; `(B) share difference +0.7957  95% group bootstrap [+0.6422, +0.8490]` → PASS. In the last script, `(B) pair click order, numbers up to 5 apart + known days: +0.6791 [+0.5653, +0.7065]`.
