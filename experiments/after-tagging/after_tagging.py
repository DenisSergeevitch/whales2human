"""Do companions still leave the surface together once the first hours after tagging are over?

after_tagging.py S06 --plan   numbers of departures by hour and power; no departure is compared with a companion's
after_tagging.py S06          the score

Needs numpy and scipy. Rules: plan.md
"""
import hashlib
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.io import loadmat

# Start of each record on the clock of its pair, taken as the moment of tagging (T-1229; 133b from shared codas, T-1452).
ADD = {"sw14_119a": 0, "sw14_119b": 1870.17, "sw15_061b": 0, "sw15_061c": 3833.84, "sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84,
       "sw15_090a": 0, "sw15_090b": 1449.72, "sw15_091a": 0, "sw15_091b": 2011.47, "sw16_133a": 0, "sw16_133b": 109.28}
SKIP, END = {"sw15_091a": (6432, 11.23)}, {"sw15_078c": 16346}
SURFACE, DEEP, TOGETHER, SHIFT, HOUR = 10.0, 200.0, 60.0, 2400.0, 3600.0
PAIRS = [(x, y) for x, y in combinations(sorted(ADD), 2) if x[:8] == y[:8]]


def load(folder):
    out = {}
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        known, name = line.split()
        f, tag = Path(folder) / name[4:], name[4:13]
        with open(f, "rb") as h:
            assert hashlib.file_digest(h, "sha256").hexdigest() == known, name
        m = loadmat(f, variable_names=["p", "fs"])
        fs, p = float(m["fs"].ravel()[0]), m["p"].ravel().astype(float)
        out[tag] = (p[:int(END[tag] * fs)] if tag in END else p), fs
    return out


def common(tag, i, fs):
    at, n = SKIP.get(tag, (np.inf, 0))
    return i / fs + (n if i / fs > at else 0) + ADD[tag]


def leave(tag, p, fs, surface=SURFACE, deep=DEEP):
    """Every departure from the surface into a dive below `deep`, on the common clock. A dive already under way at tagging does not count."""
    down = np.r_[False, p >= surface, False]
    a, b = np.flatnonzero(down[1:] & ~down[:-1]), np.flatnonzero(~down[1:] & down[:-1])
    return np.array([common(tag, i, fs) for i, j in zip(a, b) if i > 60 * fs and p[i:j].max() >= deep])


def joint(go, lo, hi, move=None, near=TOGETHER):
    """Departures of two companions within `near` seconds, the earlier tag's lying `lo` to `hi` hours after the later tagging."""
    n = 0
    for x, y in PAIRS:
        if x in go and y in go:
            a = go[x]
            t = (a - max(ADD[x], ADD[y])) / HOUR
            a = a[(t >= lo) & (t < hi)]
            b = go[y] + (move[y] - move[x] if move else 0)
            if len(a) and len(b):
                n += (abs(a[:, None] - b[None, :]).min(1) <= near).sum()
    return n


def test(go, lo, hi, rng, n=9999, near=TOGETHER, shift=SHIFT):
    """Chance: each whale's whole record slides by its own amount."""
    real = joint(go, lo, hi, None, near)
    null = np.array([joint(go, lo, hi, {t: rng.uniform(-shift, shift) for t in go}, near) for _ in range(n)])
    return real, null, (1 + (null >= real).sum()) / (n + 1)


def main():
    go = {t: leave(t, *v) for t, v in load(sys.argv[1]).items()}
    rng = np.random.default_rng(20261222)
    if sys.argv[2:] == ["--plan"]:
        t = np.concatenate([(go[x] - max(ADD[x], ADD[y])) / HOUR for x, y in PAIRS])
        print("departures of the earlier tag of each pair by hour after the later tagging:", {f"{h}-{h + 1}": int(((t >= h) & (t < h + 1)).sum()) for h in range(12)})
        for q in (0, .15, .3, .45):
            hit = 0
            for _ in range(150):
                new = {k: v + rng.uniform(-SHIFT, SHIFT) for k, v in go.items()}
                for x, y in PAIRS:                       # a companion within 15 minutes joins with chance q
                    for k, a in enumerate(new[y]):
                        j = abs(new[x] - a).argmin() if len(new[x]) else None
                        if j is not None and abs(new[x][j] - a) < 900 and rng.random() < q:
                            new[y][k] = new[x][j] + rng.uniform(0, 30)
                hit += test(new, 3, 99, rng, 199)[2] <= .05
            print(f"  if a companion due within 15 min joins in {q:.0%} of cases: found after hour 3 in {hit / 150:.0%}")
        return
    late, null, p = test(go, 3, 99, rng)
    print(f"from hour 3 on: {late} joint departures, by chance {null.mean():.2f}, p {p:.4f}")
    early, enull, ep = test(go, 0, 3, rng)
    print(f"first 3 hours:  {early} joint departures, by chance {enull.mean():.2f}, p {ep:.4f}")
    print("->", "joint departures outlast the first three hours" if p <= .05 else "seen only in the first three hours" if ep <= .05 else "open")


if __name__ == "__main__":
    main()
