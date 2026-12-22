"""T02 #1534. Marked activity of a second voice after a break in the first."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate, product
import json
from math import log
from pathlib import Path
from statistics import mean
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yield_turn as y  # #1413 pinned tables, section crosswalk, local roles

MS = y.S // 1000
LABELS = ("fast", "slow", "overdue")


def clicks(m):
    return list(accumulate(map(y.stamp, m.gaps), initial=y.stamp(m.start)))


def bank(groups):
    # #1513 opening predictor. Ties go by CSV line.
    rows = defaultdict(list)
    for rec, g in groups.items():
        if rec[:5] in y.EARLY:
            for m in g:
                if m.valid:
                    gaps = list(map(y.stamp, m.gaps))
                    for j in range(2, len(gaps)):
                        rows[j].append((m.line, rec[:5], gaps[j], *gaps[:j]))
    result = {}
    for j, g in rows.items():
        _, days, target, *x = zip(*sorted(g))
        result[j] = np.array(days), np.array(target), np.log(np.array(x).T)
    return result


def predict(ref, day, a):
    j = len(a) - 1
    if j in ref:
        dates, answers, x = ref[j]
        ix = np.flatnonzero(dates != day)
        if ix.size:
            d = ((x[ix] - np.log(np.diff(a))) ** 2).sum(axis=1)
            return int(np.median(answers[ix[np.argsort(d, kind="stable")[:21]]]))
    return a[-1] - a[-2]


def label(P, G, visible):
    if not visible:
        return "overdue"
    if 5 * visible <= 4 * min(P, G):
        return "fast"
    if 5 * visible >= 6 * max(P, G):
        return "slow"
    if 9 * P <= 10 * visible <= 11 * P:
        return "normal"
    return "other"


def recovery(a, j, P):
    if j + 2 >= len(a) or not 9 * P <= 5 * (a[j + 1] - a[j]) <= 11 * P:
        return False
    return all(4 * P <= 5 * (a[k] - a[k - 1]) <= 6 * P for k in (j - 1, j, j + 2))


def collect(dataset, ref, shift=0):
    groups, ends, missing = dataset
    disputed = y.src.disputed([m for g in groups.values() for m in g]) | missing
    totals = Counter()
    out = []
    holes = []
    for rec, rows in sorted(groups.items()):
        totals["rows"] += len(rows)
        if rec in y.src.OMIT:
            totals["duplicate"] += len(rows)
            continue
        g = sorted(rows, key=lambda m: m.start)
        t = [clicks(m) for m in g]
        end = ends.get(rec, max(z[-1] for z in t))
        freq = Counter(z[0] for z in t)
        for i, r in enumerate(g):
            if not r.valid:
                totals["invalid"] += 1
                continue
            a = t[i]
            for j in range(2, len(a)):
                p = a[j]
                P = predict(ref, rec[:5], a[: j + 1])
                G = p - a[j - 1]
                # Integer ceiling gives exactly the desired open upper boundary.
                D = p + (8 * P + 4) // 5
                q = a[j + 1] - p if j + 1 < len(a) else 0
                kind = label(P, G, q if q and p + q < D else 0)
                recovered = recovery(a, j, P)
                totals["prefix"] += 1
                if q and 9 * P <= 5 * q <= 11 * P:
                    totals["double"] += 1
                    # After the first run, expose where the recovery screen loses cases.
                    steady = all(
                        4 * P <= 5 * (a[k] - a[k - 1]) <= 6 * P for k in (j - 1, j)
                    )
                    totals["double_steady"] += int(steady)
                    totals["double_steady_next"] += int(steady and j + 2 < len(a))
                    totals["double_next"] += int(j + 2 < len(a))
                if recovered:
                    holes.append((rec, r.line, j, p, P, q))
                if i + 1 == len(g):
                    totals["last"] += 1
                    continue
                s = g[i + 1]
                if not s.valid or r.role == s.role or "?" in (r.role, s.role):
                    totals["role"] += 1
                    continue
                b = [v + shift * MS for v in t[i + 1]]
                if not a[0] < b[0] < p or freq[a[0]] != 1 or freq[t[i + 1][0]] != 1:
                    totals["order"] += 1
                    continue
                if i + 2 < len(g) and t[i + 2][0] <= p:
                    totals["other_start"] += 1
                    continue
                k = bisect_right(b, p)
                if k < 2 or p - b[k - 1] > 350 * MS:
                    totals["history"] += 1
                    continue
                right = D + 400 * MS
                clean = (
                    r not in disputed
                    and s not in disputed
                    and not any(abs(u - v) <= 2 * MS for u, v in product(a, b))
                    and not any(
                        n not in (i, i + 1) and z[0] < right and z[-1] >= a[0]
                        for n, z in enumerate(t)
                    )
                )
                left = D + 50 * MS
                pos = bisect_left(b, left)
                gap = b[pos + 1] - b[pos] if pos + 1 < len(b) and b[pos] < right else 0
                totals[kind] += 1
                if end < right:
                    totals["edge_" + kind] += 1
                out.append(
                    dict(
                        rec=rec,
                        lines=[r.line, s.line],
                        roles=[r.role, s.role],
                        j=j,
                        k=k,
                        p=p,
                        P=P,
                        G=G,
                        age=p - b[k - 1],
                        prev=b[k - 1] - b[k - 2],
                        kind=kind,
                        D=D,
                        q=q,
                        recovery=recovered,
                        clean=clean,
                        covered=end >= right,
                        before=k - bisect_right(b, p - 350 * MS),
                        gap=gap,
                        after=bisect_left(b, right) - pos,
                        extra=end >= D + 450 * MS,
                        earlier=bisect_left(b, D + 350 * MS) - bisect_left(b, D),
                        later=bisect_left(b, D + 450 * MS)
                        - bisect_left(b, D + 100 * MS),
                    )
                )
    print("inventory", shift, dict(totals), "recovered", len(holes))
    return out, holes


def pair(e):
    return e["rec"], tuple(e["lines"])


def ids(e):
    return {(e["rec"], i) for i in e["lines"]}


def distance(e, c, wide=False):
    if ids(e) & ids(c) or abs(e["j"] - c["j"]) > (2 if wide else 1):
        return
    age = abs(e["age"] - c["age"])
    if age > (200 if wide else 100) * MS:
        return
    for key in ("P", "prev"):
        a, b = e[key], c[key]
        if 2 * max(a, b) > (4 if wide else 3) * min(a, b):
            return
    return (
        sum(abs(log(e[k] / c[k])) for k in ("P", "G", "prev"))
        + age / (100 * MS)
        + abs(e["j"] - c["j"])
    )


def matches(rows, kind, mode="main"):
    pool = defaultdict(list)
    for c in rows:
        if c["kind"] == "normal":
            pool[c["rec"][:6], c["k"]].append(c)
    used = set()
    pairs = []
    for e in rows:
        if e["kind"] != kind or mode == "disjoint" and used & ids(e):
            continue
        candidates = []
        for c in pool[e["rec"][:6], e["k"]]:
            if (
                mode == "disjoint"
                and used & ids(c)
                or mode == "section"
                and c["rec"] != e["rec"]
            ):
                continue
            d = distance(e, c, mode == "wide")
            if d is not None:
                candidates.append((d, pair(c), c["j"], c))
        if candidates:
            c = min(candidates)[-1]
            pairs.append((e, c))
            used.update(ids(e) | ids(c))
    return pairs


def split(rows, key):
    by = defaultdict(list)
    for x in rows:
        by[key(x)].append(x)
    return by


def day(z):
    return z[0]["rec"][:5]


def avg(pairs, get):
    return mean(
        mean(Fraction(get(z)) for z in g)
        for g in split(pairs, lambda z: pair(z[0])).values()
    )


def show(name, pairs, metric="after", full=False):
    if not pairs:
        print(name, "empty")
        return
    by = split(pairs, day)
    data = []
    for d, g in sorted(by.items()):
        row = [
            avg(g, lambda z: z[k][key]) for key in (metric, "before") for k in (0, 1)
        ]
        data.append(row)
        if full:
            print(
                "date",
                name,
                d,
                len(g),
                len({pair(a) for a, b in g}),
                *[round(float(x), 6) for x in row],
            )
    E, C, B, U = map(mean, zip(*data))
    print(
        name,
        len(pairs),
        len({pair(a) for a, b in pairs}),
        len({(pair(b), b["j"]) for a, b in pairs}),
        len(by),
        *[round(float(x), 6) for x in (E, C, E - C, B - U)],
    )
    if not full:
        return
    sign = 1 if pairs[0][0]["kind"] == "fast" else -1
    diffs = [sign * (e - c) for e, c, u, v in data]
    observed = sum(diffs)
    vals = [d for d in diffs if d]
    tail = sum(
        sum(v * s for v, s in zip(vals, signs)) >= observed
        for signs in product((-1, 1), repeat=len(vals))
    )
    leave = [(observed - d) / (len(diffs) - 1) for d in diffs] if len(diffs) > 1 else []
    print(
        "directional",
        name,
        round(float(mean(diffs)), 6),
        "wins",
        sum(d > 0 for d in diffs),
        "deletions",
        *[round(float(x), 6) for x in (min(leave), max(leave))] if leave else [],
        "flips",
        tail,
        2 ** len(vals),
    )


def report(name, events, full=False, mode="main"):
    out = {}
    for kind in LABELS:
        matched = matches(events, kind, mode)
        out[kind] = matched
        show(name + "-" + kind, matched, full=full)
        if full:
            for tag, flag in (("early", True), ("late", False)):
                show(
                    tag + "-" + kind,
                    [z for z in matched if (day(z) in y.EARLY) == flag],
                )
            gaps = [(a, b) for a, b in matched if a["gap"] and b["gap"]]
            print(
                kind,
                "gap change ms",
                len(gaps),
                *[
                    round(
                        float(
                            mean(
                                avg(g, lambda z: z[i]["gap"] - z[i]["prev"])
                                for g in split(gaps, day).values()
                            )
                        )
                        / MS,
                        5,
                    )
                    for i in [0, 1]
                    if gaps
                ],
            )
            for key in ("earlier", "later"):
                show(
                    key + "-" + kind,
                    [z for z in matched if all(r["extra"] for r in z)],
                    metric=key,
                )
    for key, condition in (
        ("resumed", lambda a: a["q"] > 0),
        ("ended", lambda a: a["q"] == 0),
        ("recover", lambda a: a["recovery"]),
    ):
        if full or name in ("S04", "S01", "S81A"):
            show(name + "-" + key, [z for z in out["overdue"] if condition(z[0])])
    return out


def main():
    if not __debug__:
        raise RuntimeError("Run without -O")
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("data", type=Path)
    args.add_argument("--other", action="store_true")
    args.add_argument("--log", type=Path)
    opt = args.parse_args()
    sets = y.sources(opt.data, opt.other)
    ref = bank(sets["S19A"][0])
    logs = {}
    for name, dataset in sets.items():
        if name != "S19A" and not opt.other:
            continue
        print("input", name)
        events, holes = collect(dataset, ref)
        valid = [e for e in events if e["covered"]]
        print(
            "eligible",
            dict(Counter(e["kind"] for e in valid)),
            "overdue resumed / recovered",
            sum(e["kind"] == "overdue" and e["q"] > 0 for e in valid),
            sum(e["recovery"] for e in valid),
        )
        comparisons = report(name, valid, name == "S19A")

        def loc(e):
            return [e["rec"], *e["lines"], e["j"]]

        logs[name] = dict(
            events=events,
            holes=holes,
            pairs={k: [[loc(a), loc(b)] for a, b in v] for k, v in comparisons.items()},
        )
        if name == "S04":
            report("trim", [e for e in valid if e["rec"] not in y.TRIM])
        if name != "S19A":
            continue
        first = {}
        for e in valid:
            first.setdefault(e["rec"][:5], e["rec"][:6])
        report("first tag", [e for e in valid if first[e["rec"][:5]] == e["rec"][:6]])
        report("strict", [e for e in valid if e["clean"]])
        report("no edge screen", events)
        for mode in ("disjoint", "section", "wide"):
            report(mode, valid, mode=mode)
        for shift in (-50, 50):
            varied = [e for e in collect(dataset, ref, shift)[0] if e["covered"]]
            left = {tuple(loc(e)) for e in valid}
            right = {tuple(loc(e)) for e in varied}
            print("lost/added", len(left - right), len(right - left))
            report(str(shift), varied)
    if opt.log:
        with opt.log.open("x") as stream:
            json.dump(logs, stream)


if __name__ == "__main__":
    main()
