"""Independent T-800 recount. Read the raw inputs and both --details transcripts."""
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations
from math import atan2, degrees, log1p
from pathlib import Path
from statistics import median
from types import SimpleNamespace

import numpy as np
from scipy.io import loadmat

DAYS = ["106a", "114b", "119a", "061b", "078a", "085a", "090a"]
LIMIT_DATES = {tag[:3] for tag in DAYS}
LIMIT = dict(zip(DAYS, [30625, 23360, 33440, 26800, 35570, 34230, None]))
EPS = Decimal(".002")


def catalog(root):
    groups = defaultdict(dict)
    with (root / "retagged/codas.csv").open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if r["Tag"][2:5] not in LIMIT_DATES:
                continue
            n = int(r["nClicks"])
            t = [Decimal(r["TsTo"])]
            g = [Decimal(r[f"ICI{k}"] or 0) for k in range(1, min(n, 41))]
            for v in g:
                if v <= 0:
                    break
                t.append(t[-1] + v)
            pulse = [Decimal(r[f"IPI{k}"] or 0) for k in (1, 2, 3)]
            groups[r["Tag"][2:5]][i] = SimpleNamespace(
                i=i, t=t, start=t[0], gaps=g, n=n, ipi=pulse, rec=r["REC"], tag=r["Tag"][2:],
                role=int(r["Whale"]), focal=r["Focal"] == "1.0", who=int(r["IDN"] or 0))
    return groups


def credit(day):
    """First veto double focal credits. Then look for possible other wearers."""
    def match(u, v):
        return (u.tag != v.tag and u.n == v.n
                and all(abs(a-b) < EPS for a, b in zip(u.gaps, v.gaps)))

    focal = [r for r in day.values() if r.focal]
    disputed = {q.i for u, v in combinations(focal, 2) if match(u, v) for q in (u, v)}
    candidates = defaultdict(list)
    for r in day.values():
        if r.focal or len(r.t) != r.n or r.n < 4:
            continue
        for u in focal:
            if u.i not in disputed and len(u.t) == u.n and match(r, u):
                candidates[r.i].append(u)
    counts = Counter((day[i].tag, u.i) for i in candidates for u in candidates[i])
    linked = {i: u for i, choices in candidates.items() if len(choices) == 1
              for u in choices if counts[day[i].tag, u.i] == 1}
    return disputed, linked


def pair(a, c, links):
    if a.i not in links or c.i not in links:
        return 0
    x, y = links[a.i], links[c.i]
    if x.tag != y.tag or x.who != y.who or x.who in (0, 9999):
        return 0
    if abs((x.start-y.start) - (a.start-c.start)) > Decimal(".05"):
        return 1
    return 2 + int(all(abs(median(u.ipi)-median(v.ipi)) <= Decimal(".10")
                       and 1 <= median(u.ipi) <= 7 and 1 <= median(v.ipi) <= 7
                       for u, v in ((a, x), (c, y))))


def clean(q, records, issue):
    for r in records:
        if q.i == r.i or r.start > issue:
            continue
        if any(abs(x-y) <= EPS for x in q.t[:4] for y in r.t if y <= issue):
            return False
        if (len(r.t) >= 4 and r.t[3] <= issue and abs(q.start-r.start) <= 1
                and all(abs(q.gaps[k]-r.gaps[k]) <= EPS for k in range(3))):
            return False
    return True

def recount(root, tag, day):
    records = [q for q in day.values() if q.tag == tag]
    veto, links = credit(day)
    src = next((root / "S06").glob(f"sw??_{tag}prh10.mat"))
    mat = loadmat(src, squeeze_me=True, variable_names=["head", "pitch", "p"])
    stop = LIMIT[tag] * 10 if LIMIT[tag] else None
    h, p, z = (mat[k][:stop] for k in ("head", "pitch", "p"))
    axis = np.c_[np.cos(p)*np.cos(h), np.cos(p)*np.sin(h), np.sin(p)]

    def angle(u, v):
        deg = degrees(atan2(np.linalg.norm(np.cross(axis[u], axis[v])), axis[u] @ axis[v]))
        return log1p(deg)

    for c in sorted(records, key=lambda r: r.start):
        if c.focal:
            continue
        past = [r for r in records if 0 < c.start-r.start <= 30]
        same = [r for r in past if r.rec == c.rec]
        u = [q for q in same if q.role == c.role and c.start-q.start <= 15]
        v = [q for q in same if q.focal]
        if not u or not v:
            continue
        a, b = (max(g, key=lambda r: r.start) for g in (u, v))
        trio = (a, b, c)
        if b.i in veto or any(len(q.t) < 4 or sum(r.start == q.start for r in records) > 1
                              for q in trio):
            continue
        f, s, _ = sorted(trio, key=lambda r: r.start)
        if min(s.start-f.t[3], c.start-s.t[3]) < Decimal(".2"):
            continue
        i = int((10*c.t[3] + Decimal(".2")).to_integral_value(rounding="ROUND_CEILING"))
        j = int((10*c.start).to_integral_value(rounding="ROUND_CEILING")) - 1
        first = 2*j-i-150
        if first < 0 or i+50 >= len(z) or not np.isfinite(
                np.c_[axis[first:i+51], z[first:i+51]]).all():
            continue
        if not all(clean(r, records, Decimal(i)/10) for r in trio):
            continue
        # For three proportions, total variation also equals the largest absolute change.
        tempo = [q.t[3]-q.start for q in trio]
        x, y, w = [np.array([float(g/d) for g in q.gaps[:3]]) for q, d in zip(trio, tempo)]
        change = max(abs(x-w))
        sign = 1 if f.i == a.i else -1
        history = [angle(i-10, i), angle(i-50, i), angle(j-50, j), angle(j-100, j-50),
                   angle(j, i), z[i], p[i], (z[i]-z[i-50])/5]
        nf = sum(r.focal for r in past)
        features = [*history, nf, len(past)-nf, c.start-a.start, c.start-b.start,
                    *tempo, *x, *y, *w, sign, change, max(abs(y-w))]
        yield SimpleNamespace(key=(tag, a.i, b.i, c.i, i), tag=tag, sign=sign, d=change,
                              x=features, y=angle(i, i+50), link=pair(a, c, links))

def forecast(rows, tag):
    train = [r for r in rows if r.tag in DAYS[:5] and r.tag != tag
             and {r.tag, tag} != {"078a", "085a"}]
    test = [r for r in rows if r.tag == tag]
    n = len(train)
    counts = Counter(q.tag for q in train)
    weights = np.array([1/counts[q.tag] for q in train]) / len(counts)
    center = weights @ [q.d for q in train]
    x = np.array([q.x + [q.sign*(q.d-center)] for q in train+test], dtype=float)
    x -= np.average(x[:n], axis=0, weights=weights)
    sd = np.sqrt(np.average(x[:n]**2, axis=0, weights=weights))
    x[:, sd < 1e-10] = 0
    x[:, sd >= 1e-10] /= sd[sd >= 1e-10]
    y = np.array([q.y for q in train+test])

    def predict(features):
        design = np.c_[np.ones(len(features)), features]
        penalty = np.sqrt(.1)*np.eye(design.shape[1])[1:]
        a = np.vstack([design[:n] * np.sqrt(weights[:, None]), penalty])
        b = np.r_[y[:n]*np.sqrt(weights), np.zeros(len(penalty))]
        return design[n:] @ np.linalg.lstsq(a, b, rcond=None)[0]

    return test, np.c_[y[n:], predict(x[:, :-1]), predict(x)]


def transcript(path):
    data = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.startswith("trial ") or line.startswith("trial tag"):
            continue
        s = line.split()
        key = (s[1], *map(int, s[3:6]), int(s[8]))
        if key in data:
            raise ValueError(f"Duplicate {key}")
        data[key] = [float(s[11]), *map(float, s[13:18])]
    return data


def check(rows, targets, path):
    observed = transcript(path)
    errors = defaultdict(list)
    degree_errors = []
    worst = 0
    outside = np.zeros(2, int)
    reduced = [q for q in rows if q.tag != "061b"]
    for tag in targets:
        test, scores = forecast(rows, tag)
        forecasts = scores[:, 1:]
        squared = (forecasts - scores[:, :1])**2
        for q, values, loss in zip(test, scores, squared):
            expected = observed.pop(q.key)
            delta = abs(np.r_[q.d, values, loss] - expected)
            if not np.isfinite(delta).all():
                raise ValueError(f"Nonfinite value at {q.key}")
            worst = max(worst, max(delta))
            if q.link == 3:
                print("possible pair", q.key, "ABA" if q.sign == 1 else "BAA")
        clipped = np.clip(forecasts, 0, log1p(180))
        degree_errors.append(abs(np.expm1(clipped) - np.expm1(scores[:, :1])).mean(axis=0))
        outside += (forecasts != clipped).sum(axis=0)
        errors["raw"].append(squared.mean(axis=0))
        for name, sign in (("ABA", 1), ("BAA", -1)):
            subset = squared[[q.sign == sign for q in test]]
            errors[name].append(subset.mean(axis=0))
        errors["clipped"].append(((clipped - scores[:, :1])**2).mean(axis=0))
        if tag != "061b":
            _, sub = forecast(reduced, tag)
            errors["without 061b"].append(((sub[:, 1:] - sub[:, :1])**2).mean(axis=0))
    if observed or not np.isfinite(worst) or worst > 1e-7:
        raise ValueError(f"Mismatch, {len(observed)} extra, largest difference {worst}")
    print(targets, "max difference", f"{worst:.3g}", "out of range", outside)
    print("clipped MAE in degrees", np.round(np.mean(degree_errors, axis=0), 5))
    for name, values in errors.items():
        a, b = np.mean(values, axis=0)
        print(f"{name} {a:.7f}/{b:.7f} gain={100*(a-b)/a:+.3f}%")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "early", "later"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    catalog_by_day = catalog(args.root)
    trials = [r for t in DAYS for r in recount(args.root, t, catalog_by_day[t[:3]])]
    print("cases", len(trials), "linked / offset / pulse",
          *[sum(r.link >= k for r in trials) for k in (1, 2, 3)])
    check(trials, DAYS[:5], args.early)
    check(trials, DAYS[5:], args.later)
