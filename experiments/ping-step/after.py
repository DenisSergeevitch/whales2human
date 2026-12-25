"""After the score. 1: a recount written from the text of the plan, without ping_step.py.
2 to 5: attempts to break the reading, all chosen after the score.
python3 -I after.py Supplement_data.csv     needs numpy"""
import csv
import math
import sys

import numpy as np

table = {}
for r in csv.DictReader(open(sys.argv[1])):
    table.setdefault(r["ind"], []).append(r)
rng = np.random.default_rng(3)


def way(s):
    return max(abs(7400 - 4.1 * s), 300) / 1480


def silences(tag):
    """(end of sound, next start, next is a train of 1 s or more)"""
    seen, out, end = set(), [], None
    for r in sorted(table[tag], key=lambda r: float(r["sfromtot"])):
        t, d, buzz = float(r["sfromtot"]), float(r["duration"]), r["label"][:2] == "BU"
        if (t, buzz) in seen:
            continue
        seen.add((t, buzz))
        if end is not None and t - end >= 5:
            out.append((end, t, not buzz and d >= 1))
        end = t + d if end is None else max(end, t + d)
    return out


near = [t for t in sorted(table) if t not in ("sw17_182a", "sw17_186a")]
begin = {t: sorted({(round(float(r["sfromtot"]) - 60 * float(r["ExposureTime"])), r["ExposureType"])
                    for r in table[t] if r["ExposureType"] != "BP"}) for t in near}

n = k = 0
per_session, by_silence = [], []
for tag in near:
    for b, kind in begin[tag]:
        if kind == "NS":
            continue
        got = []
        for end, start, ok in silences(tag):
            if not ok:
                continue
            s = start - b
            lag = s - way(min(max(s, 0), 2400))
            if 0 <= lag < 2420:
                got.append(lag)
                n += 1
                k += (lag % 20 < 5) or (lag % 20 >= 19)
                by_silence.append((start - end, lag % 20))
        per_session.append((tag, np.array(got)))
print(f"1. recount: {k} of {n} starts from 1 s before to 5 s after an arrival, {0.3 * n:.0f} by chance")


def loose(parts, period=20.0):
    """Every session has its own unknown lag: sum over sessions of n x (length of the mean arrow) squared."""
    return sum(abs(np.exp(2j * math.pi * x / period).sum()) ** 2 / len(x) for x in parts if len(x))


free = {t: np.array([s for _, s, ok in silences(t) if ok and s < begin[t][0][0] - 60]) for t in near if begin[t]}


def pieces():
    out = []
    for tag, x in per_session:
        ev = free[tag]
        b = rng.uniform(ev.min(), max(ev.max() - 2420, ev.min() + 1))
        got = ev[(ev >= b) & (ev < b + 2420)] - b
        out.append(got)
    return out


parts = [x for _, x in per_session]
real = loose(parts) / len(parts)
null = []
for _ in range(2000):
    q = [x for x in pieces() if len(x)]
    null.append(loose(q) / len(q))
null = np.sort(null)
print(f"2. own lag for every session (tag clocks may be off by any amount): {real:.2f} per session,"
      f" sonar-free pieces of the same whales {np.median(null):.2f}, 95% below {null[1900]:.2f},"
      f" p {np.mean(null >= real):.2f}")
for f in (0.11, 0.2, 0.3, 0.4):
    hit = 0
    for _ in range(300):
        q = []
        for x in parts:
            u = rng.uniform(0, 20, len(x))
            a = rng.random(len(x)) < f
            q.append(np.where(a, rng.uniform(0, 20) + rng.uniform(0, 2, len(x)), u))
        hit += loose(q) / len(q) > null[1900]
    print(f"   it would find a share of {f:.2f} in {hit / 3:.0f}% of made-up sets")

scan = {p: loose(parts, p) / len(parts) for p in np.arange(12, 30.01, 0.5)}
print("3. the same for other periods than 20 s: 20 s gives", round(scan[20.0], 2), "- rank",
      1 + sum(v > scan[20.0] for v in scan.values()), "of", len(scan), "periods from 12 to 30 s")

print("4. window from 1 s before to 5 s after, by length of the silence before the start")
q = np.array(by_silence)
for lo, hi in ((5, 10), (10, 20), (20, 60), (60, 1e9)):
    z = q[(q[:, 0] >= lo) & (q[:, 0] < hi), 1]
    print(f"   {lo} to {hi if hi < 1e9 else 'more'} s: {int(((z < 5) | (z >= 19)).sum())} of {len(z)}, {0.3 * len(z):.1f} by chance")

print("5. other ways of the sound: starts in the window")
for name, fun in (("none", lambda s: 0.0), ("ship always 7.4 km off", lambda s: 5.0), ("ship twice as far", lambda s: 2 * way(s))):
    c = m = 0
    for tag in near:
        ev = np.array([s for _, s, ok in silences(tag) if ok])
        for b, kind in begin[tag]:
            if kind != "NS":
                for s in ev[(ev >= b) & (ev < b + 2430)] - b:
                    lag = s - fun(min(s, 2400))
                    if 0 <= lag < 2420:
                        m += 1
                        c += (lag + 1) % 20 < 6
    print(f"   {name}: {c} of {m}, {0.3 * m:.1f} by chance")
