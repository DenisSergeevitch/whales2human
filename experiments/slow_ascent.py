"""T01 #378. Test a five-minute change after slow clicks on a different tag."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

import numpy as np

from .slow_clock import AXES, locate, read

# Table 1, Teloni et al. (2008). Only differences enter.
ON = {"a": 13*3600+5*60+47, "b": 14*3600+43*60+15, "c": 16*3600+57*60+12}
SCALE = np.array([200, 30, 60, 120])


def features(series, t):
    z = series[t][0]
    return np.array([z, *(z-series[t-k][0] for k in (1, 2, 5))])/SCALE


def present(series, t, follow=0):
    return all(k in series and np.isfinite(series[k][0]) for k in range(t-5, t+follow+1))


def training(data):
    train = []
    for tag, series in data.items():
        if tag in AXES:
            continue
        for t, (z, _) in series.items():
            if present(series, t, 5) and all(series[k][1] == "Baseline" for k in range(t-5, t+6)):
                train.append((features(series, t), series[t+5][0]-z))
    print("outside-date baseline training minutes", len(train))
    return np.stack([x for x, _ in train]), np.array([v for _, v in train])


def opportunities(a, b, data, flat):
    d, e = data[a], data[b]
    found, excluded = {}, {}
    for t, (z, state) in e.items():
        u = (t*60+ON[b]-ON[a])//60
        if not present(e, t, 5):
            excluded[t] = "B coverage"
        elif z < 30:
            excluded[t] = "B shallow"
        elif flat and e[t-1][0]-z >= 20:
            excluded[t] = "already rising"
        elif not present(d, u):
            excluded[t] = "A coverage"
        elif a == "c" and u*60 >= 7246 and (u-5)*60 <= 8976:
            excluded[t] = "audio gap"
        else:
            found[t] = (np.r_[features(e, t), features(d, u)], (state, d[u][1]))
    return found, excluded


def controls(options, t, triggers):
    x, status = options[t]
    pairs = ((np.sum((x-y)**2), s) for s, (y, q) in options.items()
             if status == q and min(abs(s-k) for k in triggers) > 10)
    take = []
    for _, s in sorted(pairs):
        if all(abs(s-u) >= 5 for u in take):
            take.append(s)
            if len(take) == 5:
                break
    return take


def prediction(series, t, train):
    z, end = series[t][0], series[t+5][0]
    X, y = train
    nearest = np.argsort(((X-features(series, t))**2).sum(axis=1), kind="stable")[:30]
    prior = max(0., z+y[nearest].mean())
    up = max(0., prior-30)
    def gain(p):
        return abs(p-end)-abs(max(0., p-30)-end)
    values = np.array([abs(prior-end), abs(up-end), gain(prior), abs(z-end), gain(z)])
    return values, np.array([z, series[t-1][0], prior, up, end])


def summary(label, scores):
    groups = defaultdict(list)
    for (a, x, _), v in scores.items():
        groups[a, x].append(v)
    by_group = {k: np.mean(rows, axis=0) for k, rows in groups.items()}
    avg = np.mean(list(by_group.values()), axis=0) if groups else np.array([])
    print(label, len(scores), "cases", len(groups), "groups", avg.round(4))
    return by_group


def run(marks, data, train, pixels=0, lag=0, flat=False, details=False):
    key = f"pixels={pixels} lag={lag} flat={flat}"
    raw, matched, reasons = {}, {}, Counter()
    for a in AXES:
        for b in AXES:
            if a == b:
                continue
            choices, missing = opportunities(a, b, data, flat)
            times = [(x, s+pixels*width) for x, s, width in marks[a]]
            issue = [int(np.ceil((ON[a]+s+120+lag-ON[b])/60)) for x, s in times]
            for t, (x, s) in zip(issue, times):
                why = missing.get(t, "B outside")
                if not min(data[a])*60 <= s <= max(data[a])*60:
                    why = "A mark outside"
                elif t in choices:
                    idx = (a, x, b)
                    before, steps = prediction(data[b], t, train)
                    raw[idx] = before
                    c = controls(choices, t, issue)
                    if len(c) == 5:
                        v = mean(prediction(data[b], k, train)[0][2] for k in c)
                        matched[idx] = np.r_[before, v, before[2]-v]
                    why = "matched" if len(c) == 5 else "few controls"
                    if details:
                        print("case", pixels, a, x, b, t, *steps.round(3), choices[t][1],
                              c, matched[idx][-2:].round(3) if idx in matched else "-")
                if details and why not in ("matched", "few controls"):
                    print("exclude", pixels, a, x, b, t, why)
                reasons[why] += 1
    print(key, dict(reasons))
    summary("raw", raw)
    groups = summary("matched", matched)
    if details and len(groups) > 1:
        for drop in AXES:
            summary(f"omit {drop}", {k: v for k, v in matched.items() if k[0] != drop})
        leave = [np.mean([v for k, v in groups.items() if k != d], axis=0) for d in groups]
        print("omit one group min/max", np.min(leave, axis=0).round(3), np.max(leave, axis=0).round(3))
    return matched


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    rgb, data = read(parser.parse_args().folder)
    marks = locate(rgb, data)
    train = training(data)
    first = run(marks, data, train, details=True)
    for delay in (-60, 60, 300):
        run(marks, data, train, lag=delay)
    for px in range(1, 8):
        last = run(marks, data, train, pixels=px, details=px == 7)
    for cases in (first, last):
        summary("common recipients", {k: cases[k] for k in first.keys() & last.keys()})
    for px in (0, 7):
        run(marks, data, train, pixels=px, flat=True)


if __name__ == "__main__":
    main()
