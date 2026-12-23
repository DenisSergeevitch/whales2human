"""Do two companions under water at the same time hunt at more similar depths than neighbouring dives of the same pair?

same_depth.py S06 --plan   dives, cases and power; no depth of one whale is compared with the other's
same_depth.py S06          the score

Needs numpy and scipy. Rules: plan.md
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat

# Seconds added to each tag's own clock (T-1229; 133b from shared codas, T-1452). Two records skip seconds (T-429).
ADD = {"sw14_119a": 0, "sw14_119b": 1870.17, "sw15_061b": 0, "sw15_061c": 3833.84, "sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84,
       "sw15_090a": 0, "sw15_090b": 1449.72, "sw15_091a": 0, "sw15_091b": 2011.47, "sw16_133a": 0, "sw16_133b": 109.28}
SKIP, END = {"sw15_091a": (6432, 11.23)}, {"sw15_078c": 16346}
SURFACE, DEEP, BOTTOM, SHARE = 10.0, 200.0, .8, .5


def load(folder):
    """Per tag: whole dives below DEEP as rows of start, end (common clock, s) and hunting depth (m)."""
    out = {}
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        known, name = line.split()
        f, tag = Path(folder) / name[4:], name[4:13]
        with open(f, "rb") as h:
            assert hashlib.file_digest(h, "sha256").hexdigest() == known, name
        m = loadmat(f, variable_names=["p", "fs"])
        fs, p = float(m["fs"].ravel()[0]), m["p"].ravel().astype(float)
        out[tag] = dives(tag, p[:int(END[tag] * fs)] if tag in END else p, fs)
    return out


def common(tag, i, fs):
    at, n = SKIP.get(tag, (np.inf, 0))
    return i / fs + (n if i / fs > at else 0) + ADD[tag]


def dives(tag, p, fs):
    """Hunting depth: the median of all depths deeper than 80% of the greatest depth of the dive."""
    down = np.r_[False, p >= SURFACE, False]
    a, b = np.flatnonzero(down[1:] & ~down[:-1]), np.flatnonzero(~down[1:] & down[:-1])
    return np.array([(common(tag, i, fs), common(tag, j, fs), np.median(p[i:j][p[i:j] >= BOTTOM * p[i:j].max()]))
                     for i, j in zip(a, b) if i > 0 and j < len(p) and p[i:j].max() >= DEEP])


def cases(tags, share=SHARE):
    """Dives of two companions that overlap for at least `share` of the shorter one, each the other's best: (tag, n, tag, n)."""
    out, names = [], sorted(tags)
    for x in names:
        for y in names:
            if x < y and x[:8] == y[:8]:
                u, v = tags[x], tags[y]
                both = np.minimum(u[:, 1][:, None], v[:, 1]) - np.maximum(u[:, 0][:, None], v[:, 0])
                both = both / np.minimum((u[:, 1] - u[:, 0])[:, None], v[:, 1] - v[:, 0])
                for i in range(len(u)):
                    j = both[i].argmax()
                    if both[i, j] >= share and both[:, j].argmax() == i:
                        out.append((x, i, y, j))
    return out


def differences(c, z):
    """Per case: how far apart the depths are now, less the mean for neighbouring dives (one earlier, one later), log units."""
    out = []
    for x, i, y, j in c:
        far = [abs(z[x][i + a] - z[y][j + b]) for a, b in ((0, -1), (0, 1), (-1, 0), (1, 0)) if 0 <= i + a < len(z[x]) and 0 <= j + b < len(z[y])]
        out.append(abs(z[x][i] - z[y][j]) - np.mean(far) if far else np.nan)
    return np.array(out)


def score(c, d):
    """Mean over pairs of tags, so that a long record does not decide alone."""
    k = np.array([x + y for x, _, y, _ in c])
    return np.array([np.nanmean(d[k == q]) for q in sorted(set(k))])


def flip(v):
    """One-sided exact sign-flip test over pairs of tags: nearer now than beside."""
    s = 1 - 2 * ((np.arange(2 ** len(v))[:, None] >> np.arange(len(v))) & 1)
    return float((s @ v <= v.sum() + 1e-12).mean())


def main():
    tags = load(sys.argv[1])
    c, z = cases(tags), {t: np.log(v[:, 2]) for t, v in tags.items()}
    if sys.argv[2:] == ["--plan"]:
        print(f"{sum(map(len, tags.values()))} dives, {len(c)} cases, {len({x + y for x, _, y, _ in c})} pairs of tags, {len({x[:8] for x, *_ in c})} dates")
        print("  dives per tag: " + ", ".join(f"{t[2:]} {len(v)}" for t, v in tags.items()))
        rng = np.random.default_rng(20261222)
        for pull in (0, .25, .5, .75):
            hit = 0
            for _ in range(1000):
                new = {t: rng.permutation(v) for t, v in z.items()}
                for x, i, y, j in c:
                    new[y][j] += pull * (new[x][i] - new[y][j])
                hit += flip(score(c, differences(c, new))) <= .05
            print(f"  if the second closes {pull:.0%} of the distance: found in {hit / 1000:.0%}")
        return
    d = differences(c, z)
    v = score(c, d)
    print(f"{len(c)} cases: now nearer than beside in {(d < 0).sum()}; mean over {len(v)} pairs {v.mean():+.3f} log units ({np.exp(v.mean()) - 1:+.1%}), one-sided p {flip(v):.4f}  -> {'they hunt at one depth' if flip(v) <= .05 else 'not shown'}")


if __name__ == "__main__":
    main()
