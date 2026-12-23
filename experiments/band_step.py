"""T-633. Predict contraction after the first two recorded clicks."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from hashlib import sha256
from math import log
from pathlib import Path
import sys

import numpy as np


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {path.name}")
    return csv.reader(path.read_text(encoding="utf-8-sig").splitlines())


def cases(folder):
    spec = read(folder / "S182C/clickspec.csv",
                "f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60")
    hz = np.asarray(next(spec)[2:], float)
    bands = [(hz >= a) & (hz < b) for a, b in [(2000, 8000), (8000, 16000)]]
    ratios = defaultdict(list)
    for key, j, *bins in spec:
        if j not in ("1", "2"):
            continue
        bins = np.array(bins, float)
        lo, hi = [bins[m].sum() for m in bands]
        if not (np.all(np.isfinite(bins)) and min(lo, hi) > 0):
            raise ValueError("Invalid spectrum")
        ratios[int(key), int(j)].append(log(hi / lo))
    data = read(folder / "DominicaCodas.csv",
                "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")
    assert next(data)[:6] == ["codaNUM2018", "Date", "nClicks", "Duration", "ICI1", "ICI2"]
    meta = defaultdict(list)
    for key, day, n, _, first, second, *_ in data:
        meta[int(key)].append((day, int(n), first, second))
    counts = Counter()
    for key in sorted({i for i, j in ratios}):
        a, b = ratios[key, 1], ratios[key, 2]
        if len(meta[key]) != 1 or len(a) != 1 or len(b) != 1:
            counts["ambiguous or absent"] += 1
            continue
        date, n, g, h = meta[key][0]
        if n < 3 or not (float(g) > 0 and float(h) > 0):
            counts["no marked continuation"] += 1
            continue
        day = datetime.strptime(date.replace("-", "/"), "%d/%m/%Y")
        counts["retained"] += 1
        yield (day.toordinal(), key, n, float(h) < float(g), log(float(g)), a[0], b[0])
    print("join", dict(counts))


def weights(day):
    dates, pos, size = np.unique(day, return_inverse=True, return_counts=True)
    return 1 / (len(dates) * size[pos])


def main(folder):
    d, key, n, y, g, a, b = np.array(sorted(cases(folder))).T
    training = d < datetime(2016, 1, 1).toordinal()
    test = ~training
    w, v = weights(d[training]), weights(d[test])
    days = sorted(set(d[test]))
    for mask in (training, test):
        print("calls, contractions, dates", mask.sum(), y[mask].sum(), len(set(d[mask])))

    def fit(*cols):
        x = np.column_stack(cols)
        z = x[training]
        mu = w @ z
        sd = np.sqrt(w @ ((z - mu)**2))
        x = (x - mu) / sd
        z = x[training]
        coef = np.linalg.solve(z.T @ (w[:, None] * z) + .01 * np.eye(len(cols)),
                               z.T @ (w * (y[training] - w @ y[training])))
        return w @ y[training] + x[test] @ coef, coef / sd

    base = fit(g, g*g, a)[0]
    raw, coef = fit(g, g*g, a, b-a)
    print("step slope", coef[-1])
    actual = y[test]
    for name, p in [("prevalence", w @ y[training]), ("timing", fit(g, g*g)[0]),
                    ("base", base), ("step", raw), ("mean", fit(g, g*g, a, (a+b)/2)[0])]:
        loss = (np.clip(p, 0, 1) - actual)**2
        print(name, "equal dates, pooled", v @ loss, loss.mean())
    base, step = (p.clip(0, 1) for p in (base, raw))
    before, after = (actual-base)**2, (actual-step)**2
    delta = before - after
    shuffled = np.zeros(9999)
    rng = np.random.default_rng(182)
    groups = [np.flatnonzero(d[test] == day) for day in days]
    offsets = rng.integers([len(idx) for idx in groups], size=(9999, len(days)))
    for day, idx, shifts in zip(days, groups, offsets.T):
        cue = (b-a)[test][idx]
        adjusted = raw[idx] + coef[-1] * (cue[(np.arange(len(idx))-shifts[:, None]) % len(idx)] - cue)
        shuffled += ((adjusted.clip(0, 1)-actual[idx])**2).mean(axis=1) / len(days)
        print(datetime.fromordinal(int(day)).date(), len(idx), int(actual[idx].sum()),
              before[idx].mean(), after[idx].mean(),
              "omit gain", (v @ delta - delta[idx].mean()/len(days)) * len(days)/(len(days)-1))
    print("gain", v @ delta, "tail /10000", 1 + (shuffled <= v @ after + 1e-12).sum())
    five = n[test] == 5
    print("five", five.sum(), weights(d[test][five]) @ before[five], weights(d[test][five]) @ after[five])
    for i in (delta.argmin(), delta.argmax()):
        print("id, observed, before, after", int(key[test][i]), actual[i], base[i], step[i])
    if "--cases" in sys.argv:
        for i, t, u, s in zip(key[test], actual, base, step):
            print("case", int(i), int(t), u, s)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
