"""A fixed cheapest answer vector that forces 122 adaptive queries at E=2.

Independent reader, explicit label enumeration and a counting lower bound.
Optionally verify a generated trees.json on every affordable answer vector.
"""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, permutations
import json
from pathlib import Path
import sys


def load(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("Unexpected version of "+path.name)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def roster(folder):
    labels = load(folder/"s19a.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    pairs = load(folder/"pairs.csv", "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    rows = dict(enumerate(labels, 2))
    times = {i: Fraction(r["TsTo"]) for i, r in rows.items()}
    panel = {i: (r["Tag"], r["REC"], r["Bout"]) for i, r in rows.items()}
    local = defaultdict(list)
    for i in rows:
        local[panel[i]].append(i)
    by_date = defaultdict(lambda: defaultdict(list))
    for link in pairs:
        if link["table"] == "S19A":
            i, j = int(link["line"]), int(link["other_line"])
            a, b = rows[i]["Tag"], rows[j]["Tag"]
            assert (a, b) == (link["tag"], link["other_tag"]) and a[:-1] == b[:-1]
            by_date[a[:-1]][a, b].append((i, j))

    def unique(links):
        return [(i, j) for i, j in links if sum(x == i or y == j for x, y in links) == 1]

    def reason(triples):
        # A closed time interval in the original view must contain exactly U,V,W.
        for i, j, k in triples:
            if not times[i] < times[j] < times[k]:
                return "order"
            if {z for z in local[panel[i]] if times[i] <= times[z] <= times[k]} != {i, j, k}:
                return "order"
        if any(times[j]-times[i] > 7 or times[k]-times[j] > 4 for i, j, k in triples):
            return "horizon"
        gaps = {}
        for i, j, k in triples:
            for z in (i, j):
                try:
                    gaps[z] = Fraction(rows[z]["ICI1"])
                    if int(rows[z]["nClicks"]) < 2 or gaps[z] <= 0:
                        return "gap"
                except (ValueError, ZeroDivisionError):
                    return "gap"
        if any(times[i]+gaps[i] >= times[j] for i, j, k in triples):
            return "lateU"
        if any(times[j]+gaps[j] >= times[k] for i, j, k in triples):
            return "lateV"
        x, y = [gaps[j]-gaps[i] for i, j, k in triples]
        return "keep" if x*y > 0 else "sign"

    totals, dates = Counter(), Counter()
    blocks = {}
    for day, options in sorted(by_date.items()):
        totals["all"] += sum(map(len, options.values()))
        candidates = {tags: unique(seq) for tags, seq in options.items()}
        tags = min(candidates, key=lambda t: (-len(candidates[t]), t))
        groups = defaultdict(list)
        for i, j in candidates[tags]:
            groups[panel[i], panel[j]].append((i, j))
        for raw in groups.values():
            links = sorted(raw, key=lambda pair: (times[pair[0]], pair[0]))
            totals["links"] += len(links)
            ends = []
            for j in range(2, len(links)):
                result = reason(list(zip(*links[j-2:j+1])))
                totals[result] += 1
                if result == "keep":
                    ends.append(j)
            dates[day] += len(ends)
            names = [(rows[i]["Whale"], rows[j]["Whale"]) for i, j in links]
            assert all(x.isdigit() and y.isdigit() for x, y in names)
            key = day, links[0][0]
            assert key not in blocks
            blocks[key] = names, ends
    assert len(blocks) == 43
    assert totals == Counter(all=461, links=447, order=13, horizon=178,
                             lateU=15, lateV=37, sign=3, keep=116)
    assert dates == Counter(sw119=29, sw078=1, sw090=55, sw091=30, sw133=1)
    return blocks


def assignments(names):
    """All partial matchings, by cardinality, with the full block price."""
    left, right = [sorted(set(col)) for col in zip(*names)]
    for n in range(min(len(left), len(right))+1):
        for a in combinations(left, n):
            for b in permutations(right, n):
                match = dict(zip(b, a))
                views = [(x, match.get(y, "_"+y)) for x, y in names]
                yield sum(x != y for x, y in views), views


def answers(views, edges, cap):
    """Enumerate labels directly at all positions touched by a question."""
    pos = sorted({j for pair in edges for j in pair})
    # At most two positions can use a symbol absent from every local view.
    names = {z for i in pos for z in views[i]} | {"fresh1", "fresh2"}
    choices = {}
    for i in pos:
        x, y = views[i]
        choices[i] = [(z, int(z != x)+int(z != y)-int(x != y)) for z in names]
    chosen, result = {}, {}

    def walk(index, paid):
        if index == len(pos):
            bits = sum(1 << k for k, (x, y) in enumerate(edges) if chosen[x] == chosen[y])
            result[bits] = min(result.get(bits, cap+1), paid)
            return
        i = pos[index]
        for z, cost in choices[i]:
            if paid+cost <= cap:
                chosen[i] = z
                walk(index+1, paid+cost)

    walk(0, 0)
    return result


def local_data(ends, maps):
    edges = sorted({e for k in ends for e in combinations(range(k-2, k+1), 2)})
    tables = [answers(labels, edges, 2-inc) for inc, labels in maps]
    cost = {}
    for (inc, _), table in zip(maps, tables, strict=True):
        for key, price in table.items():
            cost[key] = min(cost.get(key, 3), price+inc)
    # A split must never charge for the same map twice. One cheapest map
    # must dominate even the other maps' prices *without* their map charge.
    optimal = {i for i, t in enumerate(tables) if maps[i][0] == 0 and
               all(t.get(p, 3) <= v for alt in tables for p, v in alt.items())}
    target = {}
    for key in cost:
        eq = {pair: (key >> j) & 1 for j, pair in enumerate(edges)}
        target[key] = tuple(eq[k-2, k]-eq[k-1, k] for k in ends)
    return (edges, cost, target), optimal


def components(blocks):
    base, stock = 0, {}
    for (day, line), (names, ends) in blocks.items():
        options = list(assignments(names))
        floor = min(p for p, _ in options)
        base += floor
        if not ends:
            continue
        maps = [(p-floor, v) for p, v in options if p <= floor+2]
        runs = []
        for k in ends:
            if not runs or k-runs[-1][-1] > 2:
                runs.append([])
            runs[-1].append(k)
        tables = {tuple(g): local_data(g, maps) for g in runs}
        # Split only if a *single* cheapest map works for all the runs.
        if len(runs) > 1 and not set.intersection(*(v for _, v in tables.values())):
            tables = {tuple(ends): local_data(ends, maps)}
        for group, (table, _) in tables.items():
            stock[day, line, group] = table
    assert base == 63 and len(stock) == 42
    print("Blocks", len(blocks), "components", len(stock), "base", base)
    print("Distinct local answer keys", sum(len(c) for _, c, _ in stock.values()))
    return stock


def clusters(differences):
    """Keep minimal supports and collect ones joined by overlapping questions."""
    todo = [z for z in differences if all(t == z or t & z != t for t in differences)]
    while todo:
        cluster = [todo.pop()]
        for support in cluster:
            for item in todo.copy():
                if support & item:
                    cluster.append(item)
                    todo.remove(item)
        incidence = Counter(j for z in cluster for j in range(z.bit_length()) if z >> j & 1)
        yield len(cluster), max(incidence.values())


def forced(table):
    _, cost, target = table
    best = -1
    for p in sorted(key for key in cost if cost[key] == 0):
        supports = {p ^ q for q in cost if target[q] != target[p]}
        parts = list(clusters(supports))
        price = sum((n+r-1)//r for n, r in parts)
        if price > best:
            best, chosen, stats = price, p, parts
    return best, chosen, stats


def lower(stock):
    totals, sizes, truth = Counter(), Counter(), {}
    for key, table in stock.items():
        count, truth[key], stats = forced(table)
        totals[key[0]] += count
        sizes.update(stats)
    for (n, r), multiplicity in sorted(sizes.items()):
        print("Rivals", n, "max hit", r, "clusters", multiplicity,
              "required", multiplicity*((n+r-1)//r))
    for day, cost in sorted(totals.items()):
        print("Required", day, cost)
    assert sum(totals.values()) == 122
    print("One cheapest vector forces", sum(totals.values()))
    return truth


def counts(stock):
    answer_counts = None
    for indicator in ("answer", "score"):
        coeff = [1, 0, 0]
        for _, cost, target in stock.values():
            cheapest = {}
            for p, k in cost.items():
                label = p if indicator == "answer" else target[p]
                cheapest[label] = min(cheapest.get(label, 3), k)
            hist = Counter(cheapest.values())
            coeff = [sum(coeff[j]*hist[i-j] for j in range(i+1)) for i in range(3)]
        print("Global", indicator, "vectors by minimum extra price", *coeff, "total", sum(coeff))
        if indicator == "answer":
            answer_counts = coeff
    return answer_counts


def inspect_tree(root, cap, table):
    edges, cost, target = table
    results = {}

    def descend(node, pool, seen):
        assert pool
        if "ask" not in node:
            assert set(node) == {"d", "debit"}
            assert {target[p] for p in pool} == {tuple(node["d"])}
            assert type(node["debit"]) is int and min(cost[p] for p in pool) == node["debit"]
            for p in pool:
                assert p not in results
                results[p] = node["debit"], len(seen)
            return
        assert set(node) == {"ask", "same", "different"}
        j = edges.index(tuple(node["ask"]))
        assert j not in seen
        yes = {p for p in pool if p >> j & 1}
        descend(node["same"], yes, seen | {j})
        descend(node["different"], pool-yes, seen | {j})

    keys = {p for p in cost if cost[p] <= cap}
    descend(root, keys, set())
    assert results.keys() == keys
    return results


def check_policy(stock, truth, answer_counts, path):
    policy = json.loads(path.read_text(encoding="utf-8"))
    tables = {}
    for row in policy:
        key = row["date"], row["first_left_line"], tuple(row["ends"])
        assert key not in tables and len(row["roots"]) == 3
        tables[key] = [inspect_tree(root, c, stock[key]) for c, root in enumerate(row["roots"])]
    assert tables.keys() == stock.keys()
    queries = sum(roots[2][truth[key]][1] for key, roots in tables.items())
    assert queries == 122 and all(roots[2][truth[key]][0] == 0 for key, roots in tables.items())
    print("Local tree-key visits", sum(len(root) for roots in tables.values() for root in roots))
    print("Questions on the fixed vector", queries)
    # At fixed actual price and remaining policy allowance, all suffixes coincide.
    for start in range(3):
        states = {(0, start): (1, 0)}
        for key, roots in tables.items():
            _, cost, _ = stock[key]
            after = {}
            for (paid, credit), (ways, longest) in states.items():
                assert credit >= start-paid
                for p, (debit, depth) in roots[credit].items():
                    new = paid+cost[p]
                    if new <= start:
                        state = new, credit-debit
                        num, hi = after.get(state, (0, 0))
                        after[state] = num+ways, max(hi, longest+depth)
            states = after
        assert [sum(n for (k, _), (n, _) in states.items() if k == i)
                for i in range(start+1)] == answer_counts[:start+1]
        maxima = [max(hi for (k, _), (_, hi) in states.items() if k == i)
                  for i in range(start+1)]
        print("Start", start, "global keys", sum(n for n, _ in states.values()),
              "maximum questions by minimum extra price", *maxima)
        assert max(maxima) == (26, 33, 122)[start]


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) not in (2, 3):
        raise SystemExit("Use python3 -IB cheap_path.py DATA [TREES.json]")
    stock = components(roster(Path(sys.argv[1])))
    truth = lower(stock)
    answer_counts = counts(stock)
    if len(sys.argv) == 3:
        check_policy(stock, truth, answer_counts, Path(sys.argv[2]))
