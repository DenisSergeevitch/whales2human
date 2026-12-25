"""Codas at the start of a descent against codas at the end of an ascent, both under water, where the tag can hear.

leaving.py S06 retag.csv --plan   dives, hours and power; no coda is compared with a dive
leaving.py S06 retag.csv          the score

Prints counts only. Needs numpy and scipy. Rules: plan.md
"""
import csv
import hashlib
import sys
from math import comb
from pathlib import Path

import numpy as np
from scipy.io import loadmat

RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
WET, DEEP, LAST, LONG = 5.0, 200.0, 120.0, 600.0            # the tag lists 92 to 96% of calls below 2 m (T-1487)


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def load(folder, table):
    """Per tag, on its own clock: depth, rate, codas as (start, made by the wearer)."""
    assert digest(table) == RETAG, "a different coda table"
    codas = {}
    with open(table, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            codas.setdefault(r["Tag"], []).append((float(r["TsTo"]), float(r["Focal"] or 0) == 1))
    out = {}
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        known, name = line.split()
        tag = name[4:13]
        if "sw" + tag[5:] in codas:
            f = Path(folder) / name[4:]
            assert digest(f) == known, name
            m = loadmat(f, variable_names=["p", "fs"])
            out[tag] = m["p"].ravel().astype(float), float(m["fs"].ravel()[0]), np.array(sorted(codas["sw" + tag[5:]]))
    return out


def dives(p, fs, wet=WET):
    """Whole dives below DEEP of ten minutes or more: last moment above `wet` before it, first moment above `wet` after it, seconds."""
    down = np.r_[False, p >= wet, False]
    a, b = np.flatnonzero(down[1:] & ~down[:-1]), np.flatnonzero(~down[1:] & down[:-1])
    return [(i / fs, j / fs) for i, j in zip(a, b) if i > 0 and j < len(p) and j - i >= LONG * fs and p[i:j].max() >= DEEP]


def rows(tags, last=LAST, wet=WET, who=None):
    """Per dive with both ends inside the hours with listed codas: tag, a coda in the first and in the last two minutes."""
    out = []
    for tag, (p, fs, c) in tags.items():
        w = c[:, 0] if who is None else c[c[:, 1] == who, 0]
        lo, hi = c[0, 0] - 600, c[-1, 0] + 600
        for a, b in dives(p, fs, wet):
            if a >= lo and b <= hi:
                out.append((tag, bool(((w > a) & (w <= a + last)).any()), bool(((w > b - last) & (w <= b)).any())))
    return out


def sign(k, n):
    """Two-sided sign test."""
    return min(1.0, 2 * sum(comb(n, i) for i in range(max(k, n - k), n + 1)) / 2 ** n)


def count(r):
    return sum(d and not u for _, d, u in r), sum(u and not d for _, d, u in r)


def verdict(down, up):
    p = sign(down, down + up)
    if p <= .05:
        return "tied to leaving" if down > up else "tied to coming up"
    return "no difference shown"


def main():
    tags = load(sys.argv[1], sys.argv[2])
    r = rows(tags)
    if sys.argv[3:] == ["--plan"]:
        print(f"{len(r)} dives on {len({t for t, _, _ in r})} tags, {len({t[:8] for t, _, _ in r})} dates: " + ", ".join(f"{t[2:]} {sum(x[0] == t for x in r)}" for t in tags))
        deep = [p[int(a * fs):int((a + LAST) * fs)].max() for t, (p, fs, _) in tags.items() for a, b in dives(p, fs)]
        rise = [p[int((b - LAST) * fs):int(b * fs)].max() for t, (p, fs, _) in tags.items() for a, b in dives(p, fs)]
        print(f"greatest depth within the two minutes, median: down {np.median(deep):.0f} m, up {np.median(rise):.0f} m")
        rng = np.random.default_rng(20261222)
        for a, b in ((.6, .6), (.6, .3), (.6, .2), (.6, .1)):
            hit = [verdict(*count([("", x, y) for x, y in zip(rng.random(len(r)) < a, rng.random(len(r)) < b)])) == "tied to leaving" for _ in range(4000)]
            print(f"  a coda on the way down in {a:.0%} and on the way up in {b:.0%} of dives: 'tied to leaving' in {np.mean(hit):.0%}")
        return
    d, u = count(r)
    print(f"{len(r)} dives: a coda in the first two minutes under water {sum(x[1] for x in r)}, in the last two {sum(x[2] for x in r)}; only first {d}, only last {u}, two-sided p {sign(d, d + u):.4f}  -> {verdict(d, u)}")
    print("  by date, only first / only last / dives: " + ", ".join(f"{k} {'/'.join(map(str, count([x for x in r if x[0][:8] == k])))}/{sum(x[0][:8] == k for x in r)}" for k in sorted({x[0][:8] for x in r})))


if __name__ == "__main__":
    main()
