"""Order constraints for repeated overlaps. Python 3.11+, standard library."""
import csv
import hashlib
import random
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from functools import cache
from itertools import combinations
from pathlib import Path

TAGS = """sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw091b
          sw097a sw100b sw103a sw115b sw133a sw134a""".split()
DAYS = {t: "090+091" if t in {"sw090a", "sw091b"} else t for t in TAGS}
PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


@dataclass(frozen=True)
class Call:
    line: int
    bout: tuple
    focal: int
    form: tuple
    times: tuple  # exact milliseconds


def read(path, field="guy_coda_type"):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Unexpected S19A byte string")
    calls = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            bout = (r["Tag"], r["REC"], r["Bout"])
            kind = r[field] if field else "*"
            if bout[0] not in TAGS or not all(bout) or not kind:
                continue
            if r["Focal"] not in ("0.0", "1.0") or not r["Whale"]:
                continue
            n = F(r["nClicks"])
            if n.denominator != 1 or not 3 <= n <= 41:
                continue
            gaps = [1000 * F(r[f"ICI{k}"] or "0") for k in range(1, 41)]
            used = gaps[:int(n)-1]
            if min(used) < 15 or any(gaps[int(n)-1:]):
                continue
            times = [1000 * F(r["TsTo"])]
            for gap in used:
                times.append(times[-1] + gap)
            form = (F(r["Whale"]), int(n), kind)
            calls[line] = Call(line, bout, int(F(r["Focal"])), form, tuple(times))
    return calls


def design(rows, isolated=False):
    bouts = defaultdict(list)
    for c in rows.values():
        bouts[c.bout].append(c)
    pairs = {}
    for group in bouts.values():
        degree = Counter()
        candidates = []
        for a, b in combinations(group, 2):
            if a.times[-1] <= b.times[0] or b.times[-1] <= a.times[0]:
                continue
            degree.update((a.line, b.line))
            if a.focal == b.focal or a.form[0] == b.form[0]:
                continue
            candidates.append((a, b) if a.focal else (b, a))
        for a, b in candidates:
            if not isolated or degree[a.line] == degree[b.line] == 1:
                pairs[a.line, b.line] = a.bout, a.form, b.form
    groups = defaultdict(list)
    for pair, key in pairs.items():
        groups[key].append(pair)
    units = [(p, q) for g in groups.values() for p, q in combinations(sorted(g), 2)
             if p[0] != q[0] and p[1] != q[1]]
    return pairs, units


def matrix(a, b):
    return {(i, j): y - x for i, x in enumerate(a, 1) for j, y in enumerate(b, 1)}


def limits(p, q):
    """Half the largest minimum margin of each alternating chain, with cells."""
    # Unlike signs have strictly ordered coordinates. Sorting by (i,j)
    # permits every earlier opposite sign as predecessor.
    best = defaultdict(lambda: (0, ()))
    for cell in sorted(p):
        x, y = p[cell], q[cell]
        if x * y >= 0:
            continue
        sign = 1 if x > 0 else -1
        r = min(abs(x), abs(y)) / 2
        for k in (1, 2, 3):
            prev, cells = best[k - 1, -sign]
            if k == 1 or prev:
                witness = (r if k == 1 else min(r, prev), cells + (cell,))
                best[k, sign] = max(best[k, sign], witness)
    ends = ((1, 1), max(p))
    whole = min(abs(t[c]) for t in (p, q) for c in ends) / 2
    if p[ends[0]] * p[ends[1]] >= 0 or any(p[c] * q[c] >= 0 for c in ends):
        whole = 0
    return tuple(max(best[k, -1], best[k, 1]) for k in (2, 3)) + ((whole, ends),)


def evaluate(rows, drop=True, isolated=False):
    pairs, units = design(rows, isolated)
    grids = {pair: matrix(*(rows[r].times for r in pair)) for pair in pairs}
    if drop:
        grids = {k: g for k, g in grids.items() if min(map(abs, g.values())) > 2}
    results = {}
    for p, q in units:
        if p in grids and q in grids:
            results[p + q] = limits(grids[p], grids[q])
    print("eligible rows / pairs / screened pairs / units before screen:",
          len(rows), len(pairs), len(grids), len(units))
    return results


def minimum(edges):
    """Exact minimum hitting set. Splitting by shared rows avoids cross-date growth."""
    @cache
    def solve(todo):
        if not todo:
            return ()
        component = {next(iter(todo))}
        while True:
            rows = set().union(*component)
            larger = {edge for edge in todo if rows.intersection(edge)}
            if larger == component:
                break
            component = larger
        if len(component) < len(todo):
            return solve(frozenset(component)) + solve(todo - component)
        return min(((r,) + solve(frozenset(e for e in todo if r not in e))
                    for r in min(todo)), key=lambda s: (len(s), s))
    return sorted(solve(frozenset(edges)))


def summary(label, results, delta=2):
    counts = [sum(v[k][0] > delta for v in results.values()) for k in range(3)]
    print(label, len(results), len(set().union(*results)), *counts)
    return counts


def shuffles(rows):
    rng = random.Random(4004)
    groups = defaultdict(list)
    for c in rows.values():
        groups[c.bout, c.focal, c.form].append(c.line)
    _, units = design(rows)
    used = sorted({p for u in units for p in u})

    @cache
    def moved(receiver, donor):
        a, b = rows[receiver].times, rows[donor].times
        factor = (a[-1] - a[0]) / (b[-1] - b[0])
        return tuple(a[0] + (x - b[0]) * factor for x in b)

    @cache
    def signs(a, b, da, db):
        values = matrix(moved(a, da), moved(b, db)).values()
        if min(map(abs, values)) <= 2:
            return None
        return tuple(1 if d > 4 else -1 if d < -4 else 0 for d in values)

    samples = []
    for _ in range(999):
        who = {}
        for lines in groups.values():
            donors = lines.copy()
            rng.shuffle(donors)
            who.update(zip(lines, donors))
        grids = {(a, b): signs(a, b, who[a], who[b]) for a, b in used}
        rigid = rates = 0
        for p, q in units:
            if grids[p] is None or grids[q] is None:
                continue
            # Changes of direction among the nonzero disagreements, in cell order.
            previous = flips = 0
            for x, y in zip(grids[p], grids[q]):
                if x * y < 0:
                    flips += previous * x < 0
                    previous = x
            rigid += flips >= 1
            rates += flips >= 2
        samples.append((rigid, rates))
    for k, scores in enumerate(zip(*samples)):
        s = sorted(scores)
        print("rigid" if not k else "rates", "ranks 25, 500, 975:", s[24], s[499], s[974])


def main(path):
    rows = read(path)
    results = evaluate(rows)
    print("panel / units / distinct rows / rigid / rates / endpoints")
    summary("main", results)
    days = dict.fromkeys(DAYS.values())
    for day in days:
        one = {e: v for e, v in results.items() if DAYS[rows[e[0]].bout[0]] == day}
        summary(day, one)
    for d in (0, 1, 2, 5, 10, 20, 50):
        summary(f"error={d}ms", results, d)
    for k, label in enumerate(("rigid", "rates", "endpoints")):
        value, edge, cells = max(((v[k][0], e, v[k][1]) for e, v in results.items()),
                                 default=(0, (), ()))
        print(label, "supremum ms:", float(value), "lines and cells:", (edge, cells) if value else "-")
        if k < 2:
            edges = [e for e, v in results.items() if v[k][0] > 2]
            cover = minimum(edges)
            assert all(set(e).intersection(cover) for e in edges)
            print("minimum exceptions:", len(cover), cover)
    summary("no duplicate screen", evaluate(rows, drop=False))
    summary("decision tree", evaluate(read(path, "decision_tree_coda_type")))
    summary("count only", evaluate(read(path, None)))
    summary("without sw061b", {e: v for e, v in results.items() if rows[e[0]].bout[0] != "sw061b"})
    summary("isolated", evaluate(rows, isolated=True))
    shuffles(rows)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
