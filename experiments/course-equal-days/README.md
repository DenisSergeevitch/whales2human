# The shared course of 2017-2018 with every day alike

[Plan](plan.md), public before the score · [Page](../../discoveries/shared-course-leverage.md#the-season-2017-2018-with-every-day-alike) · [#2711](https://github.com/DenisSergeevitch/whales2human/pull/2711)

From the repository root, Python 3.11 or later, standard library, no audio or downloads:

```sh
python3 -I experiments/course-equal-days/days.py --check
python3 -I experiments/course-equal-days/days.py --score
python3 -I experiments/course-equal-days/recount.py
python3 -I experiments/course-equal-days/recount.py --old
```

Seconds each, `--old` about 20. Expected output: [check](check.txt), [score](score.txt), [recount](recount.txt), [older season](older.txt). Expect +0.466 (+0.165 to +0.791) for the common velocity on 26 days, range repaired. `recount.py` was written after the score. Its first block is a separate count of the same rows, the rest are checks chosen afterwards.
