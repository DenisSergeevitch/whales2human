# Faint trains before beginnings at Savannah Deep

[Page](../../theories/current/beginnings-savannah.md) · [#4565](https://github.com/DenisSergeevitch/whales2human/pull/4565) · [plan](plan.md) at `2bd2895e1d` · runner and scorers committed in `7d551deb48`, before any result was read. Python 3 with NumPy, SciPy, Numba, PyArrow and SoundFile. Start in the root of the repository. `CLICKS` holds `SAV2018-509.parquet` from the [T-2986 release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes), SHA-256 in [inputs.sha256](inputs.sha256). `WORK` and `OUT` are empty folders outside the repository.

```sh
python3 experiments/savannah-beginnings/run.py check CLICKS
python3 experiments/savannah-beginnings/run.py pick CLICKS WORK
python3 experiments/savannah-beginnings/run.py cut WORK 6
python3 experiments/savannah-beginnings/run.py search CLICKS WORK OUT 4
python3 experiments/savannah-beginnings/run.py around CLICKS OUT
cp -r OUT results
python3 experiments/savannah-beginnings/score.py
python3 -I experiments/savannah-beginnings/recount.py
python3 experiments/savannah-beginnings/score.py experiments/turn-to-starter/results BLE2018-384
python3 experiments/savannah-beginnings/second_check.py CLICKS WORK results
```

The score and the recount run from the published tables in a second. Expected: calibration fails, 116 of 146 planted trains at 5.8 dB found and 12 of 146 with nothing planted; 153 of 241 finds; corrected share 59.2%; both votes "search not calibrated here". The Blake replay reproduces T-3944's calibration and the 48.3% corrected share. The second program agrees on every find among 200 beginnings and 1,372 turned directions.

[files.csv.gz](files.csv.gz) lists the 188 recordings that were cut, with the MD5 of the archive. The listing of the deployment, 543 files, matched the digest in the plan. `power.py` and `power.txt` are the sensitivity check made before scoring. `run.py` only sets the recorder name and the archive folder; every search, planted train and rhythm rule is T-3944's program, unchanged.

The plan counted 46 days from a ten-character cut of the recording name. The recording name is `YYYYMMDDTHHMMSSZ`, so that cut is not a day. The score counts 36 days. The beginnings, recordings and weeks are as planned.
