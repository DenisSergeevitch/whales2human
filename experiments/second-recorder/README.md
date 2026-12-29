# Faint trains before beginnings at Virginia Canyons

[Page](../../theories/current/beginnings-virginia.md) · [plan](plan.md) at `284c6048d3` · runner and scorers committed in `2cc1fa3581`, before any result was read. Python 3 with NumPy, SciPy, Numba, PyArrow and SoundFile. Start in the root of the repository. `CLICKS` holds `VAC2018-510.parquet` from the [T-2986 release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes), SHA-256 in [inputs.sha256](inputs.sha256). `WORK` and `OUT` are empty folders outside the repository.

```sh
python3 experiments/second-recorder/run.py check CLICKS
python3 experiments/second-recorder/run.py pick CLICKS WORK
python3 experiments/second-recorder/run.py cut WORK 6          # 880 recordings, 24.1 GB, streamed, MD5 checked
python3 experiments/second-recorder/run.py search CLICKS WORK OUT 4
python3 experiments/second-recorder/run.py around CLICKS OUT
cp -r OUT results
python3 experiments/second-recorder/score.py                  # output.txt, about a second
python3 -I experiments/second-recorder/recount.py             # recount.txt
python3 experiments/second-recorder/score.py experiments/turn-to-starter/results BLE2018-384   # blake.txt, T-3944's numbers
```

Without the sound, `score.py` and `recount.py` run on the published [results](results). Expected: calibration fails, 21 of 150 with nothing planted; 995 of 1,365 finds; corrected share 65.6%; both votes "search not calibrated here".

**After the score**, none with a vote:

```sh
python3 experiments/second-recorder/after.py > after.txt
python3 experiments/second-recorder/unplanted.py CLICKS WORK > unplanted.csv
python3 experiments/second-recorder/second_check.py CLICKS WORK results
```

[files.csv.gz](files.csv.gz) lists the recordings with the MD5 of the archive. [power.py](power.py) and [power.txt](power.txt) are the sensitivity check made before scoring. `run.py` only sets the recorder name and the archive folder; every search, planted train and rhythm rule is T-3944's program, unchanged.
