#!/usr/bin/env python3
"""A second program for plan.md, written from its text. It shares only the reading of the depth files (tools/s06.py) with turns.py.

    python3 second.py S19A.csv S06          what the moment alone foretells at the calls. Nothing after a real call is read
    python3 second.py S19A.csv S06 score    the same and what was seen
"""
import csv, math, pathlib, sys
if "--help" in sys.argv or len(sys.argv) < 3: raise SystemExit(__doc__)
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools")); from s06 import loadmat
rows = {}
for r in csv.DictReader(open(sys.argv[1], encoding="utf-8-sig", newline="")):
    rows.setdefault(r["Tag"].strip()[2:], []).append((float(r["TsTo"]), float(r["TsTo"]) + float(r["Duration"]), r["Focal"].strip()[:1] == "1"))
M = []                                              # every second of every record that rule 2 can place: tag, day, cycle, second, point, age, depth, quiet?, net way or nan
C = []                                              # the calls: tag, day, cycle, second, point, age, depth, own?
for file in sorted(pathlib.Path(sys.argv[2]).glob("sw1[456]_*prh*.mat")):
    name = file.name.split("prh")[0]; day, key = name.split("_"); day, date = name[:8], key
    if key not in rows: continue
    m = loadmat(file, variable_names=["p", "fs"], repair=("faults", "end")); fs = float(m["fs"].squeeze()); raw = m["p"].squeeze().astype(float)
    z = np.array([raw[int(round(t * fs))] for t in range(int((len(raw) - 1) / fs))])
    if key == "106a": z = z[:30625]
    if key == "078c": z = z[:16346]
    n = len(z); top = z <= 22.5; before = np.maximum.accumulate(np.where(top, np.arange(n), 0))                  # last second at the surface, up to now
    runs = np.flatnonzero(np.diff(np.r_[0, (~top).astype(int), 0])).reshape(-1, 2); dives = [(a, b) for a, b in runs if z[a:b].max() >= 200]     # under the surface from a to b - 1, and deep
    hit = np.full(n, n); up = np.full(n, -1); cyc = np.full(n, -1); deep = np.zeros(n, bool)
    for a, b in dives: first = a + int(np.argmax(z[a:b] >= 200)); deep[first:b] = True
    for k, (a, b) in enumerate(dives):
        if b < n: up[b:] = b; cyc[b:] = k
    way60 = np.r_[z[:60] - z[0], z[60:] - z[:-60]]; point = np.where(deep, np.where(way60 <= -13.5, "rises", np.where(way60 >= 13.5, "sinks", "level")), np.where(up < 0, "", np.where(top, "top", "under"))); age = np.where(deep, np.arange(n) - before, np.arange(n) - up)
    ends = np.array(sorted(b for _, b, _ in rows[key] if b < n)); latest = np.array([ends[k - 1] if (k := np.searchsorted(ends, t, side="right")) else 0. for t in range(n)]); latest = np.maximum.accumulate(latest)
    N = n - 1080; net = np.full(n, np.nan)
    if N > 0:
        s = [z[360 + 60 * (k + 1):360 + 60 * (k + 1) + N] - z[360 + 60 * k:360 + 60 * k + N] for k in range(12)]; net[:N] = np.mean([(d >= 13.5) * 1. - (d <= -13.5) * 1. for d in s], axis=0)
    M += [(name, day, cyc[t], t, point[t], age[t], z[t], t - latest[t] >= 1800, net[t]) for t in range(max(N, 0)) if point[t]]
    last = 0.
    for a, b, own in sorted(r for r in rows[key] if r[1] < n):
        t = math.ceil(b)
        if a - last >= 1800 and t < N and point[t]: C.append((name, day, cyc[t], t, point[t], age[t], z[t], own))
        last = max(last, b)
tag, day, cyc, sec, point, age, depth, quiet, net = (np.array(c) for c in zip(*M)); at = {(a, b): k for k, (a, b) in enumerate(zip(tag, sec))}
for own, name in ((True, "1. the caller"), (False, "2. a whale whose tag recorded the call")):
    by = {}
    for g, d, c, t, w, a, h, mine in C:
        if mine != own: continue
        ok = quiet & (point == w) & ~((day == d) & (tag != g)) & ~((tag == g) & ((cyc == c) | (np.abs(sec - t) < 3240)))
        if w != "top": ok &= np.abs(depth - h) <= max(25, .15 * h)
        old = w in ("top", "under") and a >= 1200
        if old: ok &= age >= 1200
        else: ok &= np.abs(age - a) <= {"top": 60, "under": 300}.get(str(w), 600); ok &= age < 1200 if w in ("top", "under") else True
        k = np.flatnonzero(ok); cells = {}
        for i in k: cells.setdefault((tag[i], cyc[i]), []).append(i)
        if len(cells) < 10: continue
        after = [net[v[::60]].mean() if old else net[min(v, key=lambda i: (abs(age[i] - a), sec[i]))] for v in cells.values()]; by.setdefault(str(d), []).append((net[at[g, t]] if sys.argv[3:] == ["score"] else np.nan, np.mean(after), net[[i for v in cells.values() for i in v[::60]]].mean()))
    e = np.array([np.mean(v, axis=0) for v in by.values()]).mean(0); print(f"{name}: {sum(map(len, by.values()))} calls on {len(by)} days, foretold {e[1]:+.4f}, with every minute alike {e[2]:+.4f}" + ("" if np.isnan(e[0]) else f", seen {e[0]:+.4f}, more by {e[0] - e[1]:+.4f} and {e[0] - e[2]:+.4f}"))
