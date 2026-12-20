"""Synthetic positive and negative controls for lead_lag.py. No whale data.

Builds seven fake dates. Codas come in bouts and moves are more common during
bouts (a shared situation). Three worlds:

  none      moves and codas only share the bout context
  cue       each other-whale coda starts a wearer move 0.5-5 s later with probability 0.4
  reaction  each wearer move inside a bout draws an other-whale coda 0.5-5 s later, probability 0.4

The analysis should find H_C only in "cue", H_R only in "reaction", neither in "none".

    python -I experiments/lead_lag_synthetic.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))  # this folder only, for lead_lag.py
import lead_lag as L  # noqa: E402

FS = 10.0
HOURS = 3.0
DATES = [f"2000-01-0{k}" for k in range(1, 8)]


def world(kind, seed):
    rng = np.random.default_rng(seed)
    T = HOURS * 3600
    bouts, t = [], 300.0
    while t < T - 600:
        length = rng.uniform(60, 240)
        bouts.append((t, t + length))
        t += length + rng.uniform(120, 600)
    in_bout = lambda x: any(a <= x <= b for a, b in bouts)
    other, wearer = [], []
    for a, b in bouts:
        other += list(a + np.cumsum(rng.exponential(1 / 0.12, 80)))
        wearer += list(a + np.cumsum(rng.exponential(1 / 0.08, 80)))
    other = [x for x in other if in_bout(x)]
    wearer = [x for x in wearer if in_bout(x)]
    moves = [x for x in np.cumsum(rng.exponential(1 / 0.01, 400)) if x < T - 20]
    moves += [x for a, b in bouts for x in a + np.cumsum(rng.exponential(1 / 0.03, 30)) if x < b]
    if kind == "cue":
        moves += [c + rng.uniform(0.5, 5) for c in other if rng.random() < 0.4]
    if kind == "reaction":
        other += [m + rng.uniform(0.5, 5) for m in moves if in_bout(m) and rng.random() < 0.4]
    # moves closer than 3.5 s merge, as the onset rule requires 3 s below threshold
    moves = np.sort(moves)
    kept = [moves[0]]
    for m in moves[1:]:
        if m - kept[-1] > 3.5:
            kept.append(m)
    n = int(T * FS)
    omega = np.full(n, 3.0)
    for m in kept:
        i = int(round(m * FS))
        omega[i:i + 15] = 30.0
    depth = np.full(n, 20.0)
    tag = L.Tag.from_arrays(FS, depth, omega)
    other, wearer = sorted(other), sorted(wearer)
    d = {"other": [(x, 0.8, 0) for x in other], "wearer": [(x, 0.8, 0) for x in wearer],
         "bouts": [(a, b) for a, b in bouts]}
    return tag, d


def verdict(out):
    def ok(excess, p, fc):
        g, pos, n, drop = fc
        return excess > 0 and p <= 0.05 and g > 0 and pos >= 5 and drop > 0
    return (ok(out["after"], out["p_after"], out["forward"]),
            ok(out["before"], out["p_before"], out["reverse"]))


if __name__ == "__main__":
    expected = {"none": (False, False), "cue": (True, False), "reaction": (False, True)}
    for kind in ("none", "cue", "reaction"):
        items = []
        for k, date in enumerate(DATES):
            tag, d = world(kind, 1000 * (1 + list(expected).index(kind)) + k)
            items.append((f"syn{k}", date, tag, d))
        out = L.run(items, quiet=True)
        hc, hr = verdict(out)
        print(f"{kind:9s} anchors {out['anchors']:5d}  excess before {out['before']:+.4f} (p {out['p_before']:.4f})"
              f"  after {out['after']:+.4f} (p {out['p_after']:.4f})  forward gain {out['forward'][0]:+.2f}"
              f" ({out['forward'][1]}/7)  reverse gain {out['reverse'][0]:+.2f} ({out['reverse'][1]}/7)"
              f"  -> H_C {hc}, H_R {hr}  {'as expected' if (hc, hr) == expected[kind] else 'UNEXPECTED'}")
