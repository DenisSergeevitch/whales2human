"""Support for the length comparison in #173 and #222. See ending-interval-audit.md."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
import importlib.util
from itertools import combinations, pairwise
from pathlib import Path
from statistics import median

spec = importlib.util.spec_from_file_location("intervals", Path(__file__).with_name("ending_interval_audit.py"))
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


def assign(peers, lag, maximize):
    """Maximum size, then fewest (or most) strictly longer hit intervals."""
    # Unit capacities. Vertices are positive CSV lines, distinct for hits
    # and controls. Charge one for the outcome we want to minimize.
    edges = {(i, j): int((lag[i] > lag[j]) != maximize) for i in peers for j in peers[i]}
    residual = edges.copy()
    for i, j in edges:
        residual[-1, i] = residual[j, 0] = 0
    while True:
        # Reverse arcs can have negative cost. A cheapest augmenting
        # path preserves minimum cost at the next size.
        dist, pred = {-1: 0}, {}
        while True:
            changed = False
            for (i, j), cost in residual.items():
                if i in dist and (j not in dist or dist[i]+cost < dist[j]):
                    dist[j], pred[j] = dist[i]+cost, i
                    changed = True
            if not changed:
                break
        if 0 not in pred:
            return {i: j for i, j in edges if (j, i) in residual}
        j = 0
        while j != -1:
            i = pred[j]
            residual[j, i] = -residual.pop((i, j))
            j = i


def comparison(rows, lag, controls, hit, minimum, fallback, opening=False):
    distances = {j: abs(len(rows[j].gaps)-len(rows[hit].gaps)) for j in controls
                 if len(rows[j].gaps)+1 >= minimum and (not opening or rows[j].state == "abstain")}
    limit = max(2, min(distances.values())) if distances and fallback else 2
    peers = sorted(j for j in distances if distances[j] <= limit)
    ratio = lag[hit]/median([Fraction(lag[j]) for j in peers]) if peers else None
    return peers, ratio, limit > 2


def med(ratios):
    return f"{float(median(ratios)):.6f}" if ratios else "-"


def complete(graph, lag, size, wins):
    """Find an extension of exactly this size and score, if one exists."""
    hits = [i for i in graph if graph[i]]
    live = [frozenset() for _ in range(len(hits)+1)]
    for k in reversed(range(len(hits))):
        live[k] = live[k+1].union(graph[hits[k]])

    @cache
    def fill(k, used, left, target):
        if target < 0 or target > left or left > min(len(hits)-k, len(live[k]-used)):
            return None
        if left == 0:
            return ()
        i = hits[k]
        for j in graph[i]:
            if j not in used:
                tail = fill(k+1, (used | {j}) & live[k+1], left-1, target-(lag[i] > lag[j]))
                if tail is not None:
                    return ((i, j),)+tail
        return fill(k+1, used & live[k+1], left, target)

    return fill(0, frozenset(), size, wins)


def swap(name, rows, graph, lag, size):
    choices = [(a, b, x, y) for a, b in combinations(sorted(i for i in graph if graph[i]), 2)
               if len(rows[a].gaps) == len(rows[b].gaps)
               for x, y in combinations(sorted(set(graph[a]) & set(graph[b])), 2)]
    for a, b, x, y in choices:
        def count(u, v):
            return (lag[a] > lag[u]) + (lag[b] > lag[v])
        if count(x, y) > count(y, x):
            x, y = y, x
        if count(x, y) == count(y, x):
            continue
        rest = {i: [j for j in ids if j not in (x, y)] for i, ids in graph.items() if i not in (a, b)}
        for wins in range(size//2-count(y, x)+1, size//2-count(x, y)+1):
            extra = complete(rest, lag, size-2, wins)
            if extra is not None:
                print("swap", name, len(choices), size, wins+count(x, y), wins+count(y, x), a, b, x, y)
                print("fixed", name, *(f"{i}:{j}" for i, j in extra))
                return
    print("swap", name, len(choices), size, "none")


def score(name, calls, details, swaps):
    rows = {r.line: r for r in calls}
    streams = defaultdict(list)
    for r in calls:
        streams[r.rec, r.label].append(r)
    blocks, lag, pool = {}, {}, {}
    block = {i: r.rec if name == "birth" else r.day for i, r in rows.items()}
    for stream in streams.values():
        pairs = [(r, s.start-r.end) for r, s in pairwise(sorted(stream, key=lambda x: (x.start, x.line)))
                 if s.start > r.end]
        lag.update((r.line, t) for r, t in pairs)
        controls = [r.line for r, _ in pairs if r.state in ("out", "abstain") and len(r.gaps) >= 2]
        for r, _ in pairs:
            if r.state == "hit":
                pool[r.line] = controls
    print("start", name, sum(r.state == "hit" for r in calls), len(pool), sum(bool(p) for p in pool.values()))
    for method, args in [("audit", (3, True)), ("near3", (3, False)), ("floor9", (9, True)),
                         ("near9", (9, False)), ("opening", (9, False, True))]:
        peers, ratios, distant = {}, {}, 0
        for i in sorted(pool):
            ids, ratio, far = comparison(rows, lag, pool[i], i, *args)
            peers[i] = ids
            if ratio is not None:
                ratios[i] = ratio
            distant += far
            if details:
                print("case", name, method, block[i], i, len(rows[i].gaps)+1, lag[i],
                      int(far), ratio if ids else "-", *ids)
        if method == "audit":
            original = ratios
        if method == "near9":
            strict, graph = ratios, peers
        uses = Counter(j for ids in peers.values() for j in ids)
        print("pool", name, method, len(ratios), len(pool)-len(ratios), distant, uses.total(),
              len(uses), sum(v > 1 for v in uses.values()), max(uses.values(), default=0),
              sum(v > 1 for v in ratios.values()), med(list(ratios.values())),
              med([original[i] for i in ratios]))

    # No edge crosses a date (S01) or segment (S05). Maxima and both
    # extrema at that size add, including when leaving a block out.
    for key in sorted(set(block.values())):
        part = {i: ids for i, ids in graph.items() if block[i] == key}
        lo, hi = (assign(part, lag, side) for side in (False, True))
        assert len(lo) == len(hi)
        blocks[key] = (len(lo), *(sum(lag[i] > lag[j] for i, j in m.items()) for m in (lo, hi)))
        if details:
            for i in part:
                print("assign", name, key, i, lo.get(i, 0), hi.get(i, 0))

    def show(label, keys):
        hits = [i for i in original if block[i] in keys]
        vals = [strict[i] for i in hits if i in strict]
        totals = [sum(blocks[k][col] for k in keys) for col in range(3)]
        print("support", name, label, len(hits), len(vals), med(vals), *totals)

    show("all", set(blocks))
    for key in blocks:
        show(key, {key})
        show("omit:"+key, set(blocks)-{key})
    if swaps:
        swap(name, rows, graph, lag, sum(v[0] for v in blocks.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dominica", type=Path)
    parser.add_argument("birth", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--swaps", action="store_true", help="Check a swap between equal-length hits")
    args = parser.parse_args()
    s01 = list(audit.read(args.dominica, "dominica"))
    s05 = list(audit.read(args.birth, "birth"))
    cross, _ = audit.shapes(s01, True, empty=True)
    both, _ = audit.shapes(cross, False, empty=True)
    counts = Counter(r.tag for r in s01)
    tags = {max(sorted(r.tag for r in s01 if r.day == day), key=counts.get) for day in {r.day for r in s01}}
    score("cross", cross, args.details, args.swaps)
    score("birth", s05, args.details, args.swaps)
    score("both", both, args.details, args.swaps)
    score("primary", [r for r in s01 if r.tag in tags], args.details, args.swaps)
