"""When two companions come up minutes apart, does the first stay up longer, or the second leave sooner, than usual?

who_waits.py S06 --plan   cases and power; no rest is compared with a companion
who_waits.py S06          the score

Needs numpy and scipy. Rules: plan.md
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.stats import rankdata

# Seconds added to each tag's own clock (T-1229; 133b from shared codas, T-1452). Two records skip seconds (T-429).
ADD = {"sw14_119a": 0, "sw14_119b": 1870.17, "sw15_061b": 0, "sw15_061c": 3833.84, "sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84,
       "sw15_090a": 0, "sw15_090b": 1449.72, "sw15_091a": 0, "sw15_091b": 2011.47, "sw16_133a": 0, "sw16_133b": 109.28}
SKIP, END = {"sw15_091a": (6432, 11.23)}, {"sw15_078c": 16346}
SURFACE, DEEP, NEAR, FAR, ENOUGH = 10.0, 200.0, 60.0, 900.0, 4


def load(folder):
    """Per tag: whole stays between two dives below DEEP, as (came up, left), seconds on the common clock."""
    out = {}
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        known, name = line.split()
        f, tag = Path(folder) / name[4:], name[4:13]
        with open(f, "rb") as h:
            assert hashlib.file_digest(h, "sha256").hexdigest() == known, name
        m = loadmat(f, variable_names=["p", "fs"])
        fs, p = float(m["fs"].ravel()[0]), m["p"].ravel().astype(float)
        p = p[:int(END[tag] * fs)] if tag in END else p
        out[tag] = stays(tag, p, fs)
    return out


def common(tag, i, fs):
    at, n = SKIP.get(tag, (np.inf, 0))
    return i / fs + (n if i / fs > at else 0) + ADD[tag]


def stays(tag, p, fs, surface=SURFACE):
    down = np.r_[False, p >= surface, False]
    a, b = np.flatnonzero(down[1:] & ~down[:-1]), np.flatnonzero(~down[1:] & down[:-1])
    deep = [(i, j) for i, j in zip(a, b) if p[i:j].max() >= DEEP]
    return np.array([(common(tag, x[1], fs), common(tag, y[0], fs)) for x, y in zip(deep, deep[1:])]).reshape(-1, 2)


def cases(tags, near=NEAR, far=FAR):
    """Arrivals of two companions NEAR to FAR seconds apart, each the other's nearest: (first tag, its stay, second tag, its stay, gap).

    Chosen by the arrivals alone. Whether the first was still up when the second came is not asked, since that would pick long stays.
    """
    out = []
    names = sorted(tags)
    for x in names:
        for y in names:
            if x < y and x[:8] == y[:8] and len(tags[x]) and len(tags[y]):
                lag = tags[y][:, 0][None, :] - tags[x][:, 0][:, None]
                for i in range(len(lag)):
                    j = abs(lag[i]).argmin()
                    if abs(lag[:, j]).argmin() == i and near <= abs(lag[i, j]) <= far:
                        out.append((x, i, y, j, lag[i, j]) if lag[i, j] > 0 else (y, j, x, i, -lag[i, j]))
    return out


def ranks(rest):
    """Place of each rest among the whale's own, 0 shortest, 1 longest. Tags with fewer than ENOUGH rests do not count."""
    return {t: (rankdata(v) - 1) / (len(v) - 1) if len(v) >= ENOUGH else np.full(len(v), np.nan) for t, v in rest.items()}


def score(c, r):
    return np.nanmean([r[a][i] for a, i, _, _, _ in c]), np.nanmean([r[b][j] for _, _, b, j, _ in c])


def chance(c, r, rng, n):
    """Each whale keeps its arrivals and gets its own rests in another order."""
    return np.array([score(c, {t: rng.permutation(v) for t, v in r.items()}) for _ in range(n)])


def judge(got, null):
    """One-sided p: the first longer, the second shorter."""
    return (1 + (null[:, 0] >= got[0] - 1e-9).sum()) / (len(null) + 1), (1 + (null[:, 1] <= got[1] + 1e-9).sum()) / (len(null) + 1)


def main():
    tags = load(sys.argv[1])
    rest = {t: v[:, 1] - v[:, 0] for t, v in tags.items()}
    c, r, rng = cases(tags), ranks(rest), np.random.default_rng(20261222)
    null = chance(c, r, rng, 4999)
    if sys.argv[2:] == ["--plan"]:
        print(f"{len(c)} pairs of arrivals 1 to 15 min apart on {len({x[0][:8] for x in c})} dates; the first counts in {sum(~np.isnan(r[x[0]][x[1]]) for x in c)}, the second in {sum(~np.isnan(r[x[2]][x[3]]) for x in c)}")
        for q in (0, .3, .5, .7):
            hit = np.zeros(2)
            for _ in range(200):
                for k in (0, 1):
                    new = {t: rng.permutation(v) for t, v in rest.items()}
                    for a, i, b, j, gap in c:
                        if rng.random() < q:
                            if k == 0:
                                new[a][i] = gap + new[b][j]
                            elif new[a][i] - gap > 60:
                                new[b][j] = new[a][i] - gap
                    s = ranks(new)
                    hit[k] += judge(score(c, s), chance(c, s, rng, 199))[k] <= .025
            print(f"  if one adjusts so that both leave at once in {q:.0%} of cases: first waits, found in {hit[0] / 200:.0%}; second hurries, found in {hit[1] / 200:.0%}")
        return
    got = score(c, r)
    p = judge(got, null)
    for name, g, m, q, yes in zip(("first up", "second up"), got, null.mean(0), p, ("the first waits", "the second hurries")):
        print(f"{name}: mean place of its rest among its own {g:.2f}, by chance {m:.2f}, one-sided p {q:.4f}  -> {yes if q <= .025 else 'not shown'}")


if __name__ == "__main__":
    main()
