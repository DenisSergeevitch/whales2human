"""Independent recount of the observed links and delay assignments for #3518."""
import hashlib
import re
import sys
from collections import Counter
from itertools import combinations, product

import numpy as np
from pypdf import PdfReader


def read_marks(path):
    digest = hashlib.sha256()
    rows = {f'"sw02_254{k}"'.encode(): [] for k in "abc"}
    with open(path, "rb") as f:
        for line in f:
            digest.update(line)
            if b"sw02_254" in line:
                _, time, tag, depth = line.split()
                if tag in rows:
                    rows[tag].append((float(time), float(depth) if depth != b"NA" else np.nan))
    if digest.hexdigest() != "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2":
        raise ValueError("Wrong S429C")
    times, events = {}, {}
    for tag, seconds, data in zip("abc", (40164, 37731, 38055), rows.values()):
        ts, z = np.array(data).T
        sel = np.unique(ts, return_index=True)[1]
        sel = sel[ts[sel] >= 55200 - seconds]
        t = times[tag] = ts[sel] + seconds
        idx = np.flatnonzero(np.r_[True, np.diff(t) > 300])
        good = idx[np.searchsorted(t, t[idx] + 60) >= idx + 10]
        for i in good:
            events[t[i], tag] = (z[sel[i]], t[i + 9])
    return times, events


def select(times, events):
    links = []
    for tags in combinations("abc", 2):
        pending = [e for e in sorted(events) if e[1] in tags]
        while len(pending) > 1:
            a = t, x = pending.pop(0)
            b = u, y = pending[0]
            if x == y or u > t + 600 or min(t - times[k][0] for k in tags) < 300:
                continue
            if np.any((times[y] >= t - 300) & (times[y] < t - 3)):
                continue
            pending.pop(0)
            links.append((b, a, 2 * (u - t) >= events[b][0]))
    return sorted(links)


def plot(path):
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != (
                "764f42ccabc5e98badad5d228d0218704b97c6f7f75de16ca23ab0a7522da963"):
            raise ValueError("Wrong S344L")
    stream = PdfReader(path).pages[378]["/Resources"]["/XObject"]["/Fm0"].get_data()
    series = []
    for run in re.findall(rb"(?:(?:[\d.]+ ){4}re\nf\n)+", stream)[:3]:
        values = np.fromstring(run.replace(b"re\nf", b"").decode(), sep=" ").reshape(-1, 4)
        series.append(dict(zip(values[:, 0], values[:, 1] + .5 * values[:, 3])))
    x = sorted(series[1])
    grid = np.arange(40182, 40182 + len(x) * 3, 3)
    depth = {k: (1829.88 - np.array([s.get(i, np.nan) for i in x])) * 800 / 800.33
             for k, s in zip("abc", series)}
    return grid, depth


def main(clicks, pdf):
    times, events = read_marks(clicks)
    links = select(times, events)
    grid, depth = plot(pdf)

    def shallow(t, k):
        i = np.searchsorted(grid, t, side="right") - 1
        if not 0 <= t - grid[i] < 3 or not np.isfinite(depth[k][i]):
            raise ValueError("Cannot check cue")
        return depth[k][i] < 10

    def crossing(event, level=10):
        t, k = event
        prior = grid <= t
        flat = np.flatnonzero(prior & (depth[k] < level))
        if not len(flat):
            return None
        lo = grid[flat[-1]]
        run = depth[k][prior & (grid > lo)]
        return int(lo) if len(run) and np.isfinite(run).all() else None

    chosen = {}
    print("pair, eligible by speed, L minus first (5/10/25), minus tenth, shallow")
    for b, a, ok in links:
        print(a[1] + ">" + b[1], bool(ok),
              *(f"{crossing(b, h) - a[0]:+.1f}" for h in [5, 10, 25]),
              f"{crossing(b) - events[a][1]:+.1f}", bool(shallow(a[0], b[1])))
        if ok:
            chosen.setdefault(b, a)
    print("distinct, after, stable", len(chosen),
          sum(crossing(b) > a[0] for b, a in chosen.items()),
          sum(all(crossing(b, h) > a[0] + 30 for h in [5, 10, 25])
              for b, a in chosen.items()))

    pool = {}
    for event in sorted(events):
        t = crossing(event)
        if t is None or t < 55200:
            print(event[1], "excluded", "unresolved" if t is None else "pre-cutoff")
        else:
            pool.setdefault((t, event[1]), event)
    sources = sorted(set(chosen.values()))
    if not set(sources) <= set(pool.values()):
        raise ValueError("No replacement for an ineligible target")
    choices = [[e for e in pool.values() if e[1] == a[1] and e != a] for a in sources]
    print("targets, alternatives", len(sources), list(map(len, choices)))

    def total(cues):
        return sum(int(shallow(cues[a], b[1]) and cues[a] < crossing(b))
                   for b, a in chosen.items())

    print("observed, movement alone", total({a: a[0] for a in sources}),
          total({a: crossing(a) + 3 for a in sources}))
    scores = Counter()
    for donors in product(*choices):
        if len(set(donors)) == len(donors):
            cues = {a: d[0] + (crossing(a) - crossing(d)) for a, d in zip(sources, donors)}
            scores[total(cues)] += 1
    print("joint scores", sorted(scores.items()))


if __name__ == "__main__":
    main(*sys.argv[1:])
