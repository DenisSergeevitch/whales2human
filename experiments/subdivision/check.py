"""Recount from raw rows using integer ns, fixed deployment list and backward joins."""

import csv
import runpy
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from statistics import median

import numpy as np
import openpyxl

if not __debug__:
    raise RuntimeError("Use ordinary Python with assertions")
P = Path(__file__).resolve().parent
m = runpy.run_path(str(P / "meter.py"))
root = Path(sys.argv[1])
m["verify"](root)
S = 10**9


def ns(x):
    return round(float(x) * S)


def opens(x):
    return (
        len(x) >= 2
        and 250000000 <= min(x[:2])
        and max(x[:2]) <= 550000000
        and 5 * max(x[:2]) <= 6 * min(x[:2])
    )


def fast(x):
    return int(len(x) > 2 and x[2] * 8 < 3 * (x[0] + x[1]))


def five(x):
    return len(x) == 4 and fast(x) and opens(x)


# Retain original row numbers; compare every keep decision with the main pass.
used = {}
books = defaultdict(dict)
wb = openpyxl.load_workbook(root / "acoustic.xlsx", read_only=True, data_only=True)
for i, v in enumerate(wb["FULL"].values):
    if i == 0 or v[12] not in (4, 5) or v[6] not in {*range(2005, 2013), 2019, 2020}:
        continue
    day = date(*map(int, v[6:9])).isoformat()
    g = tuple(map(ns, v[14 : 13 + int(v[12])]))
    if min(g) <= 0:
        continue
    neighbours = used.setdefault((day, len(g)), [])
    if any(max(abs(u - t) for u, t in zip(prev, g)) < 2000000 for prev in neighbours):
        continue
    neighbours.append(g)
    books["fit" if v[6] < 2013 else "late"][i + 1] = (day, g)
wb.close()
pools, _ = m["catalogue"](root)
for name, items in pools.items():
    keys = {
        v.i: (v.date, tuple(map(ns, v.g)))
        for calls in m["by"](items, lambda z: z.date).values()
        for v in m["thin"](calls)
    }
    assert keys == books[name], (name, len(keys), len(books[name]))
train = [x for _, x in books["fit"].values() if five(x)]
k = median(2 * x[3] / (x[0] + x[1]) for x in train)
end = median(2 * (x[2] + x[3]) / (x[0] + x[1]) for x in train)
assert abs(k - 0.4795348660117824) < 1e-12 and len(train) == 976

# Alternate deployment keys, without deriving dates from day of year.
tags = {
    "106a": "2014-04-16",
    "114b": "2014-04-24",
    "119a": "2014-04-29",
    "061b": "2015-03-02",
    "078a": "2015-03-19",
    "085a": "2015-03-26",
    "090a": "2015-03-31",
    "091b": "2015-04-01",
    "097a": "2015-04-07",
    "100b": "2015-04-10",
    "115b": "2016-04-24",
    "133b": "2016-05-12",
    "134a": "2016-05-13",
}
records = defaultdict(list)
role = {}
on = {}
off = {}
gaps = {}
with (root / "dialogues.csv").open() as f:
    for i, v in enumerate(csv.DictReader(f), 2):
        rec = v["REC"]
        tag = rec[2:6]
        if tag not in tags:
            continue
        x = tuple(ns(v["ICI" + str(j)]) for j in range(1, int(v["nClicks"])))
        books["seed" if tag == "061b" else "test"][i] = (tags[tag], x)
        records[rec].append(i)
        role[i] = int(v["Whale"])
        on[i] = ns(v["TsTo"])
        off[i] = on[i] + sum(x)
        gaps[i] = x
rows = m["dialogues"](root)[0]
assert {z.i: (z.date, tuple(map(ns, z.g))) for z in rows} == books["seed"] | books[
    "test"
]
for panel, n, t, close, expect in [
    ("test", 927, 711, 10, [15.4859, 41.4790, 21.3534]),
    ("late", 878, 658, 15, [24.4614, 47.1118, 29.4792]),
]:
    hours = defaultdict(list)
    joint = 0
    matches = []
    for i, (day, x) in books[panel].items():
        if len(x) == 4 and opens(x):
            joint += 17 * sum(x[:2]) <= 40 * sum(x[2:]) <= 23 * sum(x[:2]) and 2 * sum(
                x[2:]
            ) <= 5 * x[2] <= 3 * sum(x[2:])
        if five(x):
            hours[day].append(x)
    assert joint == t and sum(map(len, hours.values())) == n
    maes = []
    for xx in hours.values():
        h = np.array([sum(q[:2]) * 0.5 for q in xx])
        c, d = np.array(xx)[:, 2:].T
        maes.append(
            np.mean(abs(d - np.array([h * k, end * h - c, np.roll(h, -1) * k])), axis=1)
            / 1e6
        )
    out = np.mean(maes, axis=0)
    np.testing.assert_allclose(out, expect, atol=0.00006, rtol=0)
    for day in {v[0] for v in books[panel].values()}:
        r = {i: x for i, (a, x) in books[panel].items() if a == day and opens(x)}
        edges = []
        for f, x in r.items():
            if len(x) != 3:
                continue
            for v, y in r.items():
                if len(y) != 4:
                    continue
                cost = max(x[0] / y[0], x[1] / y[1], y[0] / x[0], y[1] / x[1])
                if cost <= 1.15:
                    edges.append((cost, f, v))
        while edges:
            _, f, v = min(edges)
            x, y = r[f], r[v]
            matches.append(
                abs(sum(y[2:]) * 2 / sum(y[:2]) - 2 * x[2] / sum(x[:2])) <= 0.15
            )
            edges = [e for e in edges if e[1] != f and e[2] != v]
    assert (len(matches), sum(matches)) == (
        (18, 10) if panel == "test" else (34, close)
    )
    print(
        panel,
        "early, strict, pairs, close, errors prop/endpoint/next(ms)",
        n,
        joint,
        len(matches),
        sum(matches),
        out,
    )

# Work backwards from each B, including the example date. Recompute all forecasts.
expected = {}
fine = {}
for ids in records.values():
    for b in ids:
        if not opens(gaps[b]) or sum(on[v] == on[b] for v in ids) != 1:
            continue
        before = [v for v in ids if on[v] < on[b]]
        if not before:
            continue
        a = max(before, key=on.get)
        x = gaps[a]
        if (
            role[a] == role[b]
            or not opens(x)
            or len(x) < 3
            or not S // 4 <= on[b] - off[a] <= 10 * S
        ):
            continue
        if any(v != a and (on[v] == on[a] or off[v] > on[a]) for v in before):
            continue
        hist = [v for v in before if 0 < on[a] - on[v] <= 30 * S]
        own = [v for v in hist if role[v] == role[b]]
        if not own:
            continue
        u = max(own, key=on.get)
        if len(gaps[u]) < 2 or sum(on[v] == on[u] for v in hist) != 1:
            continue
        H, X, Y = map(fast, (gaps[u], x, gaps[b]))
        p = 0.25 + 0.5 * H
        recent = [fast(gaps[v]) for v in hist if len(gaps[v]) >= 2]
        q = (p + (sum(recent) + 1) / (2 + len(recent))) / 2
        expected[b] = (u, a, H, X, Y, p, q, 0.75 * q + 0.25 * X)
        if not (five(x) and Y and len(gaps[b]) >= 4):
            continue

        def prior(v):
            return sum(gaps[v][:2]) * k * 0.5

        z = prior(b)
        c = gaps[b][2]

        def local(pool, z=z, c=c):
            e = [gaps[v][3] - prior(v) for v in pool if five(gaps[v])]
            return z + (c - z + sum(e)) / (2 + len(e))

        shared = local(hist)
        fine[b] = (
            np.array(
                [
                    z,
                    c,
                    local(own),
                    shared,
                    shared + (x[3] - prior(a) + z - shared) / 4,
                    gaps[b][3],
                ]
            )
            / S
        )
actual = m["turns"](rows)
scored = m["fine"](rows, k)
assert len(actual) == len(expected) == 142 and len(scored) == len(fine) == 112
assert {t["b"] for t in actual} == set(expected) and {t["b"] for t in scored} == set(
    fine
)
for t in actual:
    np.testing.assert_allclose(
        [t[key] for key in ("prior", "a", "H", "X", "Y", "p", "q", "plus")],
        expected[t["b"]],
        rtol=0,
        atol=1e-10,
    )
for t in scored:
    np.testing.assert_allclose([*t["est"], t["d"]], fine[t["b"]], rtol=0, atol=1e-10)
test = [k for k in expected if k in books["test"]]
assert (
    len(test),
    sum(expected[k][2] != expected[k][3] for k in test),
    sum(expected[k][3] for k in test),
    sum(expected[k][4] for k in test),
) == (78, 6, 78, 77)
err = defaultdict(list)
for b in test:
    if b in fine:
        err[books["test"][b][0]].append(abs(fine[b][:-1] - fine[b][-1]) * 1000)
ma = np.mean([np.mean(v, axis=0) for v in err.values()], axis=0)
np.testing.assert_allclose(
    ma, [19.0673, 17.2824, 13.1439, 15.3009, 15.8590], atol=0.00006, rtol=0
)
print(
    "Matched joins:",
    len(expected),
    len(fine),
    "fine test:",
    sum(map(len, err.values())),
    len(err),
    ma,
)


# Optional Pacific challenge: no type labels; integer criteria and ms-scale refit.
if sys.argv[2:] == ["--transfer"]:
    tr = runpy.run_path(str(P / "transfer.py"))
    tr["verify"](root)
    path = root / "pacific_coda_data.csv"
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if i == 19264 or 21927 <= i <= 21962 or int(r["nclicks"]) != 5:
                continue
            g = tuple(ns(r[f"ICI{j}"]) for j in (1, 2, 3, 4))
            if min(g) > 0:
                books["pacific"][i] = (r["date"], g)
    assert len(books["pacific"]) == 7005
    pac = tr["pacific"](path)
    model = tr["fit"](tr["panel"](pools["fit"]))
    reference = np.asarray(train, dtype=float) / 1e6
    beat = reference[:, :2].mean(axis=1)
    tail = reference[:, 3]
    K, Q, D, E = np.median(
        [tail / beat, tail / np.sqrt(beat), tail, reference[:, 2:].sum(axis=1) / beat],
        axis=1,
    )
    for key, sample, expected_n in [
        ("pacific", pac, 12),
        ("test", [z for z in rows if z.i in books["test"]], 925),
        ("late", pools["late"], 878),
    ]:
        neighbours = defaultdict(list)
        pred = {}
        perday = defaultdict(list)
        for i, (stamp, g) in books[key].items():
            if len(g) != 4:
                continue
            earlier = neighbours[stamp]
            if any(
                max(abs(a - b) for a, b in zip(g, old)) < 2000000 for old in earlier
            ):
                continue
            earlier.append(g)
            if not five(g):
                continue
            h = sum(g[:2]) / 2e6
            c, d = np.array(g[2:]) / 1e6
            pred[i] = np.abs(np.array([K * h, Q * np.sqrt(h), D, c, E * h - c]) - d)
            perday[stamp].append(pred[i])
        accepted = tr["panel"](sample)
        loss = tr["matrix"](accepted, model)
        assert len(pred) == len(accepted) == expected_n and set(pred) == {
            z.i for z in accepted
        }
        np.testing.assert_allclose(
            loss, [pred[z.i] for z in accepted], atol=1e-6, rtol=0
        )
        total = np.mean([np.mean(v, axis=0) for v in perday.values()], axis=0)
        summary = tr["summary"]([z.date for z in accepted], loss)
        np.testing.assert_allclose(total, summary["scores"], atol=1e-6, rtol=0)
        print("Checked", key, len(pred), len(perday), total)
