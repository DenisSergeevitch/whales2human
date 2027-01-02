"""Recount all original joins after the review, independent of audit.py."""
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from math import log, lcm, isfinite
import csv

import numpy as np

HERE = Path(__file__).resolve().parent
RECORDERS = ("AMAR384", "AMAR705")


def tables():
    out = {}
    for s in (HERE / "inputs.sha256").read_text().splitlines():
        pin, name = s.split()
        raw = (HERE.parent / name).read_bytes()
        if sha256(raw).hexdigest() != pin:
            raise ValueError(name)
        if "minutes" in name or "size-escarpment" in name:
            continue
        kind = "scan" if "whales" in name else name.split("/")[-1].split(".")[0]
        t = out.setdefault(kind, {})
        for a in csv.DictReader(raw.decode().splitlines()):
            file = a["recording"].split(".flac")[0]
            if file.split(".")[0] in RECORDERS:
                key = file, int(a["whale"])
                assert key not in t
                t[key] = a
    return out


def finite(s):
    return s and isfinite(float(s))


def bearings(table):
    f = defaultdict(dict)
    for (file, i), row in table.items():
        if finite(row["bearing"]):
            x = Decimal(row["bearing"]) * 100
            assert x == int(x)
            f[file][i] = int(x)
    return f


def calibrate(a, b):
    # Assign all integer turns within five degrees of each scan minus far difference.
    # Each file contributes the same total weight to its Cartesian product.
    choices = {}
    for rec in RECORDERS:
        files = sorted(n for n in set(a) & set(b) if n.startswith(rec))
        size = {n: len(a[n]) * len(b[n]) for n in files}
        scale = lcm(*set(size.values()))
        total = Counter()
        daily = defaultdict(Counter)
        for n in files:
            vote = daily[n[8:16]]
            for x in a[n].values():
                for y in b[n].values():
                    for sign in (1, -1):
                        delta = y - sign*x
                        lo = (delta - 500 + 99) // 100
                        hi = (delta + 500) // 100
                        for t in range(lo, hi+1):
                            turn = sign, (t+180) % 360 - 180
                            vote[turn] += scale // size[n]
        for vote in daily.values():
            total.update(vote)
        def best(vote):
            return min(vote, key=lambda k: (-vote[k], -k[0], k[1]))
        keep = best(total)
        held = {d: best(total-v) for d, v in daily.items()}
        print(rec, "all", keep, "omitting date", sorted(Counter(held.values()).items()))
        for n in files:
            choices[n] = (keep, held[n[8:16]])
    return choices


def corr(x):
    return np.corrcoef(np.array(x).T)[0, 1]


def partition(obs, n):
    groups = defaultdict(list)
    for k, v in obs.items():
        groups[k[0][:n]].append(v)
    a = np.array(list(obs.values()))
    b = a-a.mean(axis=0)
    norm = np.linalg.norm(b[:, 0])*np.linalg.norm(b[:, 1])
    daily = defaultdict(list)
    between = 0.
    for name, g in groups.items():
        mu = np.mean(g, axis=0)
        between += len(g)*np.prod(mu-a.mean(axis=0))
        if n == 16 or len(g) > 1:
            daily[name[8:16]].extend(np.asarray(g)-mu)
    days = [np.array(daily[k]) for k in sorted(daily)]
    residual = np.vstack(days)
    assert abs(between+residual[:, 0]@residual[:, 1]-b[:, 0]@b[:, 1]) < 1e-7
    stats = np.array([(d.T@d)[[0, 0, 1], [0, 1, 1]] for d in days])
    picks = np.random.default_rng(0).integers(len(days), size=(2000, len(days)))
    xx, xy, yy = stats[picks].sum(axis=1).T
    lo, hi = np.percentile(xy/np.sqrt(xx*yy), [2.5, 97.5])
    print("prefix", n, "groups", len(groups), "days", len(days),
          "expected pooled %.6f residual %.6f (%.6f %.6f)" %
          (between/norm, corr(residual), lo, hi))


def report(tag, rows):
    a = np.array(rows)
    print(tag, len(a), "over 10, over 45, pace within factor 1.05",
          *(f"{v:.3f}%" for v in a.mean(axis=0)*100))


def paired(days, same, other):
    # Equal weight per original bearing track. Keep each day's rows together.
    difference = 100*(np.asarray(same, float) - np.asarray(other))
    groups = sorted(set(days))
    a = np.array([difference[np.asarray(days) == day].sum(axis=0) for day in groups])
    b = np.array([days.count(day) for day in groups])
    m = len(groups)
    ids = np.random.default_rng(0).integers(m, size=(2000, m))
    vals = a[ids].sum(axis=1) / b[ids].sum(axis=1)[:, None]
    lo, hi = np.percentile(vals, [2.5, 97.5], axis=0)
    print("same minus other, percentage points", m, "dates",
          *(f"{t:+.3f} ({u:+.3f}, {v:+.3f})" for t, u, v in zip(difference.mean(axis=0), lo, hi)))


def run():
    t = tables()
    far, scan = t["pace-development"], t["scan"]
    spacing = {k: log(float(r["spacing"])) for k, r in t["length-development"].items()
               if r["clear"] == "1" and finite(r["spacing"]) and float(r["spacing"]) > 0}
    depth = {k: r for k, r in t["pace-ranged-2018-2020"].items() if finite(r["depth"])}
    obs = {k: (spacing[k], float(depth[k]["depth"])) for k in sorted(spacing.keys() & depth.keys())}
    assert len(obs) == 595
    print("original pooled %.6f" % corr(list(obs.values())))
    partition(obs, 16)
    partition(obs, 100)
    a, b = bearings(far), bearings(scan)
    rotations = calibrate(a, b)
    for mode in (0, 1):
        print("all dates" if mode == 0 else "omitting date")
        def angle(n, i, j):
            sign, turn = rotations[n][mode]
            return abs((b[n][j]-sign*a[n][i]-turn*100+18000) % 36000 - 18000)
        def measure(n, i, j):
            delta = angle(n, i, j)
            x, y = Decimal(far[n, i]["pace"]), Decimal(depth[n, j]["pace"])
            assert min(x, y) > 0
            return (delta > 1000, delta > 4500, 20*max(x, y) <= 21*min(x, y))
        allrows = [measure(n, i, i) for n, i in obs]
        report("same", allrows)
        print("same counts", *np.sum(allrows, axis=0))
        for name, pred in (("near", lambda d: d <= 600), ("far", lambda d: d > 1000)):
            group = [(n, i) for n, i in obs if pred(angle(n, i, i))]
            count = sum(measure(n, i, i)[2] for n, i in group)
            print(name, count, len(group), "r %.6f" % corr([obs[k] for k in group]))
        for source, roster in (("all depth", depth), ("fixed roster", obs)):
            print(source)
            pairs, same, other, days = [], [], [], []
            for n, i in obs:
                v = [measure(n, i, j) for j in b[n] if i != j and (n, j) in roster]
                if v:
                    days.append(n[8:16])
                    pairs.extend(v)
                    same.append(measure(n, i, i))
                    other.append(np.mean(v, axis=0))
            report("other edges", pairs)
            report("same on common tracks", same)
            report("other on common tracks", other)
            paired(days, same, other)


if __name__ == "__main__":
    run()
