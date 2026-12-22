"""Recount from source with fractions, explicit quaternions and least squares."""
import argparse
import csv
import hashlib
from bisect import bisect_left
from collections import defaultdict
from fractions import Fraction as F
from itertools import groupby
from math import log
from pathlib import Path

import numpy as np
from scipy.io import loadmat

EARLY = ("106a", "114b", "119a", "061b", "078a", "085a", "090a")
LATE = ("097a", "100b", "103a", "115b", "133a", "134a")
GROUPS = ("061b 106a 115b", "114b 100b 133a 134a", "119a 097a", "078a 085a 090a", "103a")
CUTOFF = {"106a": 30625, "114b": 23360, "119a": 33440,
          "061b": 26800, "078a": 35570, "085a": 34230}


def source(root, key):
    directory = Path(__file__).resolve().parents[1]
    expected, = {s.split()[0] for m in ("inputs.sha256", "recipient-pace.sha256")
                 for s in (directory/m).read_text().splitlines() if s.split()[1] == key}
    path = root/key
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Bad input {key}")
    return path


def series(root):
    tags = defaultdict(dict)
    key = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
    with source(root, key).open(encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            t = row["REC"][2:6]
            starts = [F(row["TsTo"])]
            for j in range(1, min(int(row["nClicks"]), 41)):
                step = F(row[f"ICI{j}"])
                if step <= 0:
                    break
                starts.append(starts[-1]+step)
            tags[t][i] = (row["REC"], int(row["Whale"]), starts)
    return tags


def path(a):
    # Unit quaternions of Z(head) Y(-pitch) X(roll), independent of SciPy Rotation.
    angles = a[:, :3].T/2
    cz, cy, cx = np.cos(angles)
    sz, sy, sx = np.sin(angles)
    q = np.array([cz*cy*cx - sz*sy*sx, cz*cy*sx + sz*sy*cx,
                  sz*cy*sx - cz*sy*cx, sz*cy*cx + cz*sy*sx])
    arcs = np.linalg.norm(np.diff(q, axis=1), axis=0)
    # Choose the shorter arc on the unit sphere, including across angle wrap.
    arcs = np.minimum(arcs, np.linalg.norm(q[:, 1:]+q[:, :-1], axis=0))
    return np.log1p(np.degrees(4*np.arcsin(arcs/2)).sum()/2)


def rebuild(root, tag, records):
    year = 14 if tag in EARLY[:3] else 16 if tag in LATE[2:] else 15
    key = f"S06/sw{year}_{tag}prh{13 if tag == '134a' else 10}.mat"
    fields = ("head", "pitch", "roll", "p")
    mat = loadmat(source(root, key), squeeze_me=True, variable_names=["fs", *fields])
    fs = F(float(mat["fs"]))
    a = np.array([mat[k] for k in fields], dtype=float).T
    stop = min(len(a)-int(60*fs), int(CUTOFF.get(tag, 10**6)*fs))
    marks = sorted((t, i) for i, (_, _, ts) in records.items() for t in ts)
    events = []
    for _, calls in groupby(sorted(records, key=lambda i: records[i]), key=lambda i: records[i][:2]):
        ids = sorted(calls, key=lambda i: (records[i][2][0], i))
        if records[ids[0]][1] == 1:
            continue
        for u, v, w in zip(ids, ids[1:], ids[2:]):
            ts = [records[i][2][0] for i in (u, v, w)]
            if all(2 <= b-a <= 8 for a, b in zip(ts, ts[1:])):
                events.append((ts[2], w, v, u))

    def eligible(i):
        ts = records[i][2][:3]
        if len(ts) < 3 or ts[2]-ts[0] > F(19, 20):
            return False
        if min(ts[2]-ts[1], ts[1]-ts[0]) < F(1, 100):
            return False
        for t in ts:
            left = bisect_left(marks, (t-F(1, 200), 0))
            right = bisect_left(marks, (t+F(1, 200), 10**9))
            if any(j != i for _, j in marks[left:right]):
                return False
        return True

    previous = -100
    for t, w, v, u in sorted(events):
        if t < previous+2 or not all(eligible(i) for i in (u, v, w)):
            continue
        def k(dt):
            return int((t+dt)*fs)
        if t < 16 or k(1) >= stop or not np.isfinite(a[k(-16):k(1)+1]).all():
            continue
        previous = t
        if k(4) >= stop or not np.isfinite(a[k(2):k(4)+1]).all():
            continue
        past = [(who, ts[0]) for _, who, ts in records.values() if t-20 <= ts[0] < t]
        own = [s for who, s in past if who == 1]
        g, h = records[v][2][0]-records[u][2][0], t-records[v][2][0]
        d, e = records[w][2][1:3]
        z = a[k(1), 3]
        features = [path(a[k(i):k(i+2)+1]) for i in (-9, -7, -5, -3, -1)]
        features += [z, a[k(1), 1], (z-a[k(-1), 3])/2, (z-a[k(-9), 3])/10,
                     g, h, g**2, h**2, log(d-t), log(e-d), len(own), len(past)-len(own),
                     t-max(own, default=t-20)]
        yield (tag, u, v, w), (float(abs(g-h) <= F(3, 5)), path(a[k(2):k(4)+1]), *features)


def fit(training, x, n):
    # Average within dates first. Solve the augmented system by SVD.
    mean = np.mean([d[:, 2:n+2].mean(axis=0) for d in training], axis=0)
    mu = np.mean([d[:, 1].mean() for d in training])
    std = np.sqrt(np.mean([((d[:, 2:n+2]-mean)**2).mean(axis=0) for d in training], axis=0))
    std[np.ptp(np.concatenate(training)[:, 2:n+2], axis=0) == 0] = np.inf
    z = [(d[:, 2:n+2]-mean)/std/np.sqrt(len(d)) for d in training]
    b = [(d[:, 1]-mu)/np.sqrt(len(d)) for d in training]
    slope = np.linalg.lstsq(np.vstack([*z, np.sqrt(.05*len(training))*np.eye(n)]),
                            np.concatenate([*b, np.zeros(n)]), rcond=None)[0]
    return mu + (x[:, 2:n+2]-mean)/std @ slope


def check(root, dev_only, compare):
    rows = series(root)
    panels = [EARLY] if dev_only else [EARLY, LATE]
    keys, values = {}, {}
    for panel in panels:
        for tag in panel:
            cases = dict(rebuild(root, tag, rows[tag]))
            if cases:
                keys[tag] = list(cases)
                values[tag] = np.array(list(cases.values()), dtype=float)
    results = {}
    for panel in panels:
        costs = []
        for tag in panel:
            if tag not in values:
                print(tag, "no forecasts")
                continue
            block, = [g.split() for g in GROUPS if tag in g.split()]
            training = [values[t] for t in EARLY if t not in block and t in values]
            a = values[tag]
            motion = fit(training, a, 9)
            base = fit(training, a, 18)
            cue = base - .1*a[:, 0]
            table = np.column_stack((a[:, :2], a[:, 6], motion, base, cue))
            results.update(zip(keys[tag], table))
            costs.append(np.mean((table[:, 2:]-a[:, 1:2])**2, axis=0))
            print(tag, len(a), int(a[:, 0].sum()), f"gain {costs[-1][-2]-costs[-1][-1]:+.10f}")
        print("equal-date MSE", " ".join(f"{v:.10f}" for v in np.mean(costs, axis=0)))
    if compare:
        seen = set()
        for filename in compare:
            with filename.open(newline="") as src:
                for r in csv.DictReader(src):
                    key = (r["tag"], int(r["u"]), int(r["v"]), int(r["w"]))
                    if key in seen:
                        raise ValueError(f"Repeated {key}")
                    seen.add(key)
                    out = [float(r[k]) for k in ("beat", "y", "repeat", "motion", "context", "updated")]
                    np.testing.assert_allclose(results[key], out, atol=1e-8, rtol=0, err_msg=str(key))
        if seen != results.keys():
            raise ValueError("Missing cases")
        print("matched", len(seen), "opportunities, flags, outcomes and four predictions")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--dev-only", action="store_true")
    parser.add_argument("--compare", nargs="+", type=Path)
    args = parser.parse_args()
    check(args.root, args.dev_only, args.compare)
