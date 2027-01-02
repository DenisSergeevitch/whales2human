"""T-3921. Exact minimum deletions at fixed centres, shared across starts."""
from collections import Counter, defaultdict
from itertools import product

from compare import change, total


def components(items, edges):
    parent = {i: i for i in items}

    def root(i):
        while i != parent[i]:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, j in edges:
        parent[root(j)] = root(i)
    sets = defaultdict(list)
    for i in parent:
        sets[root(i)].append(i)
    return list(sets.values())


def offer(table, key, witness):
    """One shortest deletion list per state. Break ties deterministically."""
    if key not in table or (len(witness), witness) < (len(table[key]), table[key]):
        table[key] = witness


def candidates(f, old, group, size, counts):
    """Two components contained in one bin force that bin to stay on."""
    grid = {int(b) for i in f.splits for b in range(i-12, i+12)}
    seen = set()
    for c in old:
        bins = defaultdict(list)
        for j in f.index[c + 180]:
            b = int(f.tick[j] // 80000)
            if b in grid:
                assert j not in seen  # centres at least 13 degrees apart
                seen.add(j)
                bins[b].append(int(j))
        for b, positions in sorted(bins.items()):
            if len(positions) < 2:
                continue
            counts["active cells"] += 1
            here = Counter(group[j] for j in positions)
            if sum(n == size[g] for g, n in here.items()) < 2:
                counts["candidates"] += 1
                yield (c, b), positions


def alternatives(cells, group, size):
    """For each candidate keep all rows or one. Only cheapest masks matter.

    Restoring every row in a still-active or initially inactive cell and
    one row in each emptied active cell cannot empty any component.
    It leaves the reported bits unchanged. Thus some minimum-cost witness
    for every attainable activity pattern occurs in this product.
    """
    menu = [[()] + [tuple(i for i in js if i != survivor) for survivor in js]
            for js in cells.values()]
    output = {}
    for choice in product(*menu):
        gone = tuple(sorted(j for js in choice for j in js))
        loss = Counter(group[j] for j in gone)
        if all(n < size[g] for g, n in loss.items()):
            offer(output, tuple(bool(js) for js in choice), gone)
    return output


def exact(f, old, counts, output):
    edges = ((i, j) for i, neighbours in f.graph for j, _ in neighbours)
    groups = components(range(len(f.t)), edges)
    ids = {j: k for k, group in enumerate(groups) for j in group}
    size = list(map(len, groups))
    counts["groups"] += len(groups)
    counts["nontrivial"] += sum(n > 1 for n in size)
    counts["largest"] = max(counts["largest"], max(size, default=0))
    keep = f.merge()
    assert all(keep[g].any() for g in groups)
    cells = dict(candidates(f, old, ids, size, counts))
    masks = alternatives(cells, ids, size)
    counts["max candidates"] = max(counts["max candidates"], len(cells))
    counts["configurations"] += len(masks)
    if len(masks) < 2 ** len(cells):
        counts["constrained files"] += 1

    n, b, a = total(old)
    pooled, cases = {}, defaultdict(dict)
    for off, gone in masks.items():
        x = f.all.copy()
        x[list(gone)] = False
        trial = f.score(x, old)
        nn, bb, aa = total(trial)
        assert nn == n
        offer(pooled, aa-bb-(a-b), gone)
        for c, active in trial.items():
            for j, d in enumerate(change(active).tolist()):
                offer(cases[c, j], d, gone)
                for (centre, cell), lost in zip(cells, off):
                    z = int(cell - f.splits[j] + 12)
                    if c == centre and 0 <= z < 24:
                        assert active[j, z] != lost

    for (c, j), states in cases.items():
        d = int(change(old[c])[j])
        lo, hi = min(states), max(states)
        counts["variable"] += lo != hi
        counts["both signs"] += lo < 0 < hi
        wins = [(len(js), js, value) for value, js in states.items() if d*value < 0]
        if wins:
            cost, gone, new = min(wins)
            ticks = " ".join(str(f.tick[i]) for i in gone)
            x = f.all.copy()
            x[list(gone)] = False
            rerun = f.score(x)
            result = int(change(rerun[c])[j]) if c in rerun else "lost"
            output.append((f.stamp, int(f.starts[j]), c, d, lo, hi, new, cost, result, ticks))
    return pooled


def positive(start, by_file):
    """Cap gains at the first positive pooled D. Ignore nonpositive gains."""
    target = 1-start
    best = {0: ()}
    for stamp, states in by_file:
        new = best.copy()
        for gain, gone in states.items():
            if gain > 0:
                extra = tuple((stamp, i) for i in gone)
                for d, witness in best.items():
                    offer(new, min(target, d+gain), witness+extra)
        best = new
    return best.get(target)
