"""Do two companions exchange a coda in the last minute before they leave the surface together?

last_minute.py S06 retag.csv --plan   stays and power; no coda is compared with a departure
last_minute.py S06 retag.csv          the score

Prints counts only. Rules: plan.md. Needs numpy and scipy.
"""
import csv
import hashlib
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.io import loadmat

# Offsets of SHARED_CLICKS in ../companion-stop (T-1229). The sensors and codas of two tags skip seconds that the
# click file counts (theories/failed/next-click.md), so those seconds are put back first.
PAIRS = {"sw14_119": {"a": 0, "b": 1870.17}, "sw15_061": {"b": 0, "c": 3833.84},
         "sw15_078": {"a": 0, "b": 1224.22, "c": 2466.84}, "sw15_090": {"a": 0, "b": 1449.72}, "sw15_091": {"a": 0, "b": 2011.47}}
SKIP = {"sw15_091a": (6432, 11.23), "sw15_078c": (16346, 12.0)}     # the second length is only known to be 9 to 17 s
SURFACE, UNDER, DEEP, TOGETHER, LAST = 10.0, 50.0, 200.0, 60.0, 60.0
RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
HASHES = Path(__file__).with_name("inputs.sha256")


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def common(tag, t):
    t = np.asarray(t, float)
    at, length = SKIP.get(tag, (np.inf, 0))
    return t + np.where(t > at, length, 0) + PAIRS[tag[:8]][tag[8]]


def load(folder, table):
    """Per tag: depth and rate; codas as (start on the common clock, made by the wearer)."""
    known = dict(reversed(line.split()) for line in HASHES.read_text().splitlines())
    depth, codas = {}, {}
    for d, g in PAIRS.items():
        for x in g:
            f = Path(folder) / f"{d}{x}prh10.mat"
            assert digest(f) == known["S06/" + f.name], f.name
            m = loadmat(f, variable_names=["p", "fs"])
            depth[d + x] = m["p"].ravel().astype(float), float(m["fs"].ravel()[0])
    assert digest(table) == RETAG, "a different coda table"
    with open(table, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            for tag in depth:
                if r["Tag"] == "sw" + tag[5:]:
                    codas.setdefault(tag, []).append((float(common(tag, float(r["TsTo"]))), float(r["Focal"]) == 1))
    return depth, {t: np.array(sorted(v)) for t, v in codas.items()}


def stays(tag, p, fs, surface=SURFACE):
    """Each time at the surface that ends in a dive below DEEP: arrival and departure on the common clock."""
    up, deep = np.flatnonzero(p < surface), np.flatnonzero(np.diff((p >= DEEP).astype(int)) == 1) + 1
    k = np.searchsorted(up, deep) - 1
    leave, under = np.unique(up[k[k >= 0]] + 1), np.flatnonzero(p > UNDER)
    k = np.searchsorted(under, leave) - 1
    return [(float(common(tag, under[j] / fs)), float(common(tag, x / fs))) for j, x in zip(k, leave) if j >= 0]


def shared(depth, surface=SURFACE, together=TOGETHER):
    """Stays when both were up: date, tags, begin, first departure, together or not, which tag left first."""
    out = []
    for d, g in PAIRS.items():
        for x, y in combinations([d + k for k in g], 2):
            for a0, a1 in stays(x, *depth[x], surface):
                for b0, b1 in stays(y, *depth[y], surface):
                    begin, end = max(a0, b0), min(a1, b1)
                    if end - begin >= LAST:
                        out.append((d, (x, y), begin, end, abs(a1 - b1) < together, x if a1 <= b1 else y))
    return out


def heard(codas, tags):
    return np.sort(np.concatenate([codas[t][:, 0] for t in tags if t in codas] or [np.array([])]))


def chance(when, begin, end, last=LAST):
    """Share of all placements of a window of `last` seconds inside the stay that hold a coda."""
    ends = np.linspace(begin + last, end, 4001) if end - begin > last else np.array([end])
    return (np.searchsorted(when, ends, "right") > np.searchsorted(when, ends - last, "right")).mean()


def score(rows, codas, last=LAST, rng=None, n=99999):
    hit = np.array([((w := heard(codas, r[1])) > r[3] - last).astype(int) @ (w <= r[3]) > 0 for r in rows])
    luck = np.array([chance(heard(codas, r[1]), r[2], r[3], last) for r in rows])
    draw = (rng.random((n, len(rows))) < luck).sum(1)
    return hit, luck, (1 + (draw >= hit.sum()).sum()) / (n + 1), (1 + (draw <= hit.sum()).sum()) / (n + 1)


def verdict(share, p):
    if share >= .5 and p <= .05:
        return "a coda usually comes just before"
    return "a coda is not the usual last step" if share < .5 else "mixed"


def main():
    depth, codas = load(sys.argv[1], sys.argv[2])
    rows, rng = shared(depth), np.random.default_rng(20261222)
    joint = [r for r in rows if r[4]]
    if sys.argv[3:] == ["--plan"]:
        some = [((w := heard(codas, r[1])) >= r[2]) @ (w <= r[3]) for r in rows]
        yes = np.array([r[4] for r in rows])
        print(f"stays with both whales up: {len(rows)}, left together {yes.sum()}, apart {(~yes).sum()}")
        print("  left together, by date: " + ", ".join(f"{d} {sum(r[0] == d for r in joint)}" for d in PAIRS))
        print(f"  any coda during the stay: together {np.sum(np.array(some)[yes] > 0)} of {yes.sum()}, apart {np.sum(np.array(some)[~yes] > 0)} of {(~yes).sum()}")
        luck = np.array([chance(heard(codas, r[1]), r[2], r[3]) for r in joint])
        print(f"  a minute taken at random from the joint stays holds a coda in {luck.sum():.1f} of {len(joint)}")
        null = np.sort((rng.random((9999, len(joint))) < luck).sum(1))
        for true in (.3, .5, .6, .7, .8):
            k = rng.binomial(len(joint), true, 4000)
            p = np.array([(null >= v).mean() for v in k])
            ok = [verdict(v / len(joint), q) for v, q in zip(k, p)]
            print(f"  if {true:.0%} of joint departures have one: 'usually' in {np.mean([o.startswith('a coda usually') for o in ok]):.0%}, 'not the usual' in {np.mean(['not the usual' in o for o in ok]):.0%}")
        return
    hit, luck, up, down = score(joint, codas, rng=rng)
    print(f"a coda in the last {LAST:.0f} s before leaving together: {hit.sum()} of {len(joint)}, by luck {luck.sum():.1f}, as many p {up:.4f}, as few p {down:.4f}  -> {verdict(hit.mean(), up)}")
    print("  by date: " + ", ".join(f"{d} {hit[[r[0] == d for r in joint]].sum()} of {sum(r[0] == d for r in joint)}" for d in PAIRS))


if __name__ == "__main__":
    main()
