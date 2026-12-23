"""Recount groups with Pillow and pypdf. Rebuild decisions from the B grid."""
import argparse
import csv
from collections import defaultdict
from datetime import timedelta
from fractions import Fraction
from pathlib import Path
from statistics import mean

import numpy as np
from pypdf import PdfReader
from scipy.spatial.distance import cdist

START = dict(a=timedelta(hours=13, minutes=5, seconds=47).seconds,
             b=timedelta(hours=14, minutes=43, seconds=15).seconds,
             c=timedelta(hours=16, minutes=57, seconds=12).seconds)


def patches(folder):
    im = PdfReader(folder / "slow.pdf").pages[3].images[0].image.convert("RGB")
    assert im.size == (2105, 1766)
    for a, left, top, hours in [('a', 1161, 51, 20), ('b', 86, 657, 14), ('c', 1161, 628, 14)]:
        last = -100
        xs = []
        for x in range(left, left+928):
            for y in range(top, top+100):
                r, g, b = im.getpixel((x, y))
                if min(r-g, r-b) > 60:
                    if x-last >= 6:
                        xs.append(x)
                    last = x
                    break
        print("image", a, xs)
        yield a, (xs, left, Fraction(3600*hours, 928))


def grid(folder):
    d, q = defaultdict(dict), defaultdict(dict)
    with (folder / "spermwhale_sonar_state_series.csv").open(newline="") as stream:
        for r in csv.DictReader(stream):
            tag = r["tagid"].removeprefix("sw05_199")
            t = int(round(float(r["sfromtot"])))
            d[tag][t] = float(r["depth"])
            q[tag][t] = r["experiment"]
    x, train, delta = defaultdict(dict), [], []
    for k, z in d.items():
        for t in z:
            if all(t-i*60 in z for i in range(6)):
                v = [z[t]/200, (z[t]-z[t-60])/30, (z[t]-z[t-120])/60, (z[t]-z[t-300])/120]
                x[k][t] = v
                if k not in START and all(q[k].get(t+i*60) == "Baseline" for i in range(-5, 6)):
                    train.append(v)
                    delta.append(z[t+300]-z[t])
    return d, q, x, np.array(train), np.array(delta)


def recount(marks, data, px, extra):
    d, q, x, train, delta = data
    rows, pool, used = {}, [], set()
    for b in START:
        for a in START.keys()-{b}:
            xs, left, width = marks[a]
            deadlines = {c: (c+px-left)*width+120+START[a]-START[b] for c in xs}
            audit, options, status = {}, {}, {}
            for t, v in x[b].items():
                if d[b][t] < 30 or t+300 not in x[b]:
                    continue
                u = max((i for i in x[a] if START[a]+i <= START[b]+t), default=None)
                if u is None or t+START[b]-u-START[a] >= 60:
                    continue
                # 02:00:46 on three candidate time bases
                bases = [7246, 86400+7246-START[a], 93600+7246-START[a]]
                if a == 'c' and any(s <= u <= s+1730+300 for s in bases[:3 if extra else 1]):
                    continue
                status[t] = q[b][t], q[a][u]
                options[t] = v+x[a][u]
                for col, at in deadlines.items():
                    if t-60 < at <= t:
                        audit[t] = col
            for t, col in audit.items():
                ok = [s for s in options if status[s] == status[t] and
                      all(abs(s-60*(-(-v//60))) > 600 for v in deadlines.values())]
                if not ok:
                    continue
                dist = cdist([options[t]], [options[s] for s in ok], metric='sqeuclidean')[0]
                times = [t]
                for i in np.argsort(dist, kind="stable"):
                    if all(abs(ok[i]-s) >= 300 for s in times):
                        times.append(ok[i])
                    if len(times) == 6:
                        break
                if len(times) < 6:
                    continue
                near = cdist([x[b][s] for s in times], train, metric='sqeuclidean')
                shifts = delta[np.argsort(near, axis=1, kind='stable')[:, :30]].mean(1)
                f = np.maximum(0, [d[b][s] for s in times]+shifts)
                y = np.array([d[b][s+300] for s in times])
                savings = abs(f-y)-abs(np.maximum(0, f-30)-y)
                rows[a, col, b] = (f[0], y[0], mean(savings[1:]))
                pool.extend((a, b, j) for j in times[1:])
                used.add((b, t))
    return rows, len(set(pool)), len(used)


def check(folder, log):
    marks, data = dict(patches(folder)), grid(folder)
    for px in (0, 6, 7):
        rows, distinct, targets = recount(marks, data, px, False)
        alternate, _, _ = recount(marks, data, px, True)
        if px != 6:
            saved = {}
            for line in log.read_text().splitlines():
                if line.startswith(f"case {px} ") and not line.endswith(" -"):
                    _, _, a, col, b, t, z, v, f, updated, y, *_ = line.split()
                    saved[a, int(col), b] = float(f), float(y)
            assert saved.keys() == rows.keys()
            for k, v in saved.items():
                assert np.allclose(v, rows[k][:2], rtol=0, atol=.00051)
        grouped = defaultdict(list)
        for k, r in rows.items():
            grouped[k[:2]].append(r)
        def error(amount):
            return mean(mean(abs(max(f-amount, 0)-y) for f, y, _ in g) for g in grouped.values())
        knots = {0} | {v for f, y, _ in rows.values() for v in (f, f-y) if v >= 0}
        best, adjust = min((error(k), k) for k in knots)
        ctrl = mean(mean(r[2] for r in g) for g in grouped.values())
        print("delay, groups, rows, distinct targets and pair-controls", px,
              len(grouped), len(rows), targets, distinct)
        print("base, up, control saving, best decrease, saving",
              np.round([error(0), error(30), ctrl, adjust, error(0)-best], 5))
        print("other gap clocks", len(alternate), "matched, changed rows",
              sum(rows.get(k) != alternate.get(k) for k in rows.keys() | alternate.keys()))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("log", type=Path)
    args = p.parse_args()
    check(args.folder, args.log)
