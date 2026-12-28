"""Independent T-4091 recount. Only read the saved forecasts after recalculation."""

import csv
import hashlib
import math
import sys
from collections import Counter
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[2]
TAGS = ["119a", "119b", "078a", "078c", "090a", "090b", "091a", "091b"]
LIMITS = dict(zip(TAGS, [33440, 31580, 35570, 16346, 36851, 32480, 31520, 29540]))
CLOCK = dict(zip(TAGS[::2], [1870.1607, 2466.8383, 1449.715, 2000.202]))
DAYS = ("119", "090", "091")


def source(d, suffix):
    manifest = (ROOT / "experiments/inputs.sha256").read_text().splitlines()
    (entry,) = [s for s in manifest if s.endswith(suffix)]
    digest, name = entry.split()
    if hashlib.sha256((d / name).read_bytes()).hexdigest() != digest:
        raise ValueError(name)
    return d / name


def reconstruct(d):
    with source(d, "S19A/dswp-2014-2016-retagged-maor-2025.csv").open(encoding="utf-8-sig") as f:
        calls = dict(enumerate(csv.DictReader(f), 2))
    tags, clicks, gaps, ipi = {}, {}, {}, {}
    for i, row in calls.items():
        tag = row["Tag"][2:]
        if tag in TAGS:
            tags[i] = tag
            n = int(row["nClicks"])
            gaps[i] = [float(row["ICI" + str(k)]) for k in range(1, n)]
            clicks[i] = float(row["TsTo"]) + np.r_[0., np.cumsum(gaps[i])]
            u = [float(row["IPI" + str(k)]) for k in range(1, n+1)]
            u = [t for t in u if 1 <= t <= 8]
            if len(u) >= 3:
                ipi[i] = median(u)
    same = {t: [k for k in tags if tags[k] == t] for t in TAGS}

    def ref(i):
        prior = [ipi[k] for k in same[tags[i]] if k in ipi and calls[k]["Focal"] == "1.0"
                 and clicks[k][-1] < clicks[i][0] - 1]
        return median(prior) if len(prior) >= 3 else np.nan

    def safe(i):
        t = tags[i]
        start, stop = clicks[i][0] - 34, clicks[i][-1] + 10
        bad = {"119b": [(1020.2, 1022.3), (2818.8, 2820.8)],
               "078a": [(3998.1, 4000.1)], "091a": [(6432, 6432)]}
        return 2.2 < start and stop < LIMITS[t] and all(
            stop < lo or start > hi for lo, hi in bad.get(t, []))

    raw = (ROOT / "tools/coda-pairs.csv").read_bytes().replace(b"\r\n", b"\n")
    assert hashlib.sha256(raw).hexdigest() == (
        "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    links = [(int(r["line"]), int(r["other_line"]), int(r["together"]), int(r["part"]))
             for r in csv.DictReader(raw.decode().splitlines()) if r["table"] == "S19A"]
    used = Counter(k for x, y, _, _ in links for k in (x, y))
    candidates = []
    for i, j, common, part in links:
        if i not in tags or j not in tags or part or max(used[i], used[j]) > 1:
            continue
        if calls[j]["Focal"] == "1.0":
            i, j = j, i
        if [calls[i]["Focal"], calls[j]["Focal"]] != ["1.0", "0.0"]:
            continue
        if calls[i]["Whale"] != "1" or calls[j]["Whale"] in ("1", ""):
            continue
        if not (5 <= common == len(clicks[i]) == len(clicks[j]) <= 41):
            continue
        if not (safe(i) and safe(j) and i in ipi and j in ipi and abs(ipi[i]-ipi[j]) <= .1000000001):
            continue
        if min(gaps[i]+gaps[j]) < .0149999999 or min(np.ptp(gaps[i]), np.ptp(gaps[j])) <= 0:
            continue
        if np.max(np.abs(np.subtract(gaps[i], gaps[j]))) > .0020000001:
            continue
        x, y = sorted([i, j], key=tags.get)
        if max(abs((clicks[x]-clicks[y])[[0, -1]] - CLOCK[tags[x]])) > .2000000001:
            continue
        shared, alone = False, True
        for k in (i, j):
            other = np.concatenate([clicks[u] for u in same[tags[k]] if u != k])
            shared |= np.any(abs(other[:, None] - clicks[k]) <= .0020000001)
            alone &= not np.any((other >= clicks[k][0]) & (other <= clicks[k][-1]))
        if not shared:
            ra, rb = ref(i), ref(j)
            strict = all(abs(ipi[k]-ra) < abs(ipi[k]-rb) for k in (i, j))
            candidates.append((clicks[j][-1] + 1, j, i, strict, alone))
    chosen = []
    for tag in TAGS:
        edge = 0
        for t, j, i, strict, alone in sorted(candidates):
            if tags[j] == tag and t >= edge - 1e-10:
                chosen.append((i, j, strict, alone))
                edge = t + 8
    return chosen, tags, gaps, clicks, calls, same

# Direct trigonometric projection instead of an FFT.
ANGLES = np.outer(np.arange(1, 17), np.arange(80)) * (2 * math.pi / 80)
COS = np.cos(ANGLES) * np.hanning(81)[:-1]
SIN = np.sin(ANGLES) * np.hanning(81)[:-1]


def signal(a):
    x = a - np.average(a, axis=0)
    power = np.sum((COS @ x)**2 + (SIN @ x)**2, axis=1)
    q = power / sum(power)
    return -sum(v * math.log(v, 16) for v in q if v), math.log(sum(np.var(a, axis=0)))


def ordered(g):
    differences = np.abs(np.subtract.outer(g, g))
    expected = differences.sum() / (len(g) * (len(g) - 1))
    return differences.diagonal(1).mean() / expected - 1, expected


def design(d):
    chosen, tags, gaps, clicks, calls, same = reconstruct(d)
    raw = {}
    for tag in TAGS:
        path = source(d, "_" + tag + "prh10.mat")
        data = loadmat(path, squeeze_me=True, variable_names=["fs", "A", "p"])
        assert data["fs"] == 10
        raw[tag] = data["A"], data["p"]

    def block(k, end):
        a, p = raw[tags[k]]
        return [*signal(a[end-80:end]), np.average(p[end-80:end])]

    def features(i, end):
        t = clicks[i][0]
        prev = [j for j in same[tags[i]] if 0 < t - clicks[j][0] <= 60]
        own = sum(calls[j]["Focal"] == "1.0" for j in prev)
        return block(i, end-80) + block(i, end) + [math.log(1+len(prev)), math.log(1+own)]

    records = {}
    for i, j, strict, alone in chosen:
        t = math.ceil((clicks[j][-1] + 1) * 10)
        b = features(j, t)
        a = features(i, math.ceil((clicks[i][0] - 1) * 10))
        y = block(j, t+80)[0]
        c, spread = ordered(gaps[i])
        g, m = gaps[i], np.mean(gaps[i])
        extra = [abs(b[5]-a[5]), 1+len(g), m, np.std(g)/m, spread/m,
                 g[0]/m, g[-1]/m, abs(g[1]-g[0])/(g[0]+g[1]), c]
        records[j] = (tags[j][:3], i, strict, alone, b+a+extra, y, ordered(gaps[j])[0])
    return records

def reproduce(d):
    records = design(d)
    ids = list(records)
    days = np.array([records[k][0] for k in ids])
    x = np.array([records[k][4] for k in ids])
    y = np.array([records[k][5] for k in ids])
    estimates, daily = {}, []
    for day in (*DAYS, "078"):
        test = days == day
        train = (days != day) & (days != "078")
        train_days = days[train]
        weight = np.array([1 / sum(train_days == t) for t in train_days])
        weight /= weight.sum()
        means = np.average(x[train], weights=weight, axis=0)
        sigmas = np.sqrt(np.average((x[train]-means)**2, weights=weight, axis=0))
        z = np.clip((x-means) / np.where(sigmas > 1e-10, sigmas, np.inf), -3, 3)

        def solve(p):
            # Penalty rows. Explicit intercept. No normal equations.
            matrix = np.column_stack((np.ones(len(z)), z[:, :p]))
            penalty = .5 * np.eye(p+1)[1:, :]
            u = np.vstack((matrix[train] * np.sqrt(weight[:, None]), penalty))
            v = np.r_[y[train]*np.sqrt(weight), np.zeros(p)]
            coefs = np.linalg.lstsq(u, v, rcond=None)[0]
            return np.clip(matrix[test] @ coefs, 0, 1), coefs[-1]

        b, _ = solve(8)
        base, _ = solve(24)
        free, slope = solve(25)
        order = base if slope <= 0 else free
        delta = (base-y[test])**2 - (order-y[test])**2
        mse = np.mean((np.array([base, order])-y[test])**2, axis=1)
        if day in DAYS:
            daily.append(mse)
        print(f"{day} n={sum(test)} base={mse[0]:.10f} cue={mse[1]:.10f} "
              f"wins={sum(delta>1e-12)} losses={sum(delta < -1e-12)}")
        for r, idx in enumerate(np.flatnonzero(test)):
            j = ids[idx]
            estimates[j] = [x[idx, -1], records[j][-1], y[idx], x[idx, 3],
                            b[r], base[r], order[r], free[r],
                            (y[idx]-base[r])**2, (y[idx]-order[r])**2]
    base, cue = np.mean(daily, axis=0)
    print(f"macro base={base:.10f} cue={cue:.10f} gain={1-cue/base:+.6%}")
    return records, estimates


def verify(records, estimates, saved):
    with saved.open(encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    assert len(rows) == len(estimates) and {int(r["line_B"]) for r in rows} == set(estimates)
    worst = 0.
    for row in rows:
        k = int(row["line_B"])
        day, a, flags, alone = records[k][:4]
        assert day == row["day"] and a == int(row["line_A"])
        assert flags == int(row["stricter"]) and alone == int(row["isolated"])
        calc = estimates[k]
        outcome = ("win" if calc[-2] - calc[-1] > 1e-12 else
                   "loss" if calc[-1] - calc[-2] > 1e-12 else "tie")
        assert outcome == row["outcome"]
        expected = [float(row[n]) for n in ("cue_A", "cue_B", "H", "persist", "B_only",
                                             "joint", "order", "unrestricted",
                                             "joint_sqerr", "order_sqerr")]
        worst = max(worst, max(abs(np.subtract(calc, expected))))
    assert worst < 1e-9, worst
    print(f"All {len(rows)} pairs, screens and outcomes match. Max discrepancy {worst:.2e}.")


if __name__ == "__main__":
    verify(*reproduce(Path(sys.argv[1])), Path(sys.argv[2]))
