"""Do the original quiet-stop calipers determine the sign of the Blake bearing comparison?"""
import csv
import hashlib
from pathlib import Path
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from statistics import mean

FILES = {
    "experiments/turn-to-hunter/minutes.csv":
        "4aace657af55a490e94b0aa9767f7eb5203352ba5b83f72771f0da766f43cad3",
}


def load(path):
    f = Path(path)
    if hashlib.sha256(f.read_bytes()).hexdigest() != FILES[path]:
        raise ValueError(f"Unexpected input {path}")
    with f.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


table1,  = map(load, FILES)


def decompose(i, row):
    assert row["recording"][:8].isdigit() and row["a"] and row["b"]
    assert int(row["kind"]) in range(4)
    values = [Decimal(row[f]) for f in ("second", "before", "after", "a_minus_b_deg")]
    assert all(x.is_finite() for x in values)
    t, before, after, signed = values
    source = row["recorder"], row["recording"]
    key = row["buzz"] if row["what"] == "buzz" else (*source, t)
    assert key
    return key, t, before, after-before, abs(signed), source, (row["a"], row["b"]), i


def edges(left, right):
    for u, t, x, change, angle, source, labels, i in left:
        for v, s, y, other, side, recording, pair, j in right:
            same = source == recording
            gap, bearing = abs(x-y), abs(angle-side)
            if gap > Decimal("0.5") or bearing > 15 or (same and abs(t-s) < 190):
                continue
            order = (not (same and labels == pair), not same, gap, bearing, i, j)
            yield order, u, v, Fraction(gap), Fraction(change-other)


def greedy(graph):
    used, taken = set(), []
    for rank, u, v, gap, outcome in sorted(graph):
        if u not in used and v not in used:
            used.update((u, v))
            taken.append(outcome)
    return len(taken), mean(taken)


def costs(graph, balance, sign):
    # Lexicographic cost. Each component is an exact rational.
    for _, u, v, gap, outcome in graph:
        yield u, v, (gap if balance else 0, sign * outcome)


def add(x, y):
    return x[0] + y[0], x[1] + y[1]


def subsets(items):
    # Each step commits at most one partner for one silent anchor.
    bits = {}
    groups = defaultdict(list)
    for u, v, c in items:
        bits.setdefault(u, 1 << len(bits))
        groups[v].append((bits[u], c))
    states = {0: (0, 0)}
    for choices in groups.values():
        updated = states.copy()
        for mask, cost in states.items():
            for bit, c in choices:
                if mask & bit:
                    continue
                value = add(cost, c)
                if mask | bit not in updated or value < updated[mask | bit]:
                    updated[mask | bit] = value
        states = updated
    best = {}
    for mask, value in states.items():
        n = mask.bit_count()
        if n not in best or value < best[n]:
            best[n] = value
    return best


def flow(items):
    # Independent successive shortest paths. Reverse arcs undo earlier assignments.
    source, sink = object(), object()
    arcs = [(source, u, (0, 0)) for u in {x[0] for x in items}]
    arcs += list(items)
    arcs += [(v, sink, (0, 0)) for v in {x[1] for x in items}]
    vertices = {slot for a, b, _ in arcs for slot in (a, b)}
    result = {0: (0, 0)}
    while True:
        dist, via = {source: (0, 0)}, {}
        for _ in range(len(vertices)):
            changed = False
            for index, (a, b, c) in enumerate(arcs):
                if a in dist and (b not in dist or add(dist[a], c) < dist[b]):
                    dist[b] = add(dist[a], c)
                    via[b] = index
                    changed = True
            if not changed:
                break
        assert not changed
        if sink not in dist:
            return result
        b = sink
        while b != source:
            i = via[b]
            a, _, c = arcs[i]
            arcs[i] = b, a, (-c[0], -c[1])
            b = a
        result[len(result)] = add(result[len(result) - 1], dist[sink])


cells = defaultdict(lambda: ([], []))
for i, r in enumerate(table1):
    if not r["recorder"].startswith("BLE"):
        continue
    if r["what"] == "silent" or (r["what"] == "buzz" and r["a_stops"] == "yes"):
        cell = r["recorder"], r["recording"][:8], int(r["kind"])
        cells[cell][int(r["what"] == "silent")].append(decompose(i, r))
graphs = defaultdict(list)
for (_, date, _), (left, right) in cells.items():
    graphs[date].extend(edges(left, right))
print("input, eligible buzz, eligible quiet", len(table1),
      *(sum(len(g[j]) for g in cells.values()) for j in range(2)))
print("unsupported dates", *sorted(d for d, g in graphs.items() if not g))
graphs = {d: g for d, g in graphs.items() if g}
assert len(graphs) == 15 and sum(map(len, graphs.values())) == 263
stats = []
sizes = []
print("date edges greedy-N max-N greedy fixed-low/high max-low/high balanced-low/high")
for date, graph in sorted(graphs.items()):
    target, baseline = greedy(graph)
    results = {}
    for balance in (False, True):
        for sign in (1, -1):
            items = list(costs(graph, balance, sign))
            best = subsets(items)
            assert best == flow(items)
            results[balance, sign] = best
    maximum = max(best)
    sizes.append((target, maximum))
    values = [baseline]
    for balance, k in ((False, target), (False, maximum), (True, target)):
        values.extend(sign * results[balance, sign][k][1] / k for sign in (1, -1))
    assert values[1] <= baseline <= values[2]
    stats.append(values)
    print(date, len(graph), target, maximum, *(f"{float(x):+.4f}" for x in values))
assert sum(a for a, b in sizes) == 57
print("greedy / max size", *map(sum, zip(*sizes)))
for label, column in zip(("greedy", "fixed low", "fixed high", "max low", "max high",
                          "balanced low", "balanced high"), zip(*stats)):
    loo = [(sum(column)-x)/(len(column)-1) for x in column]
    print(label, "%.6f range %.6f to %.6f" % (mean(column), min(loo), max(loo)))
