import argparse
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from itertools import takewhile
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "incoming"))
from score import DEV, LATER, calls_by_tag, past, sensors


@dataclass
class Case:
    tag: str
    wearer: str
    row: int
    rec: str
    count: int
    start_row: int
    start: float
    turn: float
    outcome: int
    prior: float
    covered: bool
    x: list


def angle(a, b):
    return np.degrees(np.arccos(np.clip(np.dot(a, b), -1, 1)))


def race(c, u, offset, seq, starts, disputed, fs, values, n, wearer):
    sample = int((u + offset) * fs)
    if sample < 0 or int((u + offset + 4) * fs) >= len(values):
        return "coverage"
    w = values[[int((u + offset + D(i) / 10) * fs) for i in range(-80, 41)]]
    if not np.isfinite(w).all():
        return "coverage"
    _, head, pitch, _ = w.T
    axis = np.column_stack((np.cos(pitch) * np.cos(head), np.cos(pitch) * np.sin(head),
                            np.sin(pitch)))
    crosses = np.flatnonzero(angle(axis[81:], axis[80]) >= 10)
    turn = D(int(crosses[0]) + 1) / 10 if len(crosses) else D("Infinity")
    future = [a for a in seq if a.rec == c.rec and a.t > u]
    first = next((a for a in future if not a.other and a.t <= u + 4), None)
    if first and first.row in disputed:
        return "credit"
    start = first.t - u if first else D("Infinity")
    if first and start == turn:
        return "tie"
    d, _, p, r = w[80]
    x = [d, p, np.sin(r), np.cos(r), d-w[60, 0], d-w[0, 0]]
    x.extend(angle(axis[i], axis[i+10]) for i in range(40, 80, 10))
    x.extend(past(starts, u - D(".5")))
    x.append(float(c.gaps[0]))
    return Case(c.tag, wearer, c.row, c.rec, n, first.row if first else 0,
                float(start), float(turn), int(start < turn), angle(axis[70], axis[80]),
                any(a.t >= u + 4 for a in future), x)


def collect(root):
    tags = DEV + LATER
    calls, ids, disputed = calls_by_tag(root, tags)
    variants = defaultdict(list)
    for tag in tags:
        fs, values = sensors(root, tag)
        seq = sorted(calls[tag], key=lambda a: (a.t, a.row))
        starts = [[a.t for a in seq if a.other == role and a.row not in disputed]
                  for role in (False, True)]
        clicks = {}
        for a in seq:
            times = [a.t]
            for gap in takewhile(lambda x: x > 0, a.gaps):
                times.append(times[-1] + gap)
            clicks[a.row] = times
        marks = sorted((t, i) for i, times in clicks.items() for t in times)
        stats = Counter(rows=len(seq), marks=len(marks), records=len({a.rec for a in seq}),
                        disputed=sum(a.row in disputed for a in seq))
        ready = D("-Infinity")
        for c in seq:
            t, u = c.t, c.t + D(".5")
            n = sum(v <= u for v in clicks[c.row])
            if not c.other:
                stats["own"] += 1
            elif n < 2:
                stats["short"] += 1
            elif any(i != c.row and t - D(".5") <= v <= u for v, i in marks):
                stats["overlap"] += 1
            elif t < ready:
                stats["lock"] += 1
            elif u < 14 or int(u*fs) >= len(values) or not np.isfinite(
                    values[int((u-14)*fs):int(u*fs)+1]).all():
                stats["history"] += 1
            else:
                ready = t + D("4.5")
                for name, shift, offset in (("primary", 0, "0"), ("before", -6, "0"),
                                            ("minus", 0, "-.2"), ("plus", 0, ".2")):
                    case = race(c, u+shift, D(offset), seq, starts, disputed, fs, values, n, ids[tag])
                    if isinstance(case, str):
                        stats[name + "_" + case] += 1
                    else:
                        stats[name] += 1
                        variants[name].append(case)
        print(tag, "Hz", fs, dict(stats))
    return variants


def neighbors(cases, x):
    tags = np.array([a.tag for a in cases])
    ids = np.array([a.wearer for a in cases])
    rows = np.array([a.row for a in cases])
    out = np.empty((len(x), 30), int)
    for tag in np.unique(tags):
        test = tags == tag
        train = np.flatnonzero(np.isin(tags, DEV) & (ids != ids[test][0]))
        train = train[np.argsort(rows[train])]
        if len(train) < 30:
            raise ValueError(f"Too few neighbours for {tag}")
        keep = np.ptp(x[train], axis=0) > 0
        z = x[:, keep] / np.std(x[train][:, keep], axis=0)
        distances = cdist(z[test], z[train], "sqeuclidean")
        out[test] = train[np.argsort(distances, kind="stable")[:, :30]]
    return out


def evaluate(cases, name, writer):
    x = np.array([a.x for a in cases])
    y = np.array([a.outcome for a in cases])
    dense = np.array([int(a.count >= 4) for a in cases])
    tags = np.array([a.tag for a in cases])
    h = (1 + y[neighbors(cases, x[:, :12])].sum(1)) / 32
    peers = neighbors(cases, x)
    p = (1 + y[peers].sum(1)) / 32

    def change(flags):
        return p * (1-p) * (flags - flags[peers].mean(1))

    step = change(dense)
    f = p + .5*step
    losses = (np.stack([h, p, f, p-.5*step], axis=1) - y[:, None])**2
    gain = losses[:, 1] - losses[:, 2]
    print(name, "H C F opposite | C-F")
    for i, a in enumerate(cases):
        if writer:
            writer.writerow([name, a.tag, a.row, a.rec, a.count, a.start_row, a.start, a.turn,
                             a.outcome, a.prior, int(a.covered), h[i], p[i], f[i], gain[i],
                             int((f[i] >= .5) != y[i])])
    groups = defaultdict(list)
    for i, a in enumerate(cases):
        groups[a.tag, a.rec].append(i)
    for panel, dates in (("dev", DEV), ("later", LATER)):
        tests = [tags == t for t in dates if t in tags]
        mask = np.isin(tags, dates)

        def score(m):
            return np.r_[losses[m].mean(0), gain[m].mean()]

        def counts(m):
            return [m.sum(), dense[m].sum(), y[m].sum(), (dense[m]*y[m]).sum(),
                    (gain[m] > 0).sum(), (gain[m] < 0).sum(), ((f[m] >= .5) != y[m]).sum()]

        print(panel, counts(mask), np.mean([score(m) for m in tests], axis=0))
        if name != "primary":
            continue
        for m in tests:
            print(tags[m][0], counts(m), score(m))
        d = np.array([gain[m].mean() for m in tests])
        print("omit", (d.sum()-d)/(len(d)-1), "interval", np.quantile(
            np.random.default_rng(41).choice(d, (20000, len(d))).mean(1), [.025, .975]))
        for label, rows in (("covered", [a.covered for a in cases]),
                            ("steady", [a.prior <= 5 for a in cases]),
                            ("both", [max(a.start, a.turn) <= 4 for a in cases])):
            kept = [m & rows for m in tests if (m & rows).any()]
            if kept:
                print(label, len(kept), counts(mask & rows), np.mean([score(m) for m in kept], 0))
            else:
                print(label, "no cases")
        w = sum(m/m.sum() for m in tests)/len(tests)
        linear, square = 2*w @ ((y-p)*step), w @ (step**2)
        k = np.clip(linear/(2*square), 0, 1) if square else 0
        print("linear square k max", linear, square, k, k*linear-k*k*square)
        blocks = [np.array(groups[key]) for key in sorted(groups)
                  if key[0] in DEV or panel == "later"]
        rng = np.random.default_rng(42)
        tail = 0
        shifted = dense.copy()
        for _ in range(999):
            for g in blocks:
                shifted[g] = np.roll(dense[g], rng.integers(len(g)))
            alt = p + .5*change(shifted)
            tail += w @ ((alt-y)**2 - (f-y)**2) <= 1e-12
        print("rotations", len(blocks), sum(np.ptp(dense[g]) > 0 for g in blocks),
              "add-one", (1+tail)/1000)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("--rows", type=Path)
    args = parser.parse_args()
    np.set_printoptions(precision=9)
    variants = collect(args.data)
    if args.rows:
        with args.rows.open("x", newline="") as out:
            writer = csv.writer(out)
            writer.writerow("run tag row rec clicks brow delay turn y prior covered H C F gain miss".split())
            for name, cases in variants.items():
                evaluate(cases, name, writer)
    else:
        for name, cases in variants.items():
            evaluate(cases, name, None)


if __name__ == "__main__":
    main()
