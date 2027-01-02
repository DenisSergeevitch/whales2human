"""Next-minute buzz occurrence. Run at repository root on S340A only."""
import csv
import math
import runpy
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

DEPTH = "Dive depth [m]"
VAR = "Dive v vert var [m/s]"
COUNT = "Dive no buzzes [#]"
MINUTE = timedelta(minutes=1)
read_release = runpy.run_path("experiments/paired-records/audit.py")["read_release"]


def require(ok):
    if not ok:
        raise ValueError("Check release, window selection or fit")


def sample(path):
    events = read_release(path)
    require(len(events) == len({v["id"] for v in events.values()}) == 12)
    out = {}
    totals = Counter()
    for event in sorted(events.values(), key=lambda e: e["id"]):
        counts = defaultdict(Counter)
        minutes = []
        for r in event["data"]:
            dive, width = int(r["Dive no"]), int(r["DDU [s]"])
            counts[dive][width] += 1
            if width == 60:
                minutes.append((datetime.fromisoformat(r["Date/Time"]), dive, r))
        times = Counter(t for t, _, _ in minutes)
        index = {t: i for i, (t, _, _) in enumerate(minutes)}
        starts = {}
        ordered = {}
        full = {d: max(w*n for w, n in c.items()) < min(w*(n+1) for w, n in c.items())
                for d, c in counts.items()}
        for t, d, _ in sorted(minutes, key=lambda item: item[0]):
            if d not in starts:
                starts[d] = t
            prev = t-MINUTE
            ordered[t] = times[t] == 1 and (t == starts[d] or (
                ordered.get(prev, False) and minutes[index[prev]][1] == d
                and index[prev] + 1 == index[t]))
        totals["minutes"] += len(minutes)
        for t, d, b in minutes:
            if any(times[z] != 1 for z in (t-MINUTE, t, t+MINUTE)):
                totals["gap_edge_duplicate"] += 1
                continue
            _, da, a = minutes[index[t-MINUTE]]
            _, dc, c = minutes[index[t+MINUTE]]
            if not da == d == dc:
                totals["dive_change"] += 1
                continue
            da, db = [float(r[DEPTH] or "nan") for r in (a, b)]
            v = float(b[VAR] or "nan")
            na, nb, nc = buzz = [float(r[COUNT] or "nan") for r in (a, b, c)]
            if (not all(map(math.isfinite, (da, db, v))) or v < 0
                    or any(not n.is_integer() or n < 0 for n in buzz)):
                totals["invalid"] += 1
                continue
            age = (t-starts[d]) / MINUTE
            x = (db, db-da, abs(db-da), math.log1p(na), math.log1p(nb),
                 math.log1p(age), math.log1p(v))
            key = event["id"], t
            out[key] = x, int(nc > 0), c["Dive phase"], ordered[t+MINUTE], full[d]
            totals["eligible"] += 1
    print(" ".join(f"{name}={totals[name]}" for name in
                   ("minutes", "gap_edge_duplicate", "dive_change", "invalid", "eligible")))
    return out


def rescan(path, out):
    # Read a second time by local dive. Test duration by integer division.
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if line.strip() == "*/":
                break
        rows = defaultdict(list)
        widths = defaultdict(Counter)
        positions = Counter()
        seen = Counter()
        for r in csv.DictReader(stream, delimiter="\t"):
            tag = int(r["Spec ID"])
            key = tag, r["Dive no"]
            w = int(r["DDU [s]"])
            widths[key][w] += 1
            if w == 60:
                t = datetime.fromisoformat(r["Date/Time"])
                positions[tag] += 1
                seen[tag, t] += 1
                rows[key].append((t, positions[tag], r))
    found = {}
    for key, items in rows.items():
        tag, _ = key
        ns = widths[key]
        fits = any(all(s//w == n for w, n in ns.items())
                   for s in range(ns[60]*60, ns[60]*60+60))
        items.sort()
        t0, i0, _ = items[0]
        ordered = True
        for i, (t, pos, c) in enumerate(items):
            ordered &= t == t0+i*MINUTE and pos == i0+i and seen[tag, t] == 1
            if i < 2:
                continue
            p, _, a = items[i-2]
            q, _, b = items[i-1]
            if q-p != MINUTE or t-q != MINUTE or any(seen[tag, z] != 1 for z in (p,q,t)):
                continue
            if not all(math.isfinite(float(r[DEPTH] or "nan")) for r in (a,b)):
                continue
            if not 0 <= float(b[VAR] or "nan") < math.inf:
                continue
            if not all(r[COUNT].isdigit() for r in (a,b,c)):
                continue
            found[tag, q] = int(int(c[COUNT]) > 0), c["Dive phase"], ordered, fits
    require(found == {k: v[1:] for k, v in out.items()})


def fit(x, y, tags, train):
    # All preprocessing uses only training rows. Standardize with equal tag mass.
    z, target = x[train], y[train]
    weights = equal(tags[train])
    mu = weights @ z
    sd = np.sqrt(weights @ ((z-mu)**2))
    use = np.ptp(z, axis=0) > 0
    design = np.column_stack((np.ones(len(y)), ((x-mu)[:, use]/sd[use])))
    z = design[train]
    penalty = np.eye(z.shape[1])*0.02
    penalty[0, 0] = 0

    def sigmoid(v):
        return 1/(1+np.exp(-v))

    beta = np.zeros(z.shape[1])
    for _ in range(60):
        p = sigmoid(z @ beta)
        g = z.T @ (weights*(p-target)) + penalty @ beta
        if np.max(abs(g)) < 1e-12:
            break
        h = z.T @ ((weights*p*(1-p))[:, None]*z) + penalty
        beta -= np.linalg.solve(h, g)
    else:
        raise ValueError("Newton fit failed")
    pred = sigmoid(design[~train] @ beta)

    # Independent fixed-step descent. Logistic curvature is bounded by 1/4.
    step = 1/np.linalg.eigvalsh(z.T @ (weights[:, None]*z)/4 + penalty)[-1]
    alt = np.zeros_like(beta)
    for _ in range(4000):
        prob = np.exp(-np.logaddexp(0, -z @ alt))
        grad = (weights*(prob-target)) @ z
        grad[1:] += 0.02*alt[1:]
        if np.max(abs(grad)) < 1e-10:
            break
        alt -= step*grad
    else:
        raise ValueError("Fixed-step fit failed")
    require(np.max(abs(pred-sigmoid(design[~train] @ alt))) <= 1e-6)
    return pred


def equal(tags):
    ids, back, counts = np.unique(tags, return_inverse=True, return_counts=True)
    return 1/(len(ids)*counts[back])


def forecast(tags, x, y, phase):
    pred = np.empty((len(y), 4))
    for held in np.unique(tags):
        train = tags != held
        levels = np.unique(phase[train])
        flags = (phase[:, None] == levels)
        for k, features in enumerate((x[:, :-1], x)):
            pred[~train, k] = fit(features, y, tags, train)
            pred[~train, k+2] = fit(np.column_stack((features, flags)), y, tags, train)
    return pred


def metrics(title, tags, y, predictions):
    print()
    print(title, "tags", len(set(tags)), "rows", len(y), "positives", y.sum())
    if len(y) == 0:
        return None
    loss = (y[:, None]-predictions)**2
    wins = 0
    print("tag rows positives base added gain")
    for tag in sorted(set(tags)):
        take = tags == tag
        base, add = loss[take].mean(axis=0)
        wins += int(base > add)
        print(tag, take.sum(), y[take].sum(), f"{base:.8f} {add:.8f} {base-add:+.8f}")
    w = equal(tags)
    base, add = w @ loss
    print(f"Brier {base:.8f} {add:.8f} gain {base-add:+.8f} wins {wins}")
    gaps = []
    for name, p in zip(("base", "added"), predictions.T):
        print(name, "bin rows weight forecast observed")
        ix = np.searchsorted([.2, .4, .6, .8], p, side="right")
        gap = 0
        for j in range(5):
            keep = ix == j
            mass = w[keep].sum()
            if not mass:
                print(j, 0, "0 - -")
                continue
            fp, obs = w[keep] @ p[keep], w[keep] @ y[keep]
            gap += abs(fp-obs)
            print(j, keep.sum(), f"{mass:.7f} {fp/mass:.7f} {obs/mass:.7f}")
        gaps.append(gap)
    print(f"calibration gaps {gaps[0]:.8f} {gaps[1]:.8f} change {gaps[1]-gaps[0]:+.8f}")
    return base-add, wins, gaps[1]-gaps[0]


def main(path):
    data = sample(path)
    rescan(path, data)
    tags = np.array([k[0] for k in data])
    require(len(set(tags)) == 12)
    x, y, phase, order, full = map(np.asarray, zip(*data.values()))
    pred = forecast(tags, x, y, phase)
    gain, wins, change = metrics("primary", tags, y, pred[:, :2])
    metrics("future phase", tags, y, pred[:, 2:])
    robust = True
    for name, use in (("ordered prefix", order), ("ordered and full", order & full)):
        answer = metrics(name, tags[use], y[use], pred[use, :2])
        if len(set(tags[use])) < 6:
            print("Insufficient coverage")
            return
        robust &= answer[0] > 0
    print("Passes advance rule", bool(gain > 0 and wins >= 7 and change <= .01 and robust))
    print("Separate scan verified. Newton and fixed-step probabilities agree within 1e-6.")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
