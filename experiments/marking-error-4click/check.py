#!/usr/bin/env python3
"""Second program for plan.md. Imports nothing from score.py and compares every number in results.json."""

import csv
import datetime as dt
import hashlib
import json
import math
import random
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from itertools import groupby
from pathlib import Path

HASHES = (
    "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
)
PLANNED = {"MED": 0.34815, "MED_NO_DATE": 0.27097, "PAC": 0.22734, "PAC_NO_COARSE": 0.25595}
MISSING = ("", "NA", "#N/A", "N/A", "UNK", "UNKNOWN")
# Each gap error as weights on the four click errors.
CLICKS = ((-1, 1, 0, 0), (0, -1, 1, 0), (0, 0, -1, 1))


def real(text):
    try:
        return float(text or "nan")
    except ValueError:
        return float("nan")


def read(path, digest, mediterranean):
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == digest, path
    calls = []
    with open(path, encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if mediterranean:
                if row["codacontam"].strip().lower() != "clean":
                    continue
                day = [real(row[k]) for k in ("year", "month", "day")]
                if any(math.isnan(v) for v in day):
                    continue
                day = "%04d-%02d-%02d" % tuple(int(v) for v in day)
                place, kind = row["loc"].strip().upper(), row["codatype"].strip()
            else:
                day, place, kind = row["date"].strip(), row["clan_name"].strip(), row["coda_type"].strip()
            try:
                if dt.datetime.strptime(day, "%Y-%m-%d").strftime("%Y-%m-%d") != day:
                    continue
            except ValueError:
                continue
            grid = [real(row[k]) * 1000 for k in row if k[:3] == "ICI"]
            grid = [v for v in grid if v > 0]
            rough = day[:7] >= "1992-06" and day[:7] <= "1993-04" and bool(grid)
            rough = rough and max(abs((v + 2.5) % 5 - 2.5) for v in grid) < 0.051
            if place.upper() in MISSING or kind.upper() in MISSING or real(row["nclicks"]) != 4:
                continue
            gaps = tuple(real(row[f"ICI{k}"]) for k in (1, 2, 3))
            if all(v >= 0.015 for v in gaps):
                calls.append((day, place, kind, gaps, rough))
    return calls


def cohort(calls):
    kept = []
    earlier = defaultdict(list)
    for day, place, kind, gaps, _ in calls:
        if not any(all(abs(x - y) <= 0.002 for x, y in zip(gaps, g)) for g in earlier[day, place]):
            earlier[day, place].append(gaps)
            kept.append((day, place, kind, [v * 1000 for v in gaps]))
    kept.sort(key=lambda c: c[:3])
    groups = [(key[0], [c[3] for c in part]) for key, part in groupby(kept, key=lambda c: c[:3])]
    return [g for g in groups if len(g[1]) > 4]


def score(groups):
    by_day = defaultdict(list)
    for day, calls in groups:
        for i, call in enumerate(calls):
            by_day[day].append((i, call, calls))
    sums = [[math.fsum(c[k] for c in calls) for k in range(3)] for _, calls in groups]
    lookup = {id(calls): s for (_, calls), s in zip(groups, sums)}
    terms = {}
    for day, items in by_day.items():
        z, ratio, logs = [], [], []
        for _, call, calls in items:
            others = [s - v for s, v in zip(lookup[id(calls)], call)]
            stretch = math.fsum(call) / math.fsum(others)
            for v, o in zip(call, others):
                p = stretch * o
                z.append((v - p) ** 2 * 3 / 2)
                ratio.append(((v - p) / p) ** 2 * 3 / 2)
                logs.append(math.log(p))
        terms[day] = (len(z), math.fsum(z), math.fsum(ratio), math.fsum(logs))
    gaps = sum(t[0] for t in terms.values())
    loss_ms = loss_pct = 0.0
    for day in terms:
        rest = [t for d, t in terms.items() if d != day]
        size = sum(t[0] for t in rest)
        v_ms, v_pct = math.fsum(t[1] for t in rest) / size, math.fsum(t[2] for t in rest) / size
        n, z, ratio, logs = terms[day]
        loss_ms += n * math.log(2 * math.pi * v_ms) / 2 + z / v_ms / 2
        loss_pct += n * math.log(2 * math.pi * v_pct) / 2 + logs + ratio / v_pct / 2
    return (loss_pct - loss_ms) / gaps, math.fsum(t[1] for t in terms.values()) / gaps


def expected(groups, kind):
    """Mean first-order z of a unit error, from explicit weights on every independent error."""
    parts = []
    for _, calls in groups:
        length = [sum(c) for c in calls]
        share = [sum(c[k] for c in calls) / sum(length) for k in range(3)]
        for k in range(3):
            own = []
            for t in length:
                if kind == "marks":
                    w = [CLICKS[k][j] - share[k] * sum(CLICKS[g][j] for g in range(3)) for j in range(4)]
                else:
                    size = [t * f for f in share] if kind == "percent" else [1, 1, 1]
                    w = [((g == k) - share[k]) * size[g] for g in range(3)]
                own.append(sum(x * x for x in w))
            for i, t in enumerate(length):
                rest = sum(own[:i]) + sum(own[i + 1 :])
                parts.append(1.5 * (own[i] + rest * (t / (sum(length) - t)) ** 2))
    return math.fsum(parts) / len(parts)


def simulate(task):
    groups, stem, mark, percent, fixed, floor = task
    intended = []
    for day, calls in groups:
        column = [sum(c[k] for c in calls) for k in range(3)]
        intended.append((day, [[sum(c) * v / sum(column) for v in column] for c in calls]))
    values, spread, again = [], [], 0
    for b in range(1000):
        normal = random.Random(f"{stem}{b}").gauss
        fake = []
        for day, calls in intended:
            made = []
            for mu in calls:
                tries = 0
                gaps = [0, 0, 0]
                while any(v <= 0 or v < min(floor, target) for v, target in zip(gaps, mu)):
                    tries += 1
                    late = [normal(0, 1) * mark for _ in range(4)]
                    noise = [normal(0, 1) for _ in range(3)]
                    clicks = [late[0], *(sum(mu[:k]) + late[k] for k in (1, 2, 3))]
                    gaps = [clicks[k + 1] - clicks[k] + noise[k] * (percent * mu[k] + fixed) for k in range(3)]
                made.append(gaps)
                again += tries > 1
            fake.append((day, made))
        s, z = score(fake)
        values.append(s)
        spread.append(z**0.5)
    return values, spread, again


def interval(values):
    order = sorted(values)
    return [order[len(order) * 25 // 1000], order[len(order) * 975 // 1000]]


def same(name, got, want):
    assert abs(got - want) <= 2e-5, f"{name}: {got} against {want}"


def main():
    med, pac = read(sys.argv[1], HASHES[0], True), read(sys.argv[2], HASHES[1], False)
    tables = {
        "MED": cohort(med),
        "MED_NO_DATE": cohort([c for c in med if c[0] != "2006-08-09"]),
        "PAC": cohort(pac),
        "PAC_NO_COARSE": cohort([c for c in pac if not c[4]]),
    }
    saved = json.loads(Path(__file__).with_name("results.json").read_text())
    tasks, setup = [], {}
    for name, table, groups, floor in [(n + s, n, g, f) for n, g in tables.items() for s, f in (("", 15), ("_ANY_GAP", 0))]:
        value, z = score(groups)
        assert f"{value:.5f}" == f"{PLANNED[table]:.5f}", name
        assert saved[name]["dates_groups_calls"] == [len({g[0] for g in groups}), len(groups), sum(len(g[1]) for g in groups)]
        marks, percent, fixed = (expected(groups, kind) for kind in ("marks", "percent", "fixed"))
        limit = (z / marks) ** 0.5
        levels = {f"{m:g}": m for m in sorted({0, 2.8, 7.4} | {m for m in range(1, 100) if m <= limit})}
        assert [r["level"] for r in saved[name]["levels"]] == [*levels, "limit", "true_ms"], name
        for label, m in levels.items():
            tasks.append((groups, f"20261226|{table}|{label}|", m, ((z - m * m * marks) / percent) ** 0.5, 0, floor))
        tasks.append((groups, f"20261226|{table}|limit|", limit, 0, 0, floor))
        tasks.append((groups, f"20261226|{table}|true_ms|", 0, 0, (z / fixed) ** 0.5, floor))
        setup[name] = value, z, limit
        same(name, saved[name]["score"], value)
        same(name, saved[name]["scatter_ms"], z**0.5)
        same(name, saved[name]["limit_ms"], limit)
    with ProcessPoolExecutor() as pool:
        results = pool.map(simulate, tasks)
        compared = 0
        for name, (value, z, limit) in setup.items():
            found, halves, bands = None, [None, None], []
            for r in saved[name]["levels"]:
                task, (values, spread, again) = tasks[compared], next(results)
                label = f"{name} {r['level']}"
                middle = lambda v: sum(sorted(v)[499:501]) / 2
                bands.append(interval(values))
                split = [interval(values[:500]), interval(values[500:])]
                fits = abs(middle(spread) / z**0.5 - 1) <= 0.03
                for got, want in (
                    (r["mark_ms"], task[2]),
                    (r["percent"], 100 * task[3]),
                    (r["fixed_ms"], task[4]),
                    (r["median"], middle(values)),
                    (r["scatter_ms"], middle(spread)),
                    (r["mark_share"], (task[2] / limit) ** 2),
                    (r["redrawn_per_draw"], again / 1000),
                    *zip(r["range95"], bands[-1]),
                ):
                    same(label, got, want)
                assert r["scatter_ok"] == fits, label
                if fits and r["level"] != "true_ms":
                    if found is None and bands[-1][0] <= value <= bands[-1][1]:
                        found = r["level"]
                    for h in (0, 1):
                        if halves[h] is None and split[h][0] <= value <= split[h][1]:
                            halves[h] = r["level"]
                compared += 1
            assert (saved[name]["answer"], saved[name]["answer_halves"]) == (found, halves), name
            assert saved[name]["controls_pass"] == (bands[0][1] < 0 < bands[-1][0]), name
            print(f"{name}: smallest level {found}, halves {halves}, controls {'pass' if saved[name]['controls_pass'] else 'FAIL'}")
    print(f"CHECK PASS: 4 tables under 2 gap rules, {compared} levels, 1000 surrogates each")


if __name__ == "__main__":
    main()
