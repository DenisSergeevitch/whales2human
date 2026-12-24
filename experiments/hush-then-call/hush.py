"""Are listed codas missing just before a whale dives and present just after, on tags that did not suggest it?

hush.py clall.txt retag.csv --old S06   the rule for the departure and the same count on the five old dates
hush.py clall.txt retag.csv --plan      dives on the new tags and power; no coda is compared with a dive
hush.py clall.txt retag.csv             the score

Prints counts only. Needs numpy (and scipy for --old). Rules: plan.md
"""
import csv
import hashlib
import sys
from math import comb
from pathlib import Path

import numpy as np

CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
NEW = ["sw14_106a", "sw14_106b", "sw14_114b", "sw15_085a", "sw15_097a", "sw15_100a", "sw15_100b", "sw16_103a", "sw16_115b"]
OLD = ["sw14_119a", "sw14_119b", "sw15_061b", "sw15_078a", "sw15_078b", "sw15_090a", "sw15_090b", "sw15_091a", "sw15_091b"]
SILENT, ENOUGH, DEEP, SPEED, NEAR, FAR = 300.0, 200, 200.0, 1.4, 30.0, 150.0
SKIP = {"sw15_091a": (6432, 11.23)}            # seconds that the click file counts and the codas skip


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def load(clicks, table, tags):
    assert digest(clicks) == CLICKS and digest(table) == RETAG, "a different input file"
    t, codas = {k: [] for k in tags}, {k: [] for k in tags}
    with open(clicks) as f:
        next(f)
        for line in f:
            k = line.split()
            tag = k[2].strip('"')
            if tag in t and k[3] != "NA":
                t[tag].append((float(k[1]), float(k[3])))
    with open(table, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            for tag in tags:
                if r["Tag"] == "sw" + tag[5:]:
                    codas[tag].append((float(r["TsTo"]), float(r["Focal"] or 0) == 1))
    return {k: np.array(sorted(v)) for k, v in t.items()}, {k: np.array(sorted(v)) for k, v in codas.items()}


def dives(tag, v):
    """Estimated departures, own clock: first click after 5 min of silence, less its depth at 1.4 m/s."""
    t, z = v.T
    cut = np.flatnonzero(np.diff(t) > SILENT) + 1
    out = []
    for a, b in zip(cut, np.r_[cut[1:], len(t)]):
        if b - a >= ENOUGH and z[a:b].max() >= DEEP and z[a] > 30:
            at, length = SKIP.get(tag, (np.inf, 0))
            out.append(t[a] - (length if t[a] - length > at else 0) - z[a] / SPEED)
    return np.array(out)


def rows(clicks, codas, near=NEAR, far=FAR, shift=0.0, who=None):
    """Per dive within the hours with listed codas: tag, a coda in the two minutes before, in the two minutes after."""
    out = []
    for tag in clicks:
        c = codas[tag]
        w = c[:, 0] if who is None else c[c[:, 1] == who, 0]
        for d in dives(tag, clicks[tag]) + shift:
            if c[0, 0] - 600 <= d <= c[-1, 0] + 600:
                out.append((tag, bool(((w > d - far) & (w <= d - near)).any()), bool(((w > d + near) & (w <= d + far)).any())))
    return out


def test(r):
    """Dives with a coda only after, only before, and the chance of so many 'only after' if either is as likely."""
    after, before = sum(b and not a for _, a, b in r), sum(a and not b for _, a, b in r)
    n = after + before
    return after, before, sum(comb(n, k) for k in range(after, n + 1)) / 2 ** n


def show(r):
    after, before, p = test(r)
    print(f"{len(r)} dives, a coda in the 2 min before {sum(a for _, a, _ in r)}, in the 2 min after {sum(b for _, _, b in r)}; only after {after}, only before {before}, one-sided p {p:.4f}")
    return after, before, p


def by_date(r):
    return {d: (sum(b and not a for t, a, b in r if t[:8] == d), sum(a and not b for t, a, b in r if t[:8] == d), sum(t[:8] == d for t, _, _ in r)) for d in sorted({t[:8] for t, _, _ in r})}


def main():
    old = sys.argv[3:4] == ["--old"]
    clicks, codas = load(sys.argv[1], sys.argv[2], OLD if old else NEW)
    if old:
        from scipy.io import loadmat
        err = []
        for tag in OLD:
            m = loadmat(Path(sys.argv[4]) / f"{tag}prh10.mat", variable_names=["p", "fs"])
            up = np.flatnonzero(m["p"].ravel() < 10) / float(m["fs"].ravel()[0])
            for d in dives(tag, clicks[tag]):
                k = up[np.abs(up - d).argmin()]        # nearest moment above 10 m
                later = up[(up >= k)]
                g = np.flatnonzero(np.diff(later) > 60)
                err.append(d - (later[g[0]] if len(g) else later[-1]))
        err = np.array(err)
        print(f"departure from clicks against pressure, {len(err)} dives: median {np.median(err):+.0f} s, within 30 s {np.mean(np.abs(err) <= 30):.0%}, within 60 s {np.mean(np.abs(err) <= 60):.0%}")
        show(rows(clicks, codas))
        return
    if sys.argv[3:] == ["--plan"]:
        r = rows(clicks, codas)
        print(f"{len(r)} dives on {len({t for t, _, _ in r})} tags and {len({t[:8] for t, _, _ in r})} dates: " + ", ".join(f"{t[2:]} {sum(x[0] == t for x in r)}" for t in NEW))
        rng = np.random.default_rng(20261222)
        for b, a in ((.1, .5), (.1, .4), (.1, .3), (.2, .4)):
            hit = [test([("", x, y) for x, y in zip(rng.random(len(r)) < b, rng.random(len(r)) < a)])[2] <= .05 for _ in range(4000)]
            print(f"  if a coda comes before {b:.0%} and after {a:.0%} of dives: found in {np.mean(hit):.0%}")
        return
    r = rows(clicks, codas)
    after, before, p = show(r)
    d = by_date(r)
    more = sum(a > b for a, b, _ in d.values()), sum(b > a for a, b, _ in d.values())
    print("  by date, only after / only before / dives: " + ", ".join(f"{k} {a}/{b}/{n}" for k, (a, b, n) in d.items()))
    print(f"  dates leaning to after {more[0]}, to before {more[1]}  -> " + ("held" if p <= .05 and more[0] > more[1] else "not shown"))


if __name__ == "__main__":
    main()
