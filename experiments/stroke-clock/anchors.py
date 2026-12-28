"""Recalculate the timing comparison of @sergey-nechaev and test cyclic lags."""
from collections import defaultdict
import csv
from decimal import Decimal
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.io import loadmat

sc = runpy.run_path(str(Path(__file__).with_name("score.py")))


def phases(x, fs):
    m = int(fs*10)
    coeff = sc["window"](fs)[1]
    wave = np.stack([np.convolve(axis, coeff[::-1], "same") for axis in x.T], 1)
    norm = np.linalg.norm(wave, axis=1, keepdims=True)
    return np.divide(wave, norm, out=np.zeros_like(wave), where=norm >= 1e-12)


def scores(sensor, u, fs, t):
    def mean_product(indices):
        v = u[indices]
        assert np.isfinite(v).all()
        return ((np.abs(v.sum(axis=1))**2).sum(axis=1)
                - (np.abs(v)**2).sum(axis=(1, 2))) / (v.shape[1]*(v.shape[1]-1))
    d = mean_product(t) - mean_product(t[:, :1]+t[:, -1:]-t[:, ::-1])
    for row in (0, min(1, len(t)-1), len(t)-1):
        assert abs(d[row]-sc["difference"](sensor, t[row], fs)) < 1e-9
    return d


def permute(x, use, base, lag, fs, rng, mode):
    # Every lag is used once. Self assignments are possible.
    candidates = []
    if mode == "cycle":
        orders = [np.roll(lag, shift) for shift in range(len(lag))]
    else:
        orders = iter(lambda: rng.permutation(lag).tolist(), None)
    for take in orders:
        y = x.copy()
        y[use] = base + take
        if mode != "cycle":
            y.sort()
        indices = (np.rint(y*fs) if mode == "review"
                   else np.floor(y*fs+.5+1e-9)).astype(int)
        if np.all(np.diff(indices) > 0):
            candidates.append((indices, y[use]))
            if len(candidates) == 1000 and mode != "cycle":
                break
    return candidates


def run(path, folder):
    files = sc["inputs"](path, folder)
    panels = sc["schedules"](path)[0]
    onsets = defaultdict(list)
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            onsets[r["Tag"][2:], int(r["Focal"] == "1.0")].append(float(r["TsTo"]))
    sims = {(width, mode): np.random.default_rng(3809)
            for width in (2.5, 4) for mode in ("review", "half", "cycle")}
    keep = defaultdict(list)
    for tag, file in files.items():
        record = loadmat(file, variable_names=("fs", "A", "M"), squeeze_me=True)
        fs = float(record["fs"])
        m = int(10*fs)
        margin = sc["nearest"](Decimal(17), fs)+m
        u = {k: phases(record[k], fs) for k in "AM"}
        for role in (1, 0):
            other = np.array(onsets[tag, 1-role])
            def nearest(x):
                return other[np.argmin(np.abs(other[:, None]-x), axis=0)]
            for b, bout in enumerate(panels[tag, role]):
                t = np.array([sc["nearest"](v, fs) for v in bout])
                if not sc["valid"](tag, t, fs, margin) or t[-1]+margin >= len(u["A"]):
                    continue
                x = np.array(bout, float)
                anchors = nearest(x)
                for (width, mode), rng in sims.items():
                    use = np.abs(x-anchors) <= width
                    if use.sum() < 4:
                        continue
                    base = anchors[use]
                    trials = permute(x, use, base, x[use]-base, fs, rng, mode)
                    if mode == "cycle":
                        trials = [(idx, y) for idx, y in trials
                                  if np.array_equal(nearest(y), base)]
                        if len({tuple(idx) for idx, _ in trials}) < 2:
                            continue
                    batch = np.stack([t, *(idx for idx, _ in trials)])
                    assert batch.min() >= m and batch.max()+m < len(u["A"])
                    raw = np.stack([scores(record[k], u[k], fs, batch) for k in "AM"], 1)
                    keep[width, mode, role, tag].append(
                        (b, raw[0], raw[1:].mean(axis=0), len(trials)))
    return keep


def summarize(data, width, mode, same=False):
    print("width", width, mode + (" cyclic support only" if same else ""))
    days = {}
    for role in (1, 0):
        result = {}
        n = nt = 0
        for tag in sc["END"]:
            ids = {r[0] for r in data[width, "cycle", role, tag]}
            rows = [r for r in data[width, mode, role, tag] if not same or r[0] in ids]
            if rows:
                n += len(rows)
                nt += sum(r[3] for r in rows)
                result[tag] = np.mean([np.r_[x, y, x-y] for _, x, y, _ in rows], axis=0)
        print("role, bouts, schedules, dates, observed A M, reference A M, residual A M",
              role, n, nt, len(result), fmt(np.mean(list(result.values()), axis=0)))
        days[role] = result
        if mode == "review":
            w = np.array(list(result.values()))[:, -2:]
            print("SE", fmt(w.std(axis=0, ddof=1)/np.sqrt(len(w))),
                  "omissions", limits(w))
    if mode == "review":
        return
    combined = defaultdict(list)
    nb = [0, 0]
    for tag in sorted(days[1].keys() & days[0].keys()):
        a, b = days[1][tag][-2:], days[0][tag][-2:]
        group = {"091a":"090a", "134a":"133a"}.get(tag, tag)
        combined[group].append(np.r_[a, b, a-b])
        for role in (1, 0):
            nb[role] += len(data[width, "cycle" if same else mode, role, tag])
        print(tag, fmt(np.r_[a, b, a-b]))
    w = np.array([np.mean(part, axis=0) for part in combined.values()])
    print("paired bouts (wearer, other)", *nb[::-1], "groups", len(w))
    if len(w) > 1:
        print("wearer, other, gap (A M)", fmt(w.mean(axis=0)))
        print("omissions", limits(w))


def limits(w):
    loo = (w.sum(axis=0)-w)/(len(w)-1)
    return fmt(loo.min(axis=0))+" to "+fmt(loo.max(axis=0))


def fmt(a):
    return " ".join(f"{x:+.5f}" for x in a)


if __name__ == "__main__":
    for times in ([3, 7], [5, 9]):
        print("fixed target", times, np.cos(2*np.pi*(20-np.array(times))/5).mean())
    data = run(Path(sys.argv[1]), Path(sys.argv[2]))
    for width in (2.5, 4):
        for mode in ("review", "half", "cycle"):
            summarize(data, width, mode)
        summarize(data, width, "half", True)
