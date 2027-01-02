"""All largest mutually disjoint samples of T-51. Standard library, Python 3.10+."""
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from itertools import combinations
from pathlib import Path

RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SCANNER = "b7af465d6bc13f211728bdcbdd10f34ae495af0dc93082509103b8f717218c3b"
FAULTS = {52, 129, 110, 471, 556, 1085, 1408, 1671, 1672, 1685, 2641, 2744, 3219}


def checked(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Version mismatch: " + path.name)
    return path


spec = spec_from_file_location(
    "thirdvoice", checked(Path(__file__).resolve().parents[1] / "thirdvoice.py", SCANNER))
original = module_from_spec(spec)
spec.loader.exec_module(original)
S = original.S


@dataclass(frozen=True)
class Node:
    rec: str
    line: int
    used: frozenset
    b: int
    close: int
    hit: int


def inventory(path):
    nodes, marks, exclusions = [], {}, Counter()
    for rec, calls in sorted(original.load(path).items()):
        marks.update({c.row: c for c in calls})
        for t in original.scan(rec, calls, exclusions, False):
            a, b, c = t.rows
            start = marks[a].start
            history = {z.row for z in calls if start - 30*S <= z.start < start}
            nodes.append(Node(rec, a, frozenset(history.union(t.rows)), marks[b].start,
                              t.close, t.outside))
    print("Screen #51 by reason and close flag:", sorted(exclusions.items()))
    assert Counter((x.close, x.hit) for x in nodes) == {(1, 1): 29, (1, 0): 27,
                                                       (0, 1): 48, (0, 0): 84}
    return nodes, marks


def screen(nodes, marks, path):
    index = defaultdict(list)
    with checked(path, RETAG).open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["Tag"] in original.DATES:
                index[r["Tag"], Decimal(r["Whale"])].append(
                    (Decimal(r["TsTo"])*S, r["Bout"].strip()))
    dropped = Counter()
    kept = []
    for x in nodes:
        tag = x.rec[:6]
        rows = [marks[i] for i in x.used]
        matches = [[bout for t, bout in index[tag, m.role] if abs(t - m.start) <= S//1000]
                   for m in rows]
        if any(len(m) != 1 or m[0] == "" for m in matches):
            dropped["unmatched, multiple or missing Bout"] += 1
        elif len({m[0] for m in matches}) != 1:
            dropped["crosses Bout"] += 1
        elif x.used & FAULTS:
            dropped["click fault"] += 1
        elif tag == "sw106a" and max(m.start for m in rows) >= 30625*S:
            dropped["attachment"] += 1
        else:
            kept.append(x)
    print("Strict screen, first reason only:", sorted(dropped.items()))
    return kept


# A table maps (size, close count, close hits, far hits) to
# (number of selections, smallest sorted tuple of A lines).
ZERO = {(0, 0, 0, 0): (1, ())}


def put(table, key, n, lines):
    count, witness = table.get(key, (0, lines))
    table[key] = count + n, min(witness, lines)


def combine(left, right):
    out = {}
    for a, (n, x) in left.items():
        for b, (m, y) in right.items():
            put(out, tuple(i+j for i, j in zip(a, b)), n*m, tuple(sorted(x+y)))
    return out


def largest(nodes):
    """Chronological prefix DP. Earlier nonconflicting nodes must form a prefix."""
    dp = [ZERO]
    for i, x in enumerate(nodes):
        flags = [y.rec != x.rec or (x.used.isdisjoint(y.used) and x.b-y.b > 4*S)
                 for y in nodes[:i]]
        p = sum(flags)
        assert flags == [True]*p + [False]*(i-p)
        take = combine(dp[p], {(1, x.close, x.close*x.hit, (1-x.close)*x.hit):
                               (1, (x.line,))})
        best = max(next(iter(take))[0], next(iter(dp[i]))[0])
        out = {}
        for alternative in (take, dp[i]):
            for key, (n, lines) in alternative.items():
                if key[0] == best:
                    put(out, key, n, lines)
        dp.append(out)
    return dp[-1]


def independent(nodes):
    """Construct edges through row and window indices. Enumerate each component."""
    graph = {x: set() for x in nodes}
    same = defaultdict(list)
    for x in nodes:
        for r in x.used:
            same[x.rec, r].append(x)
    for group in same.values():
        for x in group:
            graph[x].update(group)
    for x, y in combinations(nodes, 2):
        if x.rec == y.rec and max(x.b+S, y.b+S) <= min(x.b+5*S, y.b+5*S):
            graph[x].add(y)
            graph[y].add(x)

    def enumerate_sets(chosen, remaining):
        if not remaining:
            yield chosen
            return
        x = max(remaining, key=lambda z: (len(graph[z]), z.line))
        yield from enumerate_sets(chosen, remaining - {x})
        yield from enumerate_sets(chosen + [x], remaining - graph[x])

    result = Counter({(0, 0, 0, 0): 1})
    remaining = set(nodes)
    components = 0
    while remaining:
        components += 1
        component = {remaining.pop()}
        while True:
            linked = set().union(*(graph[x] for x in component))
            if linked == component:
                break
            component = linked
        remaining -= component
        totals = Counter()
        best = 0
        for choice in enumerate_sets([], component):
            k = len(choice)
            if k > best:
                best, totals = k, Counter()
            if k == best:
                close = [x for x in choice if x.close]
                far = [x for x in choice if not x.close]
                totals[k, len(close), sum(x.hit for x in close), sum(x.hit for x in far)] += 1
        new = Counter()
        for (k, c, h, f), n in result.items():
            for (v, w, a, b), m in totals.items():
                new[k+v, c+w, h+a, f+b] += n*m
        result = new
    return components, result


def describe(table, label, nodes=None):
    signs, values = Counter(), {}
    for (k, c, h, f), (n, lines) in table.items():
        if c in (0, k):
            signs["undefined"] += n
            continue
        diff = Fraction(h, c) - Fraction(f, k-c)
        signs["positive" if diff > 0 else "negative" if diff < 0 else "zero"] += n
        values[diff] = min((lines, h, c, f, k-c), values.get(diff, (lines, h, c, f, k-c)))
    span = [min(values), max(values)] if values else []
    print(label, "N", next(iter(table))[0], "selections", sum(signs.values()),
          "positive/zero/negative/undefined", *(signs[q] for q in
          ("positive", "zero", "negative", "undefined")), "pp",
          *(f"{float(d*100):+.5f}" for d in span))
    if nodes is not None:
        for d in span:
            lines, h, c, f, other = values[d]
            chosen = [x for x in nodes if x.line in lines]
            assert len(chosen) == c+other == len(set(lines))
            assert sum(x.close for x in chosen) == c
            assert sum(x.hit for x in chosen if x.close) == h
            assert sum(x.hit for x in chosen if not x.close) == f
            for x, y in combinations(chosen, 2):
                if x.rec == y.rec:
                    assert not x.used & y.used and abs(x.b-y.b) > 4*S
            print(f"  {h}/{c} vs {f}/{other}", "A lines", *lines)


def audit(nodes, primary):
    unrestricted = ZERO
    fixed = {}
    count = 0
    for tag, date in original.DATES.items():
        day = [x for x in nodes if x.rec.startswith(tag)]
        full = largest(day)
        groups, check = independent(day)
        count += groups
        assert {key: v[0] for key, v in full.items()} == check
        unrestricted = combine(unrestricted, full)
        k = next(iter(full))[0]
        h = sum(x.close for x in day)
        options = sorted({key[1] for key in full})
        c = min(options, key=lambda z: (abs(z*len(day) - k*h), z))
        print(date, "close/all", f"{h}/{len(day)}", "chosen", f"{c}/{k}",
              "possible close", options, "components", groups)
        if day:
            fixed[date] = {key: v for key, v in full.items() if key[1] == c}
    print("Verified all daily counts via graph enumeration. Components:", count)
    if primary:
        assert count == 26
        describe(unrestricted, "Unrestricted", nodes)
    for omit in (None, *fixed):
        total = ZERO
        for day, table in fixed.items():
            if day != omit:
                total = combine(total, table)
        describe(total, "Fixed mix" if omit is None else "Drop "+omit, nodes if omit is None else None)


def test():
    sample = [Node("r", i, frozenset({i, i+1}), i*4*S, i % 2, 1) for i in range(4)]
    assert largest(sample[:2])[(1, 1, 1, 0)][0] == 1
    assert largest(sample[::2]) == {(2, 0, 0, 2): (1, (0, 2))}
    assert sum(v[0] for v in largest(sample).values()) == 3
    assert independent(sample)[1] == Counter({k: v[0] for k, v in largest(sample).items()})


if __name__ == "__main__":
    test()
    all_nodes, calls = inventory(Path(sys.argv[1]))
    audit(all_nodes, True)
    audit(screen(all_nodes, calls, Path(sys.argv[2])), False)
