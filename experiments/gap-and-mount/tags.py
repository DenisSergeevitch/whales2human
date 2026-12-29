"""T-3858. Motion around missing marks, and changes between dives."""
from collections import Counter, defaultdict
from itertools import product
from math import sqrt
from pathlib import Path
from statistics import mean
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import windows


def angle(a, b):
    assert (np.linalg.norm(a, axis=-1) > 0).all() and (np.linalg.norm(b, axis=-1) > 0).all()
    return np.degrees(np.arctan2(np.linalg.norm(np.cross(a, b), axis=-1), (a*b).sum(axis=-1)))


def measures(a, p, i):
    def depth(index):
        return p[index[:, None] + np.arange(-5, 6)].mean(1)

    def bend(j):
        return abs(depth(j+50) - 2*depth(j) + depth(j-50))/5

    def turn(j):
        before = a[j[:, None] + np.arange(-50, -29)].mean(1)
        after = a[j[:, None] + np.arange(30, 51)].mean(1)
        return angle(before, after)

    return (depth(i-50)-depth(i-100))/5, np.array(
        [bend(i), bend(i-200), turn(i), turn(i-200), bend(i-10), bend(i+10)]).T


def compare(rows, name, primary=False, detail=False):
    if not rows:
        print(name, "no comparisons")
        return
    by_date, groups = defaultdict(list), defaultdict(list)
    for tag, values in rows:
        by_date[tag[:3]].append(values)
    for day, obs in sorted(by_date.items()):
        avg = np.mean(obs, axis=0)
        groups[{"091": "090", "100": "097"}.get(day, day)].append(avg)
        if detail:
            print("date", day, len(obs), fmt(avg))
    g = np.array([np.mean(vals, axis=0) for vals in groups.values()])
    avg = g.mean(0)
    print(name, "n dates groups", len(rows), len(by_date), len(g))
    print("mean", fmt(avg))
    if len(g) > 1:
        drop = (g.sum(0)-g)/(len(g)-1)
        print("drop_min", fmt(drop.min(0)))
        print("drop_max", fmt(drop.max(0)))
    if primary:
        y = g[:, 0] - .5
        larger = sum(np.mean(y*signs) >= y.mean()-1e-12
                     for signs in product([-1, 1], repeat=len(g)))
        print("signs", larger, 2**len(g), f"{larger / 2**len(g):.6f}")


def fmt(v):
    return " ".join(f"{x:.6f}" for x in v)


def within(sources):
    rows = defaultdict(list)
    controls, unique, matched_dives = [], set(), set()
    contrary = None
    print("tag dives D H matched_D uses stricter_D")
    for key, path, dives, d, h in sources:
        m = loadmat(path, squeeze_me=True, variable_names=["A", "p"])
        counts = Counter()
        for case in d:
            delay = abs(h.t-case.t)
            hh = h[(h.dive == case.dive) & (delay >= 30) & (delay <= 180)
                   & (abs(h.p-case.p) <= 25) & (abs(h.h-case.h) <= .05)
                   & (abs(h.w-case.w) <= .10)]
            if not len(hh):
                print("unmatched", key, case.id)
                continue
            controls.append(len(hh))
            counts["matched"] += 1
            counts["uses"] += len(hh)
            matched_dives.add((key, int(case.dive)))
            unique.update((key, int(x)) for x in hh.id)
            slopes, mat = measures(m["A"], m["p"], np.r_[case.i, hh.i])
            first, rest = mat[0], mat[1:]
            votes = (first > rest) + .5*(first == rest)
            if contrary is None and (votes[:, 0] == 0).any():
                c = np.flatnonzero(votes[:, 0] == 0)[0]
                contrary = key, int(case.id), int(hh.id[c])
            for label, ix in (("primary", np.arange(len(hh))),
                              ("nearest", [np.argmin(abs(hh.t-case.t))]),
                              ("slope", np.flatnonzero(abs(slopes[1:]-slopes[0]) <= .2))):
                if len(ix):
                    counts[label] += 1
                    rows[label].append((key, np.r_[votes[ix].mean(0),
                                                  first-rest[ix].mean(0)]))
        print(key, len(dives), len(d), len(h), counts["matched"], counts["uses"], counts["slope"])
    print("control min median max uses unique", min(controls), np.median(controls),
          max(controls), sum(controls), len(unique), "dives", len(matched_dives))
    print("contrary tag D H (1-based starts)", contrary)
    print("ranks then differences, each B B-20 A A-20 B-1 B+1")
    for label in ("primary", "nearest", "slope"):
        compare(rows[label], label, label == "primary", label == "primary")


def axis(row):
    return np.array([float(row[k]) for k in ("forward", "right", "up")])


def shifts(dives, d, h, budget):
    a = np.bincount(d.dive, minlength=len(dives))
    total = a + np.bincount(h.dive, minlength=len(dives))
    budget["dives"] += len(dives)
    budget["readable"] += sum(int(x["readable"]) for x in dives)
    for j, (one, two) in enumerate(zip(dives, dives[1:])):
        budget["boundaries"] += 1
        if one["readable"] != "1" or two["readable"] != "1":
            budget["unreadable_pair"] += 1
            continue
        n, m = map(int, total[j:j+2])
        if min(n, m) < 100:
            budget["low_pair"] += 1
            continue
        x, y = map(int, a[j:j+2])
        k, size = x+y, n+m
        change = float(angle(axis(one), axis(two))) >= 10
        delta = 10000*(y/m-x/n)
        scale = sqrt(n*m*k*(size-k)/(size**2*(size-1)))
        z = abs(y-m*k/size)/scale if scale else 0
        budget["changed" if change else "stable"] += 1
        yield j, size, change, np.array([z, delta, abs(delta)])


def between(sources):
    budget, rows, cases = Counter(), defaultdict(list), defaultdict(list)
    print("tag changed stable matched disjoint")
    for key, _, dives, d, h in sources:
        transitions = list(shifts(dives, d, h, budget))
        counts = Counter()
        for j, size, change, v in transitions:
            cases[change].append(v)
            counts[change] += 1
            if not change:
                continue
            for cut in (0, 1):
                control = [w for k, length, shifted, w in transitions if not shifted
                           and abs(k-j) > cut and max(length, size) <= 2*min(length, size)]
                if control:
                    counts[f"cut{cut}"] += 1
                    rows[cut].append((key, np.r_[v-np.mean(control, axis=0), v,
                                                np.mean(control, axis=0)]))
                    if not cut:
                        print("change", key, j+1, "controls", len(control),
                              "z signed abs | controls", fmt(v), fmt(np.mean(control, axis=0)))
        print(key, counts[True], counts[False], counts["cut0"], counts["cut1"])
    print("budget", sorted(budget.items()))
    for change in (True, False):
        if cases[change]:
            print("pooled", "changed" if change else "stable", fmt(np.mean(cases[change], 0)))
    print("z signed abs, first difference then changed then stable")
    compare(rows[0], "mount", detail=True)
    compare(rows[1], "disjoint")


if __name__ == "__main__":
    panel = windows.panel(Path(sys.argv[1]))
    within(panel)
    between(panel)
