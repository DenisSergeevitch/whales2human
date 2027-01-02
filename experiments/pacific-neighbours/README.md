# Replay the Pacific neighbour comparison

[Result](../../discoveries/pacific-neighbours.md) · [Plan](plan.md) ·
[T-4259 source and instrument DOIs](https://github.com/abarsegov/whales2human/blob/dcb5112ef2f27a579965fb6a69790c949b1a92a6/SOURCES.md#s-onc-box-ocean-networks-canada-box-arrays)

This replays the **incomplete first reading** (430 pairs), before
[the change to the screen for crowded files](https://github.com/DenisSergeevitch/whales2human/pull/4259#issuecomment-8175725997).
The corrected 448-pair comparison is outside this audit.

From this directory, Python 3.14 or 3.15, standard library. Save the table
outside the checkout. Both programs verify its SHA256 before reading it.

```sh
curl -fLsS https://raw.githubusercontent.com/abarsegov/whales2human/dcb5112ef2f27a579965fb6a69790c949b1a92a6/experiments/pacific-boxes/tracks-2024.csv.gz -o /tmp/onc-4259-2024.csv.gz
python3 -I audit.py --test
python3 -I audit.py /tmp/onc-4259-2024.csv.gz | diff -u result.txt -
python3 -I recount.py /tmp/onc-4259-2024.csv.gz | diff -u check.txt -
```

[Audit](audit.py) fits slopes once on the selected windows and transforms
means and slopes algebraically. The columns after each method name are
near and far contribution counts, including every valid reassignment for
controls. Span is the parent comparison. Common, triple and plain use
exact common times. Plain omits cosine weights. Run rows show signed sums
and absolute sums, then the contrast and excesses after omission.

[Recount](recount.py) reconstructs each path point by point, fits slopes
from pairwise differences and enumerates ordered focal, near and far roles.
The same agent wrote both. It checks the estimates and the April omission,
without repeating the bootstrap or reconstructing tracks from audio.
Expect +0.100903 for the 46 focal comparisons outside Barkley, −0.374209
without 19–20 April. A wrong input must fail. Synthetic checks cover
a shared turn, reversal, angular wrapping, both cutoffs and lost follow-up.
