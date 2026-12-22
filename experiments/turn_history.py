"""Calibrate recent motion on seven earlier tags. See turn-history-plan.md."""
import argparse
import csv
from dataclasses import replace
from pathlib import Path
from runpy import run_path

import numpy as np

HERE = Path(__file__).resolve().parent
PATH = run_path(str(HERE / "turn_path.py"))
CREDIT = run_path(str(HERE / "turn_credit.py"))
TICK = PATH["TICK"]


def design(root, marks, tag, ticks):
    """Keep matching features separate from follow-up. Times in 0.1 s ticks."""
    x = PATH["sensors"](root, tag)
    x[:, 2] *= -1
    if ticks is None:
        ticks = np.arange(100, len(x), 100)
    ticks = ticks[(ticks >= 40) & (ticks+40 < len(x))]
    w = x[ticks[:, None] + np.arange(-40, 41)]
    ok = np.isfinite(w).all((1, 2))
    w, ticks = w[ok], ticks[ok]
    features = [np.ones(len(w)), w[:, 40, 0]/10, (w[:, 40, 0]-w[:, 0, 0])/2]
    for i in (0, 20):
        features.extend(np.log1p(PATH["measure"](w[:, i:i+21, 1:])[:, :2]).T)
    t = ticks*TICK
    for voice in ("1.0", "0.0"):
        events = np.array(sorted(m.t for m in marks if m.tag == tag and m.voice == voice),
                          dtype=np.int64)
        lo = events.searchsorted(t-40*TICK)
        before = events.searchsorted(t)
        # A sentinel saturates the 60 s cap for an absent history.
        last = np.r_[-600*TICK, events][before]
        if voice == "1.0":
            features.append(before > lo)
        else:
            eligible = events.searchsorted(t+TICK) == lo
        features.append(np.minimum(1., (t-last)/(600*TICK)))
    y = PATH["measure"](w[:, 60:81, 1:])[:, 0]
    return ticks, np.column_stack(features), np.log1p(y), eligible


def calibrate(root, marks):
    blocks = []
    for short in PATH["TAGS"][:7]:
        _, z, y, ok = design(root, marks, "sw"+short, None)
        print("fit", short, "finite, usable", len(z), ok.sum())
        if not ok.any():
            raise ValueError("No training anchors")
        blocks.append(np.column_stack([z[ok], y[ok]])/np.sqrt(ok.sum()))
    a = np.vstack(blocks)
    beta, _, rank, _ = np.linalg.lstsq(a[:, :-1], a[:, -1], rcond=None)
    if rank != len(beta):
        raise ValueError("Inconclusive fit")
    print("coefficients", beta)
    return beta


def triples(root, marks, beta, tag, panel):
    lags = np.r_[0, 6, PATH["LAGS"]]*10
    offsets = np.array([tick-lags for _, tick, _, _, _ in panel])
    ticks, z, y, ok = design(root, marks, tag, np.unique(offsets))
    index = dict(zip(ticks, range(len(ticks))))
    pred = np.maximum(0., z @ beta)
    loss = (y-pred)**2
    gain = loss - (y-np.log1p(.9*np.expm1(pred)))**2
    rows = []
    for (line, u, group, actual, base), choices in zip(panel, offsets):
        a, b, *near = [index.get(t) for t in choices]
        usable = [i for i in near if i is not None and ok[i]]
        if a is None or b is None or not usable:
            print("missing", tag, line, group, a is None, b is None, len(usable))
            continue
        if float(f"{np.expm1(y[a]):.6f}") != actual:
            raise ValueError(f"Path discrepancy at {line}")
        dist = abs(z[usable]-z[a]).sum(axis=1).round(8)
        c = usable[dist.argmin()]
        recent = z[a, 5]
        scores = [gain[a], gain[c], gain[b], loss[a], loss[a]-gain[a],
                  (y[a]-np.log1p(base))**2, (y[a]-recent)**2,
                  (y[a]-np.log1p(.9*np.expm1(recent)))**2]
        rows.append((u, ticks[c], line, group, scores))
    return sorted(rows)


def disjoint(rows):
    kept, used = [], []
    for row in rows:
        t, other = row[:2]
        centers = (t, t-60, other)
        if all(abs(u-v) > 80 for u in centers for v in used):
            kept.append(row)
            used.extend(centers)
    return kept


def margin(g):
    return g[0]-max(0., g[1], g[2])


def report(label, days):
    print(label, "G: call, control, early. Loss: fitted, cut, matched, recent, recent cut")
    summary = []
    for tag, rows in days.items():
        if not rows:
            print("empty", tag)
            continue
        summary.append(np.mean([r[4] for r in rows], axis=0))
        print(tag, "n, distinct controls", len(rows), len({r[1] for r in rows}),
              *summary[-1].round(8))
        for r in (min(rows, key=lambda r: r[4][0]), max(rows, key=lambda r: r[4][0])):
            print("line, lag s, gain", r[2], (r[0]-r[1])//10, r[4][0])
    n = sum(map(len, days.values()))
    if len(summary) != 4 or n < 20:
        print("inconclusive", n)
        return
    avg = np.mean(summary, axis=0)
    omit = [margin(np.delete(summary, i, axis=0).mean(axis=0)) for i in range(4)]
    print("equal dates", n, *avg.round(9))
    print("margin, omit each", margin(avg), *omit)
    print("passes", bool(min(margin(avg), *omit) > 0 and avg[4] < avg[6]))


def main(root, cases, details, floor_history):
    table = root/"S19A/retag.csv"
    marks = list(PATH["calls"](table))
    if floor_history:
        marks = [replace(m, t=m.t//TICK*TICK) for m in marks]
    groups = {i: g for i, _, g, _, _ in CREDIT["credits"](table, cases)}
    panel = {t: [] for t in sorted(CREDIT["LATER"]-{"sw091a"})}
    for r in csv.reader(cases.read_text().splitlines(), delimiter="\t"):
        if r[1] in panel:
            i = int(r[0])
            panel[r[1]].append((i, int(r[2]), groups[i], float(r[5]), float(r[6])))
    beta = calibrate(root, marks)
    full = {t: triples(root, marks, beta, t, rows) for t, rows in panel.items()}
    filtered = {t: [r for r in rows if r[3] != "near"] for t, rows in full.items()}
    if details:
        print("case: line, tag, pulse group, control lag s, call G, control G, early G")
        for tag, rows in full.items():
            for u, c, line, group, scores in rows:
                print("case", line, tag, group, (u-c)//10, *scores[:3])
    report("filtered", filtered)
    report("full", full)
    report("disjoint", {t: disjoint(rows) for t, rows in filtered.items()})


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("cases", type=Path)
    p.add_argument("--details", action="store_true")
    p.add_argument("--floor-history", action="store_true", help="Reproduce first verifier")
    args = p.parse_args()
    main(args.root, args.cases, args.details, args.floor_history)
