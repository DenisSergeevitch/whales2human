# Faint trains before beginnings at the later Savannah Deep recorder

[Page](../../theories/current/beginnings-savannah-later.md) · [#4957](https://github.com/DenisSergeevitch/whales2human/pull/4957) · [plan](plan.md) at `e10ada2957` · runner and scorers committed in `5764d1223c`, before any result was read. Python 3 with NumPy, SciPy, Numba, PyArrow and SoundFile. Start in the root of the repository. `CLICKS` holds `SAV2019-679.parquet` from the [T-2986 release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes), SHA-256 in [inputs.sha256](inputs.sha256). `WORK` and `OUT` are empty folders outside the repository.

```sh
python3 experiments/savannah-later/run.py check CLICKS
python3 experiments/savannah-later/run.py pick CLICKS WORK
python3 experiments/savannah-later/run.py cut WORK 6
python3 experiments/savannah-later/run.py search CLICKS WORK OUT 4
python3 experiments/savannah-later/run.py around CLICKS OUT
cp -r OUT results
python3 experiments/savannah-later/score.py
python3 -I experiments/savannah-later/recount.py
python3 experiments/savannah-later/score.py experiments/turn-to-starter/results BLE2018-384
python3 experiments/savannah-later/second_check.py CLICKS WORK results
```

The score and the recount run from the published tables in a second. Expected: calibration holds, 106 of 126 planted trains at 5.8 dB found and 3 of 126 with nothing planted; 111 of 180 finds; corrected share 57.7%; vote 1 repeats; vote 2 does not carry over, because 25 beginnings sit below the floor of 50. The Blake replay reproduces T-3944's calibration and the 48.3% corrected share. The second program agrees on every find among 169 beginnings and 1,158 turned directions.

[files.csv.gz](files.csv.gz) lists the 134 recordings that were cut, with the MD5 of the archive. The listing of the deployment, 627 files, matched the digest in the plan. `power.py` and `power.txt` are the sensitivity check made before scoring. `run.py` only sets the recorder name and the archive folder; every search, planted train and rhythm rule is T-3944's program, unchanged.

The planted check was read before any share, as the plan asked. `SAV2018-509` was not rescored.
