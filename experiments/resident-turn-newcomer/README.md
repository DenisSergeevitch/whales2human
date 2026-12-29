# Resident turn after a listed appearance

Plan, frozen before scoring: [plan.md](plan.md) at `979c54f103`.

The minute, whale and recording tables are already in the repository under `experiments/whale-minutes/`. Python 3.12, standard library only. No sound is opened. No manual scoring steps.

```sh
python3 -I experiments/resident-turn-newcomer/score.py
python3 -I experiments/resident-turn-newcomer/recount.py
```

Expect [output.txt](output.txt) and [recount-output.txt](recount-output.txt) both to print 3,762 scored pairs, 356 recorder-days, primary −0.139363, shift p 0.9980 and `VERDICT failed`. The recount shares no scoring function with the scorer. [days.csv](days.csv) holds the recorder-day means written by the scorer.

Post hoc, after review: `python3 -I experiments/resident-turn-newcomer/posthoc_days.py`. Expect 356 days, equal-day mean −0.139363, day percentiles −1.868750 and 2.500000, and a redrawn interval for the mean of −0.542741 to 0.106086 from 20,000 draws with seed `20261228` ([posthoc-days.txt](posthoc-days.txt)). This redraw does not change the planned score or the verdict.

The first recount was stopped before it printed a score, because rebuilding every minute map on every shift was too slow. The committed recount is the program that produced `recount-output.txt`. The plan text was not changed.
