# Seen but silent: files

[Result](../../theories/failed/seen-but-silent.md) · [Plan](plan.md)

```sh
python3 -I experiments/seen-but-silent/replay.py
```

No packages, some seconds. Expected: first reading 87 of 379, 73 of 121, 1 of 60, all marks pass. Strict reading 16 of 379, 50 of 121, 0 of 60, no mark passes, "undecided". 95 flagged clips on silent days, 70 trains only. Known sounds: 29 of 240, 10 of 238, 26 of 239. Train days 71: 67 and 0. Humpback on 3 silent days. Strict clips: 17 on 16 days, 6 days sea lion or seal, 3 humpback, 7 without agreement. Then coverage, and both readings again on well covered days only.

```sh
python3 -I experiments/seen-but-silent/select_days.py clips
python3 -I experiments/seen-but-silent/select_days.py days
```

The first picks the 500 clips again from `candidates.csv`, offline. The second asks the NOAA bucket and GBIF again (two to three minutes) and compares with our days. On 28 December 2026 it gave the same 540 Monterey days in the same groups. GBIF changes, so later runs may differ.

- `days.csv`: the 560 station-days, group, whether the table is silent on both neighbour days, and the coverage: pieces that start in that UTC day, their minutes, and the first and last start. Control days: ten per station, drawn with seed 0 from July and August days that have a file.
- `pilot.csv`: the 40 Monterey days of the pilot. They are in no count.
- `candidates.csv`: all 1,291 pieces the program scored 0.90 or more or flagged. `read` marks the 500 that the readers saw.
- `audio.csv`: the 2,478 sound files used (station, object name in the bucket `noaa-passive-bioacoustic`, size in bytes).
- `clips.csv`: the 500 clips with start time, the program's score and the four votes (A and B: Y, Q or -; C and D: H, T or N). `blue_whale_sweep` marks the two clips that both readers of the second round named.
- `references.csv`: the 717 pieces of known sea lions and seals, quiet hours and humpback days, with votes of readers E and F on the held-out ones. The columns E and F of `clips.csv` belong to the same round.
- `flacbit.py`: reads a piece from the middle of a FLAC file by byte range. Needs `av` and `numpy`.
- `listen.py`: takes the pieces and scores them. Needs `torch`, `scipy` and the [detector folder of Ear of Poseidon](https://github.com/crimeacs/phasehunter-coda-live/tree/8f608da6e1b2b954d57594f57a730931d95c633c/detector), public since 28 December 2026, in `POSEIDON_BACKEND`. SHA-256 of the files that score humpbacks: [detector.sha256](detector.sha256). The weights are CC BY-NC-SA 4.0. The output of our run is `candidates.csv`. About 16 GB of traffic. Usage: `python listen.py days.csv out/main.jsonl 48 6`.
- The votes are made by eye and cannot be replayed, only read again.

The sound and the sighting records are not here.
