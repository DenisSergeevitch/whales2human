# Clean beginnings and the listener's pace

[Plan](plan.md), frozen before any listener interval around these beginnings was read. [Result](../../theories/current/clean-beginning-pace.md).

```sh
python3 -I experiments/clean-beginning-pace/score.py
python3 -I experiments/clean-beginning-pace/recount.py
python3 -I experiments/clean-beginning-pace/posthoc.py
```

Expect 104 clean beginnings and 89 already-clicking beginnings at 18 dB or louder, 62 and 29 excess cases, 6 paired days, contrast 0.153141, bootstrap 0.027481 to 0.320934, and `VERDICT inconclusive`. The floor asked for 30 excess cases in each arm and 8 paired days.

`score.py` writes [cases.csv](cases.csv) and prints [output.txt](output.txt). `recount.py` reads the same tables and does not import `score.py`. [recount.txt](recount.txt) is its output. `posthoc.py` prints the two readings added after review. They do not change the planned score. [posthoc.txt](posthoc.txt) is its output.
