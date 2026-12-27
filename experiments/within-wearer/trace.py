"""Cross-check the carryover audit from T-3022's independent B reconstruction."""
from collections import defaultdict
from fractions import Fraction as F
from itertools import groupby
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import sources, origins, outcome, deployment_limits, rate_delta


def rebuild(root, may):
    data = list(sources(root, may))
    if not may:
        limits, ids = deployment_limits(root)
    for day, events, u in data:
        tag = events[0].tag
        if not may:
            on, off = limits["sw"+day[-2:]+"_"+tag[2:]]
            if ids[tag] <= 0 or ids[tag] == 9999:
                continue
        wearers = [r for r in events if r.focal == 1]
        successor = dict(zip(wearers, wearers[1:]))
        cluster, reach = {}, None
        for r in events:
            if reach is None or r.start-reach > 30*u:
                start = r.start
            cluster[r] = start
            reach = r.reach if reach is None else max(reach, r.reach)
        for w, pre in origins(events, u):
            b, e = w.start, w.end
            if cluster[w] > b-7*u or (not may and (b-7*u < on*u or e+4*u >= off*u)):
                continue
            a = [r for r in pre if r.focal == 0]
            g = {r.line for r in a if b-7*u < r.start <= b-u}
            x = {r.line: r.start for r in a if b-u < r.start <= b and
                 any(b <= t <= e for t in r.clicks)}
            yield (w.unit, cluster[w]), w, successor.get(w), g, x, outcome(w, pre, events, u), u


def summarize(mode, rows):
    groups = defaultdict(list)
    spells = triples = complete = ordered = reverse = 0
    for key, block in groupby(rows, lambda v: v[:2]):
        parts = []
        for g, run in groupby(block, lambda v: v[2]):
            chunk = list(run)
            groups[key[0]].extend(chunk)
            score = rate_delta(chunk)
            parts.append((2*g-1)*score[0] if score else None)
        spells += len(parts)
        for t in zip(parts, parts[1:], parts[2:]):
            triples += 1
            if None not in t:
                complete += 1
                ordered += min(t) > 0
                reverse += max(t) < 0
    print(mode, "cells 00,01,10,11 hits/known/all", end="")
    for c in range(4):
        ys = [v[4] for v in rows if 2*v[2]+v[3] == c]
        print(f" {ys.count(1)}/{len(ys)-ys.count(-1)}/{len(ys)}", end="")
    print()
    support = units = 0
    den = lo = hi = F()
    for group in groups.values():
        a, b = (rate_delta([v for v in group if v[2] == g]) for g in (0, 1))
        if a and b:
            units += 1
            support += sum(r[-1] >= 0 for r in group)
            w = 1/(1/a[1]+1/b[1])
            den += w
            lo += a[0]*w
            hi += b[0]*w
    print("units known, low high interaction", units, support,
          *(f"{float(d/den):+.8f}" if den else "-" for d in (lo, hi, hi-lo)))
    print("spells triples complete ordered reverse", spells, triples, complete, ordered, reverse)


def trace(root, may):
    counts = defaultdict(lambda: [0]*4)
    variants = [[], [], []]
    for key, block in groupby(rebuild(root, may), lambda r: r[0]):
        history, prev = {}, {}
        for i, (_, w, nxt, g, x, y, u) in enumerate(block):
            assert g & history.keys() == {k for k, s in history.items() if u <= w.start-s < 7*u}
            if i:
                shared = g.intersection(prev)
                assert shared == {k for k, s in prev.items() if u <= w.start-s < 7*u}
                actual = w is next_b
                conditions = {"links": True, "actual": actual, "actual-hit": actual and hit,
                              "low-to-high": low and bool(g),
                              "actual-hit-low-to-high": low and bool(g) and actual and hit}
                for label, ok in conditions.items():
                    if ok:
                        stats = [1, bool(prev), bool(shared), bool(g) and shared == g]
                        counts[label] = [a+b for a, b in zip(counts[label], stats)]
            for out, new in zip(variants, (g, g.difference(prev), g.difference(history))):
                out.append((*key, bool(new), bool(x), y))
            history.update(x)
            prev, next_b, hit, low = x, nxt, y == 1, not g
    print("May" if may else "early", "total priorX shared sole")
    for label, tally in counts.items():
        print(label, *tally)
    for mode, rows in zip(("original", "minus-last", "minus-all"), variants):
        print("G removed", sum(r[2] for r in variants[0])-sum(r[2] for r in rows))
        summarize(mode, rows)


if __name__ == "__main__":
    for may in [False, True]:
        trace(Path(sys.argv[1]), may)
