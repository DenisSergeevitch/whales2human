"""Compare original and crossed two-track assignments at a second receiver."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import log
from pathlib import Path
from statistics import mean, median
import sys

import numpy as np
from scipy.signal import butter, sosfiltfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from groups import panel
from read import digest, pins

SOS = butter(4, (2000, 20000), fs=100000, btype="bandpass", output="sos")
FAIL = ("invalid", "weak", "correlation", "range", "closure")


def edge(a, b):
    u = a[3750:4250]
    u = u - u.mean()
    v = np.lib.stride_tricks.sliding_window_view(b[3705:4295], 500)
    v = v - v.mean(axis=1, keepdims=True)
    norms = np.linalg.norm(u) * np.linalg.norm(v, axis=1)
    rho = np.divide(v @ u, norms, out=np.full(91, -2.), where=norms > 0)
    i = int(rho.argmax())
    return rho[i], i - 45


def measure(frame):
    if frame.shape != (3, 8000):
        raise ValueError("incomplete frame")
    if not np.isfinite(frame).all() or not np.ptp(frame, axis=1).all():
        return "invalid"
    y = sosfiltfilt(SOS, frame.astype(float), axis=1)
    rms = np.sqrt((y.reshape(3, 160, 50)**2).mean(axis=2))
    level = rms[:, 77:83].max(axis=1)
    bg = np.median(np.hstack((rms[:, :70], rms[:, 90:])), axis=1)
    if min(bg) <= 0 or min(level / bg) < 3:
        return "weak"
    corr, lags = zip(*(edge(a, b) for a, b in combinations(y, 2)))
    if min(corr) < .55:
        return "correlation"
    if max(map(abs, lags)) > 28:
        return "range"
    if abs(lags[0] + lags[2] - lags[1]) > 2:
        return "closure"
    # Compare sums of rounded logs exactly to preserve algebraic ties.
    return lags, Fraction(log(median(level)))


def costs(values, distance):
    a, b, c, d = values
    return distance(a, c) + distance(b, d), distance(a, d) + distance(b, c)


def change(a, b):
    return median(abs(x-y) for x, y in zip(a, b, strict=True))


def vote(cost, margin=0):
    own, cross = cost
    if abs(cross - own) <= margin:
        return .5
    return float(own < cross)


def evaluate(data, groups):
    failures, complete, cases = Counter(), [], []
    for index, ticks in enumerate(groups, 1):
        marks = [measure(data[:, t-4000:t+4000]) for t in ticks]
        bad = [m for m in marks if isinstance(m, str)]
        failures.update(bad)
        if bad:
            continue
        vectors, levels = zip(*marks)
        delay = costs(vectors, change)
        level = costs(levels, lambda x, y: abs(x-y))
        a, b = vote(delay), vote(level)
        complete.append((max(ticks) // 3000000, a, b, vote(delay, 4)))
        cases.append((index, delay, level, a, b))
    return failures, complete, cases


def drop_episode(rows):
    counts = Counter(r[0] for r in rows)
    busy = min(counts, key=lambda k: (-counts[k], k))
    kept = [r[1] for r in rows if r[0] != busy]
    return busy, mean(kept) if kept else None


def tally(seq):
    return "/".join(str(seq.count(x)) for x in (1., .5, 0.))


def decision(rates):
    if len(rates) < 5:
        return "inconclusive"
    return "pass" if (mean(rates) >= .60 and sum(x > .5 for x in rates) > len(rates)/2
                      and min(omissions(rates)) > .50) else "fail"


def omissions(rates):
    return [mean(rates[:i] + rates[i+1:]) for i in range(len(rates))]


def report(folder):
    chosen = panel()
    expected = pins()
    if len(chosen) < 5 or set(expected) != {dt + ".f32" for dt in chosen}:
        raise ValueError("coverage or manifest changed")
    by_date, bounds = {}, {}
    print("date selected complete | invalid weak correlation range closure | "
          "delay level margin W/T/L | episode counts 0..7 | drop score")
    for date, groups in chosen.items():
        path = folder / (date + ".f32")
        if digest(path) != expected[path.name]:
            raise ValueError("slice mismatch " + date)
        data = np.memmap(path, mode="r", dtype="<f4", shape=(3, 24000000))
        failed, rows, cases = evaluate(data, groups)
        scores = [[r[i] for r in rows] for i in range(1, 4)]
        n, m = len(groups), len(rows)
        bounds[date] = (sum(scores[0])/n, (sum(scores[0])+n-m)/n)
        ep = [r[0] for r in rows]
        drop, rest = drop_episode(rows) if rows else ("-", None)
        print(date, n, m, "|", *(failed[k] for k in FAIL), "|", *map(tally, scores),
              "|", *(ep.count(i) for i in range(8)), "|", drop,
              "-" if rest is None else f"{rest:.5f}")
        if m >= 5:
            by_date[date] = rows
        for outcome in (0., .5, 1.):
            for index, delay, level, a, b in cases:
                if a == outcome:
                    print(" case", index, "delay", *delay, "level", *(f"{float(x):.6f}" for x in level))
                    break
    for label, dates in (("all timing dates", chosen), ("complete gate dates", by_date)):
        if dates:
            values = zip(*(bounds[date] for date in dates))
            print(label + ", missing loss/win", *(f"{mean(v):.5f}" for v in values))
    print("complete gate dates", len(by_date), "quartets", sum(map(len, by_date.values())))
    rates = []
    for col, label in enumerate(("delay", "level", "margin"), 1):
        per = [mean(r[col] for r in rows) for rows in by_date.values()]
        if col == 1:
            rates = per
        if per:
            print(label, "by date", *(f"{x:.5f}" for x in per), "mean", f"{mean(per):.5f}")
        if len(per) >= 2:
            print(label, "omit each", *(f"{x:.5f}" for x in omissions(per)))
    rest = [drop_episode(rows)[1] for rows in by_date.values()]
    available = [x for x in rest if x is not None]
    if available:
        print("omit busiest", len(available), "dates", f"{mean(available):.5f}")
    joint = Counter((r[1], r[2]) for rows in by_date.values() for r in rows)
    for a in (1., .5, 0.):
        print("delay", a, "level W/T/L", *(joint[a, b] for b in (1., .5, 0.)))
    print("dates above half", sum(x > .5 for x in rates), "decision", decision(rates))


if __name__ == "__main__":
    report(Path(sys.argv[1]))
