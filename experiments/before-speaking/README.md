# Slow movement before a whale's own call

Follow-up inside [T-1493](../../theories/current/woken.md#the-lead-tested-with-slow-movement) · [Plan](plan.md) · [Saved output](results/)

Same inputs and software as [experiments/woken](../woken/README.md).

```sh
python3 -I experiments/before-speaking/score.py "$D/retagged/codas.csv" "$D/S06" --planted
python3 -I experiments/before-speaking/score.py "$D/retagged/codas.csv" "$D/S06" --real
python3 -I experiments/before-speaking/check.py "$D/retagged/codas.csv" "$D/S06"
```

Expect 57 own calls with tilt +2.5 (p 0.5041) and slow push +4.9 (p 0.1950).
