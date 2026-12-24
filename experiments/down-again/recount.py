"""A second count from the text of plan.md that shares no code with down_again.py. recount.py D"""
import bisect
import random
import statistics
import sys
import warnings

import numpy as np
import pandas as pd
import rdata

DATES = [{"sw03_253a": 0, "sw03_253b": 582.55, "sw03_253c": 2363.91}, {"sw18_140a": 0, "sw18_140b": 2093.46},
         {"sw19_241a": 1567067565.2, "sw19_241b": 1567071795.2}, {"sw21_215a": 0, "sw21_215b": 13570.05}]
warnings.filterwarnings("ignore")
frame = pd.read_csv(sys.argv[1] + "/clall.txt", sep=r"\s+", header=0, names=["n", "sec", "tag", "z"], engine="c")
norway = rdata.read_rda(sys.argv[1] + "/Supplementary_data.Rdata")


def tag_of(name, origin):
    q = frame[frame.tag == name].drop_duplicates("sec").sort_values("sec")
    t, z = q.sec.tolist(), q.z.tolist()
    usual = [i for i in range(len(t)) if (i == 0 or t[i] - t[i - 1] > .2) and (i == len(t) - 1 or t[i + 1] - t[i] > .2)]
    runs, now = [], [usual[0]]
    for a, b in zip(usual, usual[1:]):
        if t[b] - t[a] >= 480:
            runs.append(now)
            now = []
        now.append(b)
    runs.append(now)
    hunts = []
    for n, x in enumerate(runs):
        a, b = t[x[0]], t[x[-1]]
        if b - a >= 600 and statistics.median(z[i] for i in x) >= 200:
            hunts.append((a, b, (n > 0 or a >= 480) and n < len(runs) - 1))
    fast, i = [], 0
    while i < len(t) - 1:
        j = i
        while j < len(t) - 1 and t[j + 1] - t[j] < .1:
            j += 1
        if j - i >= 10:
            if fast and t[i] - fast[-1][1] <= 1:
                fast[-1][1] = t[j]
            else:
                fast.append([t[i], t[j]])
        i = max(j, i + 1)
    base = None
    if name.startswith("sw19"):
        m = norway["mtab"]
        k = (m["ind"].astype(str) == name).to_numpy()
        base = list(zip(m["datetime"].to_numpy(float)[k] - origin, np.asarray(norway["fitBool_baseline"], bool)[k]))
    return dict(name=name, o=origin, hunts=hunts, buzz=fast, t=[t[i] for i in usual], base=base)


def twice(x, y):
    """times of x whose run of four gaps is repeated by y to 2 ms within 2.5 s"""
    a, b, hit = x["t"], [v + y["o"] - x["o"] for v in y["t"]], set()
    for i in range(len(a) - 4):
        for j in range(bisect.bisect_left(b, a[i] - 2.5), len(b) - 4):
            if b[j] >= a[i] + 2.5:
                break
            if all(abs(a[i + q + 1] - a[i + q] - b[j + q + 1] + b[j + q]) < .002 for q in range(4)):
                hit.update(a[i:i + 5])
    return hit


def news(w, low, high):
    step = lambda h, n: max(0, min(h[1], h[0] + 300 * (n + 1)) - h[0] - 300 * n)
    seconds = extra = 0
    for h in w["hunts"]:
        lo, hi = max(low, h[0]), min(high, h[1])
        if hi <= lo:
            continue
        rest = [g for g in w["hunts"] if g is not h]
        steps = range(1 + int(max(g[1] - g[0] for g in w["hunts"] + [h]) // 300))
        time = [sum(step(g, n) for g in rest) for n in steps]
        count = [sum(g[0] + 300 * n <= b[0] < g[0] + 300 * (n + 1) for g in rest if step(g, n) > 0 for b in w["buzz"]) for n in steps]
        for n in steps:
            here = max(0, min(h[0] + 300 * (n + 1), hi) - max(h[0] + 300 * n, lo))
            extra -= here * (count[n] / time[n] if time[n] >= 300 else sum(count) / sum(time))
        extra += sum(b[0] >= lo and b[1] <= hi for b in w["buzz"])
        seconds += hi - lo
    return extra / seconds * 600 if seconds >= 600 else None


rows = []
for day in DATES:
    tags = [tag_of(*x) for x in day.items()]
    for w in tags:
        double = sorted(set().union(*(twice(w, v) for v in tags if v is not w)))
        got = []
        for h, nxt in zip(w["hunts"], w["hunts"][1:]):
            near = bisect.bisect(double, h[1] - 60) < bisect.bisect_left(double, h[1] + 60)
            if not h[2] or h[1] - h[0] > 4200 or near:
                continue
            if w["base"]:
                flags = [ok for m, ok in w["base"] if h[0] - 60 < m < min(nxt[0], h[1] + 3600)]
                if not flags or not all(flags):
                    continue
            low, high = max(h[0], h[1] - 2400), h[1] - 5
            heard = [news(v, low + w["o"] - v["o"], high + w["o"] - v["o"]) for v in tags if v is not w]
            heard = [x for x in heard if x is not None]
            if heard:
                got.append([sum(heard) / len(heard), news(w, *h[:2]), (h[1] - h[0]) / 60, np.log(min(nxt[0] - h[1], 3600) / 60)])
        if len(got) >= 3:
            rows.append(np.array(got) - np.mean(got, 0))


def slope(parts):
    x = np.concatenate(parts)
    beta, left = np.linalg.lstsq(x[:, :3], x[:, 3], rcond=None)[:2]
    return beta[0], beta[0] / np.sqrt(np.linalg.inv(x[:, :3].T @ x[:, :3])[0, 0] * left[0])


random.seed(5)
real, null = slope(rows), []
for _ in range(4999):
    null.append(slope([np.c_[p[:, :1], p[random.sample(range(len(p)), len(p)), 1:]] for p in rows])[1])
sd = np.concatenate(rows)[:, 0].std()
print(f"{sum(map(len, rows))} hunts of {len(rows)} listeners, slope {real[0]:+.4f} log units per buzz in ten minutes, pause {np.exp(real[0] * sd) - 1:+.1%} per usual spread,"
      f" p shorter {(1 + sum(t <= real[1] for t in null)) / 5000:.3f}")
