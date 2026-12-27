# The neighbours' forecast with every day alike

[Plan](plan.md), public before the score · [Page](../../discoveries/group-keeps-course.md#every-day-alike) · [#2714](https://github.com/DenisSergeevitch/whales2human/pull/2714)

From the repository root, Python 3.11 or later, no audio. `forecast.py` needs numpy (2.5.5 used), `recount.py` nothing:

```sh
python3 -I experiments/forecast-equal-days/forecast.py --check
python3 -I experiments/forecast-equal-days/forecast.py --score
python3 -I experiments/forecast-equal-days/recount.py
```

Each takes seconds. Expected output: [check](check.txt), [score](score.txt), [recount](recount.txt). Expect +0.560 (+0.341 to +0.775) beside own movement on 37 days. `recount.py` was written after the score: its first block is a second count without numpy, the rest are checks chosen afterwards.

For the [corrected tables](score-corrected.txt), put `season-forecasts.csv` and `later-forecasts.csv` from `experiments/adeon/corrected` of [#2272](https://github.com/DenisSergeevitch/whales2human/pull/2272) (commit `3f3c5ed46`) in a folder and name it after `--score`. SHA-256 are in the program.
