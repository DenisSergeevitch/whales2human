# The shared depth by month

[Plan](plan.md), public before the score · [Page](../../theories/failed/depth-by-month.md) · [#2715](https://github.com/DenisSergeevitch/whales2human/pull/2715)

From the repository root, Python 3.11 or later, no audio or downloads. `month.py` needs numpy (2.5.5 used), `recount.py` nothing:

```sh
python3 -I experiments/depth-by-month/month.py --check
python3 -I experiments/depth-by-month/month.py --score
python3 -I experiments/depth-by-month/recount.py
```

The check takes half a minute on eight cores, the others seconds. Expected output: [check](check.txt), [score](score.txt), [recount](recount.txt). Expect −0.133 (−0.449 to +0.176) for late less early months and +0.563 (+0.147 to +0.974) for the older seasons less 2019-2020 in early months.

`depth.py` and `likeness.py` are the two programs of [#2713](https://github.com/DenisSergeevitch/whales2human/pull/2713), copied without a change. They share no code and give the value of each day. `recount.py` was written after the score.
