# T-2440 · Paired effort after a companion coda

[Result](../../theories/current/paired-effort.md) · [Plan](plan.md) frozen in `185211746` before scoring · [Saved output](results/)

Python 3.11 or newer with NumPy and SciPy. Inputs stay outside the checkout: the retagged table of [S19A](../../SOURCES.md#s19a-retagged-deployment) and the eight S06 `prh10` files named in the plan.

```sh
python3 -I experiments/paired-effort/score.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
python3 -I experiments/paired-effort/check.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06"
```

Expect 2 scored starts, restricted starts 0, `R_L +0.500`, and verdict inconclusive. The scorer draws 999 companion-time shifts and took about 30 minutes here. The recount matches the two starts and the three reported ranks to three decimals. No source rows or sensor samples are published.
