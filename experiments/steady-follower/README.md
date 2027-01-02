# T-5654 · Replay of the steady follower

[Page](../../theories/current/steady-follower.md) · [Plan](plan.md), public in `0c205b092` before the score · [#5654](https://github.com/DenisSergeevitch/whales2human/pull/5654) · @evendontask

From the repository root, Python 3.11 or later with NumPy and, for the learner, scikit-learn. No download, no manual step. It reads only tables of this repository ([checksums](inputs.sha256)). Made with Python 3.13.1, NumPy 2.6.0 and scikit-learn 1.10.0. Another scikit-learn can move the learner by a tenth of a percent.

| Command, in `experiments/steady-follower` | Time | Output |
| --- | --- | --- |
| `python3 world.py` | seconds | [made-up whales and tests](world.txt) |
| `python3 follow.py check` | 20 s | [the published numbers](check.txt), from our own program |
| `python3 follow.py score` | under a minute | [planned score](score.txt), straight lines |
| `python3 learner.py score depth`, then `pace` | 1 and 3 min | [planned score](score-learner.txt), learner |
| `python3 follow.py more` | 2 min | [planned checks without a vote](more.txt) |
| `python3 published_way.py` | 30 s | [the published follower in the test seasons](published-way.txt), with the functions of T-2331 alone |
| `python3 after.py dose all` | 1 min | [equal strength](after-strength.txt) |
| `python3 after.py same depth`, and `side`, `rate`, `pace` | 1 min | [same seasons](after-same-seasons.txt) |
| `python3 after.py draws`, `seasons` | 3 min each, six processes | [20 draws of the strangers](after-draws.txt) |
| `python3 after.py hide`, `strong` | 20 s each | [what hides the follower](after-learner.txt) |
| `python3 recount.py lines`, `speed`, `learner` | 1 min | [second program](recount.txt) |

Expect `-0.5%` for the lowest steady follower of the learner against `+2.7%` published, and `rate, 20% of the gap closed +2.4% (-3.2 to +7.1)` from `published_way.py`.

`follow.py` and `learner.py` got the followers `held` and `full` and a seed after the score. `follow.py score` still prints the planned output to the last byte. `after.py`, `published_way.py` and `recount.py` are of after the score.
