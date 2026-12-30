"""T-5016 finite certificate. Requires only T-4557 and the four CSV files."""
from csv import DictReader
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import combinations, pairwise, product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
DAY = 4
ALL = frozenset(range(1, 33))
SPLIT = "8351d107d0d365ebe27d778b8a428c37c540effe7d870628b4e52e71407d9de4"
S01 = "d8b266bf68c2402c3f0bccd5a715a1cd89b988d7908c16ae4b46cd75ab903c5f"


def check(path, pin):
    raw = Path(path).read_bytes().replace(b"\r\n", b"\n")
    if sha256(raw).hexdigest() != pin:
        raise ValueError(f"Version mismatch: {path}")
    return raw.decode("utf-8-sig")


def panels(original, register, split, s01, solver):
    check(Path(solver)/"solve.py", "e83f1c5be1f8683e4da7785b5afe56f03a902000e7f894469c0cd6039992b880")
    check(Path(solver)/"roster.py", "ddbd9e982d8f5eb06d6d7046dba9f8940715e5691694b52ea0fab68c872b47ba")
    sys.path.insert(0, str(Path(solver).resolve()))
    import roster
    first = list(roster.csv(original, 0))
    data, _, _ = roster.load(original, register)
    yield data
    for file, pin in [(split, SPLIT), (s01, S01)]:
        rows = list(DictReader(StringIO(check(file, pin))))
        assert len(rows) == len(first) + 27 == 3960
        for r, s in zip(first, rows):
            assert all(r[k] == s[k] for k in ("Tag", "Focal", "REC", "TsTo"))
        data, _, _ = roster.load(original, register, rows[len(first):])
        yield data


def intervals(data):
    return {i: w for i, w in enumerate(
        ((t-10, s+10) for run in data[DAY]
         for (s, _), (t, _) in pairwise(run) if 10 < t-s <= 20), 1)}


def split_at(data, banned):
    """Force a break at each forbidden gap. All short gaps stay available."""
    runs = []
    i = 0
    for run in data[DAY]:
        runs.append([run[0]])
        for (a, _), p in pairwise(run):
            if 10 < p[0]-a <= 20:
                i += 1
                if i in banned:
                    runs.append([])
            runs[-1].append(p)
    assert i == 32
    return {**data, DAY: runs}


def trace(panel, cap, scores, W):
    """Reconstruct the proposals and identify the actual March bridge ranks."""
    edits = {}
    n, joins, blocks, changes, mean, h, daily = panel.certificate(set(), cap, scores, edits)
    ranks = set()
    for chain in panel.C[DAY]:
        after = edits[chain]
        added = set(after) - {x for block in chain.pieces for x in block}
        for t, _ in added:
            for i, (left, right) in W.items():
                if left <= t <= right:
                    assert i not in ranks
                    ranks.add(i)
    assert n <= cap and h == sum(daily.values())
    return h, ranks


def optimum(data, cap, banned, W, witness=False):
    import solve
    panel = solve.Panel(split_at(data, banned), "rejoin")
    _, _, scores = panel.run()
    h = F(min(x for x in scores[:cap+1] if x is not None), panel.unit)
    if witness:
        val, used = trace(panel, cap, scores, W)
        assert val == h and used <= ALL - banned
        return h, used
    return h

def covers(W, supports):
    """All subsets of the ranks mentioned in the examples, for one roster."""
    universe = sorted(set.union(*supports))
    assert all(0 < i <= 32 for i in universe)
    bit = {i: 1 << j for j, i in enumerate(universe)}
    masks = [sum(bit[i] for i in s) for s in supports]
    width = {i: (r-l)*10000 for i, (l, r) in W.items()}
    assert all(x.denominator == 1 and x > 0 for x in width.values())
    width = {i: int(x) for i, x in width.items()}
    low = [{}, {}]
    for code in range(1 << len(universe)):
        if any(not code & s for s in masks):
            continue
        order = tuple(i for i in universe if code & bit[i])
        cost = sum(width[i] for i in order)
        for level in range(2):
            if level and any((code & s).bit_count() < 2 for s in masks):
                continue
            n = len(order)
            low[level][n] = min(low[level].get(n, (cost, order)), (cost, order))
    print("tested", 1 << len(universe), "subsets on", len(universe), "active ranks")
    for level, by_size in enumerate(low):
        first = None
        for n in sorted(by_size):
            t, q = by_size[n]
            if first is None or t < first:
                first = t
                yield level, q


def fmt(x):
    return f"{float(x):.9f}"


def verify():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    tables = list(panels(*sys.argv[1:]))
    W = intervals(tables[0])
    assert W.keys() == ALL and all(intervals(d) == W for d in tables)
    supports = [set(map(int, line.split())) for line in
                (HERE/"supports.txt").read_text().splitlines()]
    assert len(supports) == 40
    attacks = []
    print("example and minimum H with only those March bridges available")
    print("row original split S01")
    for j, allowed in enumerate(supports, 1):
        vals = []
        for d, k in zip(tables, (306, 303, 303)):
            h, used = optimum(d, k, ALL - allowed, W, True)
            if h <= 0:
                assert used == allowed
            vals.append(h)
        assert min(vals) <= 0 and vals[1] == vals[2]
        attacks.append(vals)
        print(j, *map(fmt, vals))
    for i, (d, k) in enumerate(zip(tables, (306, 303, 303))):
        edges = [s for s, h in zip(supports, attacks) if h[i] <= 0]
        print("budget", k, "successful lists", len(edges))
        for level, order in covers(W, edges):
            total = sum(W[t][1]-W[t][0] for t in order)
            lost = [set()] if level == 0 else [{t} for t in order]
            scores = [optimum(d, k, set(order)-a, W) for a in lost]
            assert min(scores) > 0
            print("losses", level, "size", len(order), "seconds", f"{float(total):.4f}",
                  "ranks", *order)
            print("H", *map(fmt, scores))


if __name__ == "__main__":
    verify()
