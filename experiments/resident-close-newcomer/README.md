# After a track first appears, does a resident close the distance?

[Plan](plan.md) · [score](score.py) · [recount](recount.py) · [output](output.txt) · [recount output](recount-output.txt) · [result](../../theories/current/resident-close-newcomer.md)

The plan was committed in `689d3f6d77` before any pair distance around a listed appearance was computed. The scorers were committed in `e1bc97730f` before the score was run.

```sh
python3 -I experiments/resident-close-newcomer/score.py
python3 -I experiments/resident-close-newcomer/recount.py
python3 -I experiments/resident-close-newcomer/posthoc.py
```

Expect 7,053 new tracks, 3,762 bearing pairs, 857 echo pairs, 586 scored pairs, 37 recorder-days, 4 recorders, primary `5.883821`, day spread `-154.001545` to `182.307324`, shift p `0.4050` and `VERDICT inconclusive`.

The post-hoc command, added after review, redraws the 37 day means and recounts the score without the extra comparison-whale screens. Expect a mean interval of `-21.923594` to `37.901553` and, without those screens, 595 pairs and primary `3.789792`. It does not change the planned score. Output: [posthoc-output.txt](posthoc-output.txt).

Inputs are the published minute tables. Their SHA-256 values are in [inputs.sha256](inputs.sha256). No sound is opened. No manual scoring step remains.

The recount shares no scoring function with `score.py`. One pair was recomputed by hand from the tables: `BLE2017-501`, recording `20180206T194331Z`, new track 4, resident 0, minute 2. Closing to the new track `19.891406` m, closing to the one comparison whale `44.568764` m, excess `-24.677358` m.
