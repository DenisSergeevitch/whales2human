"""Second algorithms, same analyst. Share normalized readers; no new recording."""

import runpy
import sys
from collections import Counter, defaultdict
from itertools import combinations, pairwise
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

ROOT = Path(__file__).resolve().parent


def exchange_count(grid):
    if not grid or not grid[0]:
        return 0
    m = maximum_bipartite_matching(csr_matrix(grid), perm_type="column")
    return int(np.count_nonzero(m >= 0))


def lands(t, u, k):
    if len(u) < 2 or not t[k - 1] + 20000 <= u[0] <= t[k] - 20000:
        return False
    if any(y < x + 15000 for v in (u, t) for x, y in pairwise(v)):
        return False
    delta = np.subtract.outer(u, t)
    if (abs(delta) < 3000).any():
        return False
    lags = delta[delta > 0]
    copies = np.any(abs(delta[:, :, None] - lags) < 5000, axis=1).sum(axis=0)
    return not (copies >= min(4, len(u))).any()


def exchange(rows, audit):
    # Start from the entrant, then find all targets already in progress.
    by = defaultdict(list)
    for r in rows:
        by[r.file].append(r)
    main = audit["select"](rows)[0]
    check = set()
    dates = Counter()
    tot = Counter()
    for f, v in sorted(by.items()):
        left, right = [], []
        targets = [r for r in v if r.focal and r.allowed and len(r.t) == 5]
        for a in v:
            if not a.allowed:
                continue
            for b in targets:
                if not b.t[1] < a.t[0] < b.t[3]:
                    continue
                if any(
                    q != b
                    and q != a
                    and not (q.t[-1] + 250000 < b.t[0] or q.t[0] - 250000 > b.t[-1])
                    for q in v
                ):
                    continue
                for k, store in [(2, left), (3, right)]:
                    if lands(b.t, a.t, k):
                        check.add((f, b.line, a.line, k))
                        store.append((b.t, np.array(a.t) - b.t[0]))
        grid = [
            [
                abs(b[0] - d[0]) <= 120000000
                and lands(b, r + b[0], 3)
                and lands(d, q + d[0], 2)
                for d, r in right
            ]
            for b, q in left
        ]
        count = exchange_count(grid)
        pairs = [p for p in main if p.b.file == f]
        edges = {
            x: [y for y in pairs if y.k == 3 and audit["swap"](x, y)]
            for x in pairs
            if x.k == 2
        }
        if (
            sum(map(len, edges.values())) != sum(map(sum, grid))
            or len(audit["solve"](edges)) != count
        ):
            raise ValueError("edge totals or maximum differ in " + f)
        dates[v[0].day] += count
        tot.update(
            ceiling=min(len(left), len(right)), edges=sum(map(sum, grid)), pairs=count
        )
    if check != {(p.b.file, p.b.line, p.a.line, p.k) for p in main}:
        raise ValueError("different eligible episodes")
    print(
        "same keys",
        len(check),
        "ceiling",
        tot["ceiling"],
        "edges",
        tot["edges"],
        "max",
        tot["pairs"],
        "groups",
        sum(v > 0 for v in dates.values()),
    )


def decoy(b, Q):
    # Hold out the nearest row first, then omit each of the others.
    examples = np.stack([b, Q[0]])
    q = Q[1:]
    changes = []
    for i in range(len(q)):
        centre = np.median(np.delete(q, i, axis=0), axis=0)
        excess = np.abs(examples - centre) - np.abs(q[i] - centre)
        changes.append(100 * (excess[:, 1] - excess[:, 0]))
    return np.mean(changes, axis=0)


def paired(data, tag):
    count = Counter(q for q, _ in data.values())
    print("sham unique/max uses", len(count), max(count.values()))
    pairs = defaultdict(list)
    for key, (_, ds) in data.items():
        pairs[key[0]].append(ds)
    dates = sorted(pairs)
    size = np.array([len(pairs[d]) for d in dates])
    v = np.array([np.mean(pairs[d], axis=0) for d in dates])

    def line(label, r):
        print(label, "real sham diff", *(f"{x:+.6f}" for x in (*r, r[0] - r[1])))

    for power in [0, 0.5, 1] if tag else [1]:
        w = size**power
        line("power " + str(power), np.average(v, axis=0, weights=w))
        if not tag:
            continue
        dif = (v[:, 0] - v[:, 1]) * w / w.sum()
        sums = np.zeros(1)
        for delta in dif:
            sums = np.r_[sums + delta, sums - delta]
        print("paired tail", np.mean(abs(sums) >= abs(dif.sum()) - 1e-10))
        print(
            "omissions",
            " ".join(
                d + ":" + format((dif.sum() - x) / (1 - wi / w.sum()), "+.4f")
                for d, x, wi in zip(dates, dif, w, strict=True)
            ),
        )
        if power == 0:
            for d, values in zip(dates, v, strict=True):
                line(d, values)


def different(calls, tag, mode, excluded, sham=None):
    quiet = defaultdict(list)
    todo = []
    grouped = defaultdict(list)
    for r in calls:
        grouped[r.group].append(r)
    for clock in grouped.values():
        spans = np.array([(c.marks[0], c.marks[-1]) for c in clock])
        for i, b in enumerate(clock):
            if len(b.marks) < 5 or not b.focal:
                continue
            if tag and mode == "restricted" and b.row in excluded:
                continue
            t = np.asarray(b.marks)
            ok = (spans[:, 0] <= t[-1] + 0.25) & (spans[:, 1] >= t[0] - 0.25)
            ok[i] = False
            g = np.log(np.diff(t))
            group = (b.day, len(g))
            if not ok.any():
                quiet[group].append((b.row, g))
                continue
            if not tag and mode == "restricted" and ok.sum() != 1:
                continue
            js = np.flatnonzero(ok)
            first = clock[js[spans[js, 0].argmin()]]
            if tag and mode == "restricted" and first.row in excluded:
                continue
            onset = first.marks[0]
            k = t.searchsorted(onset) - 1
            if not 0 < k < len(g) - 1 or min(abs(t - onset)) < 0.020:
                continue
            if any(
                clock[j].who == b.who
                or (abs(np.subtract.outer(clock[j].marks, t)) < 0.003).any()
                for j in js
            ):
                continue
            todo.append((group, b.row, first.row, k, g))
    result = {}
    for group, b, a, k, g in todo:
        bank = sorted(quiet[group])
        if len(bank) < 3:
            continue
        q = np.stack([x[1] for x in bank])
        jj = [k - 1, k + 1]
        distance = np.delete(abs(q - g), jj, axis=1).mean(axis=1)
        near = np.argsort(distance, kind="stable")[:8]
        near = near[distance[near] <= 0.15]
        if len(near) < 3:
            continue
        Q = q[near][:, jj]
        if mode != "untrimmed" and abs(g[jj] - np.median(Q, axis=0)).max() > 0.4:
            continue
        if sham is not None:
            sham[group[0], b, a, k + 1] = (bank[near[0]][0], decoy(g[jj], Q))
        # Each (n-1)-subset votes once for the case and the unused control.
        losses = []
        for keep in combinations(range(len(Q)), len(Q) - 1):
            hold = sum(range(len(Q))) - sum(keep)
            mid = np.median(Q[list(keep)], axis=0)
            err = 100 * abs(np.array([g[jj], Q[hold]]) - mid)
            losses.append(
                [*err.T.ravel(), *np.maximum(0, np.array([5, 10]) - err[1, 1])]
            )
        l = np.mean(losses, axis=0)
        result[group[0], b, a, k + 1] = (
            {bank[i][0] for i in near},
            np.insert(l, 4, l[2] - l[3] - l[0] + l[1]),
        )
    return result


def check_scatter(s, csv, xlsx):
    parent, bad = s["sources"]()
    for name, calls in parent["panels"](csv, xlsx).items():
        tags = name.startswith("tags")
        for mode in ["primary", "untrimmed", "restricted"]:
            source = s["sample"](parent, calls, tags, mode, bad)[0]
            sham = {} if mode == "primary" else None
            rebuilt = different(calls, tags, mode, bad, sham)
            if len(source) != len(rebuilt):
                raise ValueError((name, mode, len(source), len(rebuilt)))
            err = 0
            for day, b, a, k, donors, _, metrics in source:
                bank, m = rebuilt[day, b, a, k]
                if bank != set(donors):
                    raise ValueError(("matches", day, b))
                if sham is not None and sham[day, b, a, k][0] != donors[0]:
                    raise ValueError("sham donor disagreement")
                err = max(err, max(abs(m - metrics)))
            if err > 1e-8:
                raise ValueError(("metrics", err))
            d = defaultdict(list)
            for key, (_, v) in rebuilt.items():
                d[key[0] if tags else "all"].append(v[4])
            val = np.array([np.mean(x) for x in d.values()])
            print(
                name,
                mode,
                "same keys and donors",
                len(source),
                "max error",
                f"{err:.2g}",
                "D",
                f"{val.mean():+.6f}",
            )
            if sham is not None:
                paired(sham, tags)
            if tags and mode == "primary":
                sums = np.zeros(1)
                for z in val:
                    sums = np.concatenate([sums + z, sums - z])
                print(
                    "whole-date tail",
                    np.mean(abs(sums / len(val)) >= abs(val.mean()) - 1e-10),
                )


if __name__ == "__main__":
    audit = runpy.run_path(str(ROOT / "audit.py"))
    for name, rows in audit["rehearsal"](*sys.argv[1:]):
        print(name, end=" ")
        exchange(rows, audit)
    check_scatter(runpy.run_path(str(ROOT / "scatter.py")), *sys.argv[1:])
