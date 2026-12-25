"""T-833. Vary the information used to select one view of a coda."""
import csv
import runpy
import sys
from fractions import Fraction
from itertools import combinations, permutations, product
from pathlib import Path

w01 = runpy.run_path(str(Path(__file__).with_name("closing.py")))


def load(path):
    # Keep the exact W01 time arithmetic and the CSV line numbers.
    days = {d: [] for d in sorted(set(w01["DATES"].values()))}
    rows = w01["source_rows"]("dominica", path)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        ids = (i for i, row in enumerate(csv.DictReader(stream), 2)
               if row["REC"][:6] in w01["DATES"] and int(row["nClicks"]) >= 9)
        for i, (day, tag, gaps) in zip(ids, rows, strict=True):
            days[day].append((i, tag, gaps))
    return days


def select(rows, blind):
    seen, calls, removed = [], {}, {}
    for i, tag, g in rows:
        key = g[:8] if blind else g
        for j, other, h in seen:
            if (tag != other and len(key) == len(h)
                    and all(abs(a-b) < .002 for a, b in zip(key, h))):
                removed[i] = j
                break
        else:
            seen.append((i, tag, key))
            if w01["opening"](g) is None or max(g[:2]) > .23 + 1e-10:
                continue
            rounded = [round(x, 7) for x in g]
            pace = w01["opening"](rounded)
            if pace is not None:
                calls[i] = rounded, pace
    return calls, removed


def score(calls, detail=False):
    issued = correct = matched = hits = 0
    expected = Fraction()
    for i, (g, pace) in calls.items():
        k = next((k for k in range(8, len(g)+1) if g[k-1] >= .1), None)
        if k is None:
            continue
        issued += 1
        hit = len(g)-k <= 2
        correct += hit
        peers = []
        for j, (h, p) in calls.items():
            if len(h) < k or max(h[7:k]) >= .1:
                continue
            t, d = abs(sum(g[:k])-sum(h[:k])), abs(p-pace)
            if t <= .1 and d <= .01:
                peers.append((t+4*d, j, len(h)-k <= 2))
        near = sorted(peers, key=lambda x: x[0])[:3]
        if near:
            matched += 1
            hits += hit
            expected += Fraction(sum(x[2] for x in near), len(near))
        if detail:
            print("row", i, "left", len(g)-k, "peers", [x[1] for x in near])
    return len(calls), issued, correct, matched, hits, expected, hits-expected


def audit(days, blind):
    scores = []
    for day, rows in days.items():
        calls, removed = select(rows, blind)
        print(day, "rows", len(rows), "removed", removed,
              "CSV score", score(calls, "--details" in sys.argv))
        tags = sorted({r[1] for r in rows})
        variants = []
        for order in permutations(tags):
            ordered = sorted(rows, key=lambda r: order.index(r[1]))
            alt, _ = select(ordered, blind)
            variants.append(score(alt))
            print(order, "changed eligible rows", sorted(calls.keys() ^ alt.keys()),
                  "score", variants[-1])
        scores.append(variants)
    totals = [tuple(map(sum, zip(*v))) for v in product(*scores)]
    print("orders", len(totals), "ranges", [(min(c), max(c)) for c in zip(*totals)])
    for i, day in enumerate(days):
        sub = scores[:i] + scores[i+1:]
        print("omit", day, "min matched", sum(min(v[3] for v in a) for a in sub),
              "min surplus", sum(min(v[-1] for v in a) for a in sub))


def local(day, rows):
    edges = [(i, j) for (i, a, g), (j, b, h) in combinations(rows, 2)
             if a != b and all(abs(x-y) < .002 for x, y in zip(g[:8], h[:8]))]
    if len(set(sum(edges, ()))) != 2*len(edges):
        raise ValueError("Overlapping conflicts")
    eligible = {r[0] for r in rows if select([r], True)[0]}
    active = [e for e in edges if eligible.intersection(e)]
    outcomes = set()
    for excluded in product(*active):
        kept = [r for r in rows if r[0] not in excluded]
        outcomes.add(score(select(kept, True)[0]))
    print(day, "edges", edges, "active", active, "choices", 2**len(active),
          "scores", sorted(outcomes))


if __name__ == "__main__":
    data = load(Path(sys.argv[1]))
    for prefix in (False, True):
        print("prefix" if prefix else "whole")
        audit(data, prefix)
    for day, rows in data.items():
        local(day, rows)
