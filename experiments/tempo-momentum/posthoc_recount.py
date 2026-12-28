"""Separate recount: the planned verdict in full, then the post hoc numbers.

Usage: python3 -I experiments/tempo-momentum/posthoc_recount.py D --out FILE
Own code: csv and xlrd readers, its own features and normal equations, no import from
the other scripts. Recounts all six planned criteria (with its own bootstrap and
permutation draws, seed 7), then the type counts, the share of the squared change, e in
every set, the S04 gains without the disputed clips and without the two largest targets,
and the range over placements of the nine disputed rows. Not recounted: row D of
type_mixing.py, the bootstraps of the post hoc rows and the simulated worlds.
"""
import argparse
import csv
import math
import random
from itertools import combinations
from pathlib import Path
from statistics import fmean

import numpy as np
import xlrd

FIT_DAYS = "16-04-2014 24-04-2014 29-04-2014 02-03-2015 19-03-2015 26-03-2015 31-03-2015".split()
LAUNCH = {"sw140a": (2, 3, 15, 16), "sw140b": (7, 8, 11, 12, 13, 14, 25, 28, 30, 31, 33, 36, 38),
          "sw143a": (1, 2, 3, 4, 5, 6, 7, 9)}


class Coda:
    def __init__(self, tag, rec, day, start, gaps, kind):
        self.tag, self.rec, self.day, self.start, self.gaps, self.kind = tag, rec, day, start, gaps, kind
        self.k = len(gaps) + 1
        self.log = math.log(math.fsum(gaps)) if self.k >= 3 and math.fsum(gaps) > 0 else None
        self.twice = False


def read_s19a(p):
    out = []
    with open(p, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row["Tag"] == "sw133b" or row["Focal"] not in ("1", "1.0"):
                continue
            day = row["Date"].replace("מרץ", "03").replace("מאי", "05")
            k = int(float(row["nClicks"]))
            if k > 41:
                continue
            out.append(Coda(row["Tag"], row["REC"], day, float(row["TsTo"]),
                            [float(row["ICI%d" % j]) for j in range(1, k)], row["guy_coda_type"]))
    return out


def read_s04(folder):
    out = []
    for tag, nums in LAUNCH.items():
        for num in nums:
            sheet = xlrd.open_workbook(str(folder / f"{tag}_Coda_{num}.xls")).sheet_by_index(0)
            for i in range(1, sheet.nrows):
                row = sheet.row_values(i)
                if row[1] == 1:
                    t = [v for v in row[4:] if v != ""]
                    out.append(Coda(tag, num, tag[:5], t[0], [b - a for a, b in zip(t, t[1:])], None))
    return out


def flag_twice(codas):
    for a, b in combinations(codas, 2):
        if a.day == b.day and a.tag != b.tag and a.k == b.k > 1 \
                and all(abs(x - y) < 0.002 for x, y in zip(a.gaps, b.gaps)):
            a.twice = b.twice = True


def cases(codas, fallback=None):
    """List of (triple, outcome, rival row, cue)."""
    good = [c for c in codas if c.log is not None]
    streams = {}
    for c in good:
        streams.setdefault((c.tag, c.rec), []).append(c)
    res = []
    for (tag, rec), s in streams.items():
        s = sorted(s, key=lambda c: c.start)
        for old, last, now, pos in zip(s, s[1:], s[2:], range(2, len(s))):
            if len({old.k, last.k, now.k}) > 1 or old.twice or last.twice or now.twice:
                continue
            if max(now.start - last.start, last.start - old.start) > 60:
                continue
            else_where = [c.log for c in good if c.tag == tag and c.rec != rec and c.k == now.k]
            usual = fmean(else_where) if else_where else \
                (fallback[0].get(now.k, fallback[1]) if fallback else math.nan)
            before = [c.log for c in s[:pos - 2] if c.k == now.k]
            wait = math.log(max(now.start - last.start, 0.1))
            res.append(((old, last, now), now.log,
                        [1, last.log, usual, fmean(before) if before else usual, 0 if before else 1,
                         wait, wait * (last.log - usual), math.log(pos + 1)], last.log - old.log))
    return res


def ols(cs, cue):
    X = np.array([c[2] + ([c[3]] if cue else []) for c in cs], float)
    y = np.array([c[1] for c in cs])
    b = np.linalg.solve(X.T @ X, X.T @ y)
    return b, float(((y - X @ b) ** 2).sum()) / (len(y) - X.shape[1])


def gain(train, c):
    (b0, v0), (b1, v1) = train
    r0 = c[1] - float(np.dot(b0, c[2]))
    r1 = c[1] - float(np.dot(b1, c[2] + [c[3]]))
    return 0.5 * (math.log(v0 / v1) + r0 * r0 / v0 - r1 * r1 / v1)


def interval(values, labels, draw):
    group = {}
    for v, q in zip(values, labels):
        group.setdefault(q, []).append(v)
    names = sorted(group)
    means = []
    for _ in range(4000):
        got = [group[draw.choice(names)] for _ in names]
        means.append(math.fsum(map(math.fsum, got)) / sum(map(len, got)))
    means.sort()
    return means[100], means[3899]


def shuffled(cs, draw):
    pools = {}
    for c in cs:
        pools.setdefault((c[0][2].tag, c[0][2].k), []).append(c[3])
    for v in pools.values():
        draw.shuffle(v)
    return [(c[0], c[1], c[2], pools[c[0][2].tag, c[0][2].k].pop()) for c in cs]


def planned(sets, may):
    """All six planned criteria."""
    draw = random.Random(7)
    dev = sets["development"]
    base, full = ols(dev, False), ols(dev, True)
    out, met = [], {1: full[0][-1] > 0}
    for name, cs, label in (("S04", may, lambda c: str(c[0][2].rec) + c[0][2].tag),
                            ("later dates", sets["later dates"], lambda c: c[0][2].day)):
        g = [gain((base, full), c) for c in cs]
        lo, hi = interval(g, [label(c) for c in cs], draw)
        p = 1
        for _ in range(999):
            new = ols(shuffled(dev, draw), True)
            p += fmean([gain((base, new), c) for c in shuffled(cs, draw)]) >= fmean(g)
        ll = {}
        for q, col in (("repeat last", 1), ("usual tempo", 2)):
            v = fmean([(c[1] - c[2][col]) ** 2 for c in dev])
            ll[q] = fmean([-0.5 * math.log(2 * math.pi * v) - (c[1] - c[2][col]) ** 2 / (2 * v) for c in cs])
        b, v = full
        mo = fmean([-0.5 * math.log(2 * math.pi * v)
                    - (c[1] - float(np.dot(b, c[2] + [c[3]]))) ** 2 / (2 * v) for c in cs])
        tags = {t: fmean([x for x, c in zip(g, cs) if c[0][2].tag == t]) for t in sorted({c[0][2].tag for c in cs})}
        out.append(f"{name}: gain {fmean(g):+.5f}, bootstrap 95% [{lo:+.5f}, {hi:+.5f}], permutation p {p / 1000:.3f}; "
                   f"likelihood momentum {mo:+.5f}, " + ", ".join(f"{k} {x:+.5f}" for k, x in ll.items()))
        if name == "S04":
            met.update({2: fmean(g) > 0 and lo > 0, 3: sum(x > 0 for x in tags.values()) >= 2,
                        4: p / 1000 < 0.05, 5: mo > max(ll.values())})
        else:
            met[6] = fmean(g) > 0
    out.append("planned criteria met: " + ", ".join(f"{k} {'yes' if met[k] else 'no'}" for k in sorted(met))
               + f"; momentum passes: {all(met.values())}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data", type=Path)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    lines = ["# Separate recount (posthoc_recount.py)"]
    s19 = read_s19a(a.data / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv")
    may = read_s04(a.data / "S04")
    flag_twice(s19)
    flag_twice(may)
    fitc = [c for c in s19 if c.day in FIT_DAYS]
    first = cases(fitc)
    by = {}
    for c in first:
        by.setdefault(c[0][2].k, []).append(c[1])
    fb = ({k: fmean(v) for k, v in by.items()}, fmean([c[1] for c in first]))
    sets = {"development": cases(fitc, fb), "later dates": cases([c for c in s19 if c.day not in FIT_DAYS], fb)}
    m = cases(may, fb)
    lines += planned(sets, m)
    one = {}
    for name, cs in sets.items():
        B = [c for c in cs if c[0][0].kind == c[0][1].kind]
        C = one[name] = [c for c in B if c[0][1].kind == c[0][2].kind]
        ss = math.fsum(c[3] ** 2 for c in cs)
        jump = math.fsum(c[3] ** 2 for c in cs if c[0][0].kind != c[0][1].kind)
        lines.append(f"{name}: {len(cs)} triples, {len(cs) - len(B)} with a type change p2 to p1 holding "
                     f"{100 * jump / ss:.1f}% of the summed squared change; "
                     + ", ".join(f"{q} n={len(v)} e={ols(v, True)[0][-1]:+.4f}"
                                 for q, v in (("A", cs), ("B", B), ("C", C))))
        if name == "development":
            lines.append("  C without one date: " + ", ".join(
                f"{d} {ols([c for c in C if c[0][2].day != d], True)[0][-1]:+.3f}" for d in FIT_DAYS))
    lines.append(f"S04: n={len(m)} e={ols(m, True)[0][-1]:+.4f}")
    model = ols(sets["development"], False), ols(sets["development"], True)
    modelC = ols(one["development"], False), ols(one["development"], True)
    g = [gain(model, c) for c in m]
    gc = [gain(modelC, c) for c in m]
    clips = {("sw140a", 15): 3, ("sw140a", 16): 6}
    inside = [i for i, c in enumerate(m) if (c[0][2].tag, c[0][2].rec) in clips]
    low = sorted(range(len(m)), key=lambda i: g[i])[:2]

    def mean_without(v, drop):
        return fmean([x for i, x in enumerate(v) if i not in drop])

    lines.append(f"S04 gain: all {fmean(g):+.5f}; without clips 15 and 16 {mean_without(g, inside):+.5f} "
                 f"({len(m) - len(inside)}); without the two largest losses {mean_without(g, low):+.5f} "
                 f"({100 * sum(g[i] for i in low) / sum(g):.0f}% of the loss)")
    lines.append(f"S04 gain of the one-type fit: all {fmean(gc):+.5f}; without the same two {mean_without(gc, low):+.5f}")
    pools = [[c for c in may if (c.tag, c.rec) == q] for q in clips]
    hit = {i: [{id(x) for x in m[i][0]} & {id(x) for x in p} for p in pools] for i in inside}
    total, seen, count = math.fsum(g), set(), 0
    half = [[frozenset(i for i in inside if hit[i][j] & {id(x) for x in pick})
             for pick in combinations(pools[j], n)] for j, n in enumerate(clips.values())]
    for u in half[0]:
        for v in half[1]:
            count += 1
            seen.add(u | v)
    span = [(total - math.fsum(g[i] for i in q)) / (len(m) - len(q)) for q in seen]
    lines.append(f"placements of the nine disputed rows: {count}, gain {min(span):+.5f} to {max(span):+.5f}")
    lines.append(f"momentum passes criterion 2 in any of these S04 rows as scored: "
                 f"{max(span + [fmean(g), mean_without(g, inside), mean_without(g, low)]) > 0}")
    Path(a.out).write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
