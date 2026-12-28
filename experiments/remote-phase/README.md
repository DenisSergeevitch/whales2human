# Replay the remote pause and the missing-call test

[Plan](plan.md) · [Grouping diagnostic](grouping.md) · [Report](../../theories/current/remote-phase.md)

Obtain the 16 names in the plan as WAV and first-sheet XLS pairs under `$D/Remote/` from [S62R](../../SOURCES.md#s62r-remote-codas). [Drive IDs](../remote-shortage-files.tsv) and [input hashes](../paired-opening.sha256). No S120 or tag files needed. With Python 3.14.6, numpy 2.5.5, scipy 1.18.1, soundfile 0.14.0 and xlrd 2.0.2 from the root run

```sh
python3 -I experiments/remote-phase/run.py "$D"
python3 -I experiments/remote-phase/check.py "$D"
```

[run.py](run.py) verifies both hashes per file, replays the parent count, drops similar rows, rebuilds pauses, plants calls on competing clocks and fits the forecasts. All timing comparisons use one file's own clock. Each recovery triple gives trials, complete timing matches, then those also matching B. Misses are trials minus the last number. In the score output “expected” sums held probabilities assigned to exposed alternatives. “short” scores a subset of the same predictions. “nan” means an offset had no training support. Reversing the ratio preserves risk sets and histories. The 0 and 700 ms checks retain primary calibration. The final split decomposition has no offset calibration by design.

[check.py](check.py) reopens the inputs, compares integer gap exclusions, matches every click to its nearest surviving peak and checks the fits with Newton steps and a direct odds sum. It shares the source parser, pulse estimator, risk sets, crop construction and scipy peak finder. No independent annotation or replication. No manual judgments after acquisition.
