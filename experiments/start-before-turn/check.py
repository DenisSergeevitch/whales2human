import csv
import hashlib
import itertools
import math
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy.io import loadmat

DEV = dict(zip("106a 114b 119b 061b 078a 085a 090b".split(),
               (30655, 23390, 31620, 26830, 35600, 34260, 32485)))
LATER = "097a 100b 103a 115b 134a".split()
S = 10**16


def units(v):
    x = Decimal(v or "0") * S
    assert x == int(x)
    return int(x)


def verify(path, pin):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == pin
    return path


def extract(root):
    source = verify(root/"retag.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    with source.open() as f:
        rows = {i: r for i, r in enumerate(csv.DictReader(f), 2)}
    tags = list(DEV) + LATER
    tag = {i: r["Tag"][2:] for i, r in rows.items() if r["Tag"][2:5] in {a[:3] for a in tags}}
    b = {i for i in tag if int(rows[i]["Whale"]) == 1}
    assert b == {i for i in tag if float(rows[i]["Focal"]) == 1}
    times = {i: units(rows[i]["TsTo"]) for i in tag}
    gaps = {i: [units(rows[i][f"ICI{j}"]) for j in range(1, 41)] for i in tag}
    bad = set()
    for i, j in itertools.combinations(b, 2):
        if tag[i] == tag[j] or tag[i][:3] != tag[j][:3]:
            continue
        if rows[i]["nClicks"] == rows[j]["nClicks"]:
            n = int(rows[i]["nClicks"]) - 1
            if all(abs(a-z) <= S//500 for a, z in zip(gaps[i][:n], gaps[j])):
                bad.update((i, j))
    manifest = Path(__file__).resolve().parents[1]/"translator"/"sensors.sha256"
    for a in tags:
        (sha, name), = (s.split() for s in manifest.read_text().splitlines() if a+"prh" in s)
        m = loadmat(verify(root/name, sha), variable_names=["head", "pitch", "roll", "p", "fs"])
        fs2 = int(2*m["fs"].item())
        p, h, r, d = [m[k].ravel().astype(float) for k in ("pitch", "head", "roll", "p")]
        end = (DEV[a]-30)*fs2//2 if a in DEV else len(p)
        order = sorted((i for i in tag if tag[i] == a), key=lambda i: (times[i], i))
        who, = {rows[i]["IDN"] for i in order if i in b}
        stream = []
        for i in order:
            t = times[i]
            stream.append((t, i))
            for g in gaps[i]:
                if not g:
                    break
                t += g
                stream.append((t, i))
        stream.sort()
        ready = 0
        for i in order:
            t = times[i]
            u = t + S//2
            if i in b or t < ready:
                continue
            left = bisect_left(stream, (u-S, 0))
            right = bisect_right(stream, (u, len(rows)+2))
            prefix = stream[left:right]
            assert prefix == [(v, j) for v, j in stream[:right] if v >= u-S]
            if len(prefix) < 2 or {j for v, j in prefix} != {i}:
                continue
            start_ix, ix = (u-14*S)*fs2//(2*S), u*fs2//(2*S)
            if start_ix < 0 or ix >= end or any(
                    not np.isfinite(z[start_ix:ix+1]).all() for z in (d, p, h, r)):
                continue
            ready = u + 4*S
            rec = [j for j in order if rows[j]["REC"] == rows[i]["REC"]]
            for run, shift, delta in (("primary", 0, 0), ("before", -6, 0),
                                      ("minus", 0, -2), ("plus", 0, 2)):
                v = u + shift*S
                j = next((k for k in rec if k in b and v < times[k] <= v+4*S), 0)
                if j in bad:
                    continue

                def tick(z):
                    return (v+(z+delta)*(S//10))*fs2//(2*S)

                def arc(lo, hi):
                    l, k = tick(lo), tick(hi)
                    q = math.sin((p[l]-p[k])/2)**2
                    q += math.cos(p[l])*math.cos(p[k])*math.sin((h[l]-h[k])/2)**2
                    return math.degrees(2*math.asin(math.sqrt(q)))

                assert tick(40) < end
                cross = next((k for k in range(1, 41) if arc(0, k) >= 10), None)
                lag = times[j]-v if j else None
                if j and cross and 10*lag == S*cross:
                    continue
                y = int(bool(j) and (not cross or 10*lag < S*cross))
                k = tick(0)
                x = [d[k], p[k], math.sin(r[k]), math.cos(r[k]), d[k]-d[tick(-20)], d[k]-d[tick(-80)]]
                x.extend(arc(w, w+10) for w in (-40, -30, -20, -10))
                for own in (True, False):
                    ages = [(t+shift*S-times[l])/S for l in order if (l in b) == own and l not in bad
                            and t+(shift-10)*S <= times[l] < t+shift*S]
                    x.extend((len(ages), min(ages, default=10)))
                x.append(gaps[i][0]/S)
                yield (run, i), (a, who, x, len(prefix), j, lag/S if j else math.inf,
                                  cross/10 if cross else math.inf, y, arc(-10, 0),
                                  int(any(times[l] >= v+4*S for l in rec)))


def check(root, path):
    with path.open() as f:
        lines = list(csv.DictReader(f))
    saved = {(r["run"], int(r["row"])): r for r in lines}
    data = dict(extract(root))
    assert len(lines) == len(saved) and data.keys() == saved.keys()
    for key, (tag, who, x, n, j, delay, turn, y, prior, covered) in data.items():
        row = saved[key]
        assert row["tag"] == tag
        assert [int(row[k]) for k in ("clicks", "brow", "y", "covered")] == [n, j, y, covered]
        assert delay == float(row["delay"]) and turn == float(row["turn"])
        assert abs(prior-float(row["prior"])) < 1e-8
        pool = sorted((k, v) for k, v in data.items() if k[0] == key[0] and v[0] in DEV and v[1] != who)
        train = np.array([v[2] for k, v in pool])
        var = train.var(0)
        costs = (train-x)**2 / np.where(var > 0, var, np.inf)
        for label, width in (("H", 12), ("C", 15)):
            nearest = np.argsort(costs[:, :width].sum(1), kind="stable")[:30]
            p = (1 + sum(pool[z][1][7] for z in nearest))/32
            assert p == float(row[label]), (key, label)
        q = sum(pool[z][1][3] >= 4 for z in nearest)/30
        f = p + (n >= 4)*p*(1-p)/2 - q*p*(1-p)/2
        assert abs(f-float(row["F"])) < 1e-12
        assert int(row["miss"]) == ((f >= .5) != y)
        assert abs((p-y)**2 - (f-y)**2 - float(row["gain"])) < 1e-12
    print("verified", len(data))
    for dates in (DEV, LATER):
        groups = [[i for run, i in data if run == "primary" and data[run, i][0] == t] for t in dates]
        ids = sum(groups, [])
        base = [data["primary", i] for i in ids]
        print("outcomes (start, turn, start first)", Counter((bool(a[4]), a[6] <= 4, a[7]) for a in base))
        main = {i: saved["primary", i] for i in ids}
        print("misses H C F", [sum((float(r[k]) >= .5) != int(r["y"])
                                    for r in main.values()) for k in ("H", "C", "F")])
        print("switches", sum((float(r["C"]) >= .5) != (float(r["F"]) >= .5)
                              for r in main.values()))
        for label in ("original", "any start", "exclude quick", "exclude tags"):
            per_date = []
            total = 0
            for group in groups:
                gains = []
                for i in group:
                    r = main[i]
                    if label == "exclude quick" and float(r["delay"]) <= .2:
                        continue
                    if label == "exclude tags" and r["tag"] in {"090b", "114b", "119b", "134a"}:
                        continue
                    hit = int(r["brow"]) > 0 if label == "any start" else int(r["y"])
                    gains.append((float(r["C"])-hit)**2 - (float(r["F"])-hit)**2)
                if gains:
                    per_date.append(np.mean(gains))
                    total += len(gains)
            print(label, total, len(per_date), np.mean(per_date))
        for run in ("minus", "plus"):
            print(run, "turn times and labels changed", *(sum(
                data[run, i][k] != data["primary", i][k] for i in ids) for k in (6, 7)))
        parts = []
        for group in groups:
            both = [i for i in group if max(data["primary", i][5:7]) <= 4]
            if not both:
                continue
            pos = sum(data["primary", i][7] for i in both)
            p, f, y = np.array([[float(saved["primary", i][k]) for i in both] for k in ("C", "F", "y")])
            gain = np.mean((p-y)**2 - (f-y)**2)
            print("both", data["primary", both[0]][0], pos, len(both), gain)
            parts.append((gain, np.mean(p*p-f*f), 2*(f-p)/len(p), pos))
        observed = np.mean([g for g, _, _, _ in parts])
        expected = np.mean([z + w.mean()*n for _, z, w, n in parts])
        size = math.prod(math.comb(len(w), n) for _, _, w, n in parts)
        if size <= 1000000:
            pools = [[z + sum(c) for c in itertools.combinations(w, n)] for _, z, w, n in parts]
            gains = np.mean(list(itertools.product(*pools)), axis=1)
        else:
            rng = np.random.default_rng(1332)
            gains = [observed] + [np.mean([z + rng.choice(w, n, replace=False).sum()
                                           for _, z, w, n in parts]) for _ in range(99999)]
        print("order", observed, expected, size, np.mean(np.asarray(gains) >= observed-1e-12))


if __name__ == "__main__":
    check(Path(sys.argv[1]), Path(sys.argv[2]))
