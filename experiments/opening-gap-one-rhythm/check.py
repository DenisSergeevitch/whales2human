#!/usr/bin/env python3
"""Second program for plan.md. Standard library only; shares no code with score.py.

Recomputes the intake, R^2 and r per band, the per-date counts, the band-alone numbers
and, with its own sampler and seed, the selection-matched null. Fails on any mismatch
with results.json.
"""

import csv
import datetime
import hashlib
import json
import math
import random
import sys
from fractions import Fraction
from pathlib import Path

SHA = "9386f61bfe74cee4165578c5e8eac72eacee59613f7d54581c1a7d4395e5e7c4"
EDGES = {"left": (-0.12, 0.12), "middle": (0.20, 0.44), "right": (0.52, 0.76)}


def rhythm(g):
    z = math.log(float((g[0] + g[1]) / (g[2] + g[3])))
    for name, (lo, hi) in EDGES.items():
        if lo <= z < hi:
            return name
    return "outside"


def read(path):
    data = Path(path).read_bytes()
    assert hashlib.sha256(data).hexdigest() == SHA, "wrong input"
    per_day = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            group = row["grpvar"].strip()
            if row["recloc"].strip() != "CAR" or not (group.isdigit() and int(group) > 0):
                continue
            try:
                month, day, year = (int(v) for v in row["date"].strip().split("/"))
                date = datetime.date(year, month, day).isoformat()
                if year > 1995 or year != int(row["year"]) or row["nclicks"].strip() != "5":
                    continue
                gaps = [Fraction(row["ICI%d" % k].strip()) for k in (1, 2, 3, 4)]
            except (ValueError, ZeroDivisionError):
                continue
            if min(gaps) > Fraction(15, 1000):
                per_day.setdefault(date, []).append((group, gaps))
    codas = []
    for date, rows in per_day.items():
        kept, strata = [], {}
        for group, gaps in rows:
            if not any(max(abs(a - b) for a, b in zip(gaps, old)) < Fraction(2, 1000) for old in kept):
                kept.append(gaps)
                strata.setdefault(group, []).append(gaps)
        for group, members in strata.items():
            if len(members) >= 20:
                codas += [(date, group, rhythm(g), [float(v) for v in g]) for g in members]
    return codas


def mean(v):
    return sum(v) / len(v)


def held_out(points, groups, keys):
    """points: (date, group, x, y). Return squared errors of mean and mean plus slope, and per date."""
    errors = {}
    for held in sorted({p[0] for p in points}):
        train = [p for p in points if p[0] != held]
        cells = {}
        for p in train:
            cells.setdefault((p[0], p[1]), []).append(p)
        sxx = sxy = 0.0
        for v in cells.values():
            if len(v) < 2:
                continue
            mx, my = mean([p[2] for p in v]), mean([p[3] for p in v])
            sxx += sum((p[2] - mx) ** 2 for p in v)
            sxy += sum((p[2] - mx) * (p[3] - my) for p in v)
        if len(train) < 2 or sxx <= 1e-12:
            continue
        b = sxy / sxx
        means = {}
        for g in {p[1] for p in train}:
            v = [p for p in train if p[1] == g]
            means[g] = (mean([p[2] for p in v]), mean([p[3] for p in v]))
        e0 = e1 = 0.0
        for p in points:
            if p[0] == held and p[1] in means:
                mx, my = means[p[1]]
                e0 += (p[3] - my) ** 2
                e1 += (p[3] - my - b * (p[2] - mx)) ** 2
        errors[held] = (e0, e1)
    return errors


def skill(points):
    e = held_out(points, None, None).values()
    return 1 - sum(v[1] for v in e) / sum(v[0] for v in e)


def within_r(points):
    sxx = syy = sxy = 0.0
    for date in {p[0] for p in points}:
        v = [p for p in points if p[0] == date]
        if len(v) < 2:
            continue
        mx, my = mean([p[2] for p in v]), mean([p[3] for p in v])
        sxx += sum((p[2] - mx) ** 2 for p in v)
        syy += sum((p[3] - my) ** 2 for p in v)
        sxy += sum((p[2] - mx) * (p[3] - my) for p in v)
    return sxy / math.sqrt(sxx * syy)


def duration(c):
    return c[3][0] + c[3][1] + c[3][2] + c[3][3]


def null(codas, name, n_chains, sweeps, seed, allowed=lambda d: True):
    """Own sampler of the plan's null. Returns the R^2 of each chain."""
    rng = random.Random(seed)
    rows = sorted((c for c in codas if c[2] == name), key=lambda c: c[0])
    g = [c[3] for c in rows]
    lo, hi = (math.exp(v) for v in EDGES[name])
    cells = {}
    for i, c in enumerate(rows):
        cells.setdefault(c[0], []).append(i)

    def fits(head, tail):
        return (lo <= (g[head][0] + g[tail][1]) / (g[tail][2] + g[tail][3]) < hi
                and allowed(g[head][0] + g[tail][1] + g[tail][2] + g[tail][3]))

    def run(state):
        for _ in range(sweeps):
            for members in cells.values():
                order = members[:]
                rng.shuffle(order)
                for i, j in zip(order[::2], order[1::2]):
                    if rng.random() < 0.5 and fits(i, state[j]) and fits(j, state[i]):
                        state[i], state[j] = state[j], state[i]
        return state

    # R^2 needs only the cross sum of each date, everything else is unchanged by the shuffle
    x = [math.log(v[0]) for v in g]
    y = [math.log(sum(v[1:])) for v in g]
    dates = list(cells)
    info = {}
    for d in dates:
        mem = cells[d]
        mx, my = mean([x[i] for i in mem]), mean([y[i] for i in mem])
        info[d] = (len(mem), mx, my, sum((x[i] - mx) ** 2 for i in mem), sum((y[i] - my) ** 2 for i in mem))

    def r2(state):
        cross = {d: sum((x[i] - info[d][1]) * y[state[i]] for i in cells[d]) if info[d][0] > 1 else 0.0
                 for d in dates}
        a = b_ = 0.0
        for d in dates:
            others = [e for e in dates if e != d]
            count = sum(info[e][0] for e in others)
            sxx = sum(info[e][3] for e in others if info[e][0] > 1)
            if count < 2 or sxx <= 1e-12:
                continue
            b = sum(cross[e] for e in others) / sxx
            ax = sum(info[e][0] * info[e][1] for e in others) / count
            ay = sum(info[e][0] * info[e][2] for e in others) / count
            m, mx, my, own, syy = info[d]
            e0 = syy + m * (my - ay) ** 2
            sxy = cross[d] + m * (my - ay) * (mx - ax)
            a += e0
            b_ += e0 - 2 * b * sxy + b * b * (own + m * (mx - ax) ** 2)
        return 1 - b_ / a

    start = run(list(range(len(rows))))
    return [r2(run(start[:])) for _ in range(n_chains)]


def close(what, got, want, tol=2e-6):
    if abs(got - want) > tol:
        sys.exit(f"MISMATCH {what}: check {got} results {want}")


def post_hoc(codas, res):
    """The split by duration and the neighbour correlations of post_hoc.json."""
    for name in ("left", "right"):
        rows = [c for c in codas if c[2] == name]
        d = sorted(map(duration, rows))
        median = (d[(len(d) - 1) // 2] + d[len(d) // 2]) / 2
        close(name + " median", median, res[name]["median_duration_s"])
        for label, cut, above in (("up_to_twice_median", 2 * median, False), ("over_twice_median", 2 * median, True),
                                  ("lower_half", median, False), ("upper_half", median, True)):
            sub = [c for c in rows if (duration(c) > cut) == above]
            want = res[name][label]
            close(f"{name} {label} codas", len(sub), want["codas"], 0)
            if not sub:
                continue
            pts = [(c[0], name, math.log(c[3][0]), math.log(sum(c[3][1:]))) for c in sub]
            r2, r = skill(pts), within_r(pts)
            errors = held_out(pts, None, None)
            scored = sum(p[0] in errors and errors[p[0]][0] > 0 for p in pts)
            close(f"{name} {label} R2", r2, want["r2"])
            close(f"{name} {label} r", r, want["r"])
            close(f"{name} {label} scored", scored, want["codas_scored"], 0)
            draws = sorted(null(sub, name, 999, 50, 7, lambda v: (v > cut) == above))
            p = (1 + sum(v >= r2 - 1e-12 for v in draws)) / 1000
            close(f"{name} {label} null median R2", draws[499], want["null_r2_median"], 0.015)
            close(f"{name} {label} p", p, want["p"], 0.03)
            print(f"{name} {label}: {len(sub)} codas ({scored} scored), R2 {r2:.4f}, null {draws[499]:.4f}, p {p:.4f}")
        got = {}
        for day in sorted({c[0] for c in rows}):
            x = [math.log(c[3][0]) for c in rows if c[0] == day]
            if len(x) > 20:
                a, b = x[:-1], x[1:]
                ma, mb = mean(a), mean(b)
                got[day] = (sum((u - ma) * (v - mb) for u, v in zip(a, b))
                            / math.sqrt(sum((u - ma) ** 2 for u in a) * sum((v - mb) ** 2 for v in b)))
        if sorted(got) != sorted(res[name]["neighbour_first_gap_r"]):
            sys.exit(f"MISMATCH {name} neighbour dates")
        for day, value in got.items():
            close(f"{name} neighbours {day}", value, res[name]["neighbour_first_gap_r"][day])


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit("usage: check.py IDcallR_SpermWhaleCodas.csv [results.json]")
    here = Path(__file__).resolve().parent
    res = json.loads(Path(sys.argv[2] if len(sys.argv) == 3 else here / "results.json").read_text())
    worlds = json.loads((here / "worlds.json").read_text())
    codas = read(sys.argv[1])
    got = {"codas": len(codas), "strata": len({c[:2] for c in codas}), "dates": len({c[0] for c in codas})}
    got.update({k: sum(c[2] == k for c in codas) for k in ("left", "middle", "right", "outside")})
    for k, v in got.items():
        close(k, v, res["intake"][k], 0)
    verdicts = []
    for name in ("left", "middle", "right"):
        pts = [(c[0], name, math.log(c[3][0]), math.log(sum(c[3][1:]))) for c in codas if c[2] == name]
        cells = {}
        for p in pts:
            cells.setdefault(p[0], []).append(p[2])
        used = [v for v in cells.values() if len(set(v)) > 1]
        qualifies = len(used) >= 8 and sum(map(len, used)) >= 100
        if qualifies != res["qualifying"][name]["qualifies"]:
            sys.exit(f"MISMATCH qualification of {name}")
        if not qualifies:
            continue
        band = res["bands"][name]
        r2, r = skill(pts), within_r(pts)
        close(name + " R2", r2, band["r2"])
        close(name + " r", r, band["r"])
        errors = held_out(pts, None, None)
        for row in band["dates"]:
            close(name + " codas " + row["date"], len(cells[row["date"]]), row["codas"], 0)
            e0, e1 = errors[row["date"]]
            close(name + " date R2 " + row["date"], 1 - e1 / e0, row["r2_held_out"])
        draws = sorted(null(codas, name, 999, 50, 7))
        p = (1 + sum(v >= r2 - 1e-12 for v in draws)) / 1000
        med = draws[len(draws) // 2]
        close(name + " null median R2", med, band["null_r2_median"], 0.015)
        close(name + " p", p, band["p"], 0.03)
        w = worlds[name]
        holds = p <= 0.05 and r2 >= 0.0493
        v = ("CANNOT_TELL" if w["0.0"]["holds"] > 0.10 else "HOLDS" if holds
             else "ONLY_RHYTHM" if p > 0.05 and w["0.055"]["holds"] >= 0.80 else "CANNOT_TELL")
        if v != band["verdict"]:
            sys.exit(f"MISMATCH verdict {name}: {v} {band['verdict']}")
        verdicts.append(v)
        print(f"{name}: {len(pts)} codas, R2 {r2:.6f}, r {r:.6f}, null median R2 {med:.4f}, p {p:.4f}, {v}")
    answer = verdicts[0] if len(set(verdicts)) == 1 else "BAND_BY_BAND"
    if answer != res["answer"]:
        sys.exit(f"MISMATCH answer {answer} {res['answer']}")
    every = [(c[0], "all", math.log(c[3][0]), math.log(sum(c[3][1:])), c[2]) for c in codas]
    banded = [(p[0], p[4], p[2], p[3]) for p in every]
    one = held_out([p[:4] for p in every], None, None).values()
    two = held_out(banded, None, None).values()
    sse0, sse_x = (sum(v[i] for v in one) for i in (0, 1))
    sse_b, sse_bx = (sum(v[i] for v in two) for i in (0, 1))
    alone = res["band_alone"]
    for key, value in (("first_gap", 1 - sse_x / sse0), ("band_mean", 1 - sse_b / sse0),
                       ("band_mean_plus_first_gap", 1 - sse_bx / sse0), ("first_gap_over_band_mean", 1 - sse_bx / sse_b)):
        close("band alone " + key, value, alone[key])
    post_hoc(codas, json.loads((here / "post_hoc.json").read_text()))
    print(f"match: {len(codas)} codas, answer {answer}")


if __name__ == "__main__":
    main()
