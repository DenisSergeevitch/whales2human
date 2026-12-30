"""How much can the unknown recipient cost? Maximum-closure formulation."""

from collections import deque, defaultdict
from fractions import Fraction as F
from math import ceil, floor
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from observations import require, raw_marks, templates, minute_data
from forecast import scheduled, signals
from budget import gains, SCALE

SRC = -1
DST = -2


def maxflow(cap):
    """Integer augmenting paths. Return both feasible flow and a cut of equal size."""
    neighbours = defaultdict(set)
    for u, v in cap:
        neighbours[u].add(v)
        neighbours[v].add(u)
    graph = {k: sorted(v) for k, v in neighbours.items()}
    sent = defaultdict(int)
    value = 0
    while True:
        prev = {SRC: None}
        todo = deque([SRC])
        while todo and DST not in prev:
            i = todo.popleft()
            for j in graph.get(i, ()):
                if j not in prev and sent[i, j] < cap.get((i, j), 0):
                    prev[j] = i
                    todo.append(j)
        if DST not in prev:
            break
        path = []
        x = DST
        while x != SRC:
            path.append((prev[x], x))
            x = prev[x]
        delta = min(cap[e] - sent[e] if e in cap else -sent[e] for e in path)
        require(delta > 0, "augment")
        for a, b in path:
            sent[a, b] += delta
            sent[b, a] -= delta
        value += delta
    positive = {e: x for e, x in sent.items() if x > 0}
    require(value == sum(c for (i, j), c in cap.items() if i in prev and j not in prev), "cut")
    require(all(c <= cap[e] for e, c in positive.items()), "capacity")
    for k in neighbours:
        out = sum(v for (a, b), v in positive.items() if a == k)
        incoming = sum(v for (a, b), v in positive.items() if b == k)
        require(out - incoming == ({SRC: value, DST: -value}.get(k, 0)), "flow conservation")
    return value, set(prev), positive


def restrictions(events, depth, reference, ms=20):
    intervals = []
    for e in events:
        f = (e.gap / 1500 if depth else 0) - F(ms, 1000)
        intervals.append((e.key, e.b, f - e.delay, -f - e.delay))
    edges = {}
    for i, u, lower, h in intervals:
        if reference:
            if h < -1:
                edges[SRC, i] = (-1 - h) / abs(u - 43200) * 10**6
            if lower > 1:
                edges[i, DST] = (lower - 1) / abs(u - 43200) * 10**6
        for j, t, y, z in intervals:
            if i != j and lower > z:
                edges[i, j] = (lower - z) / abs(u - t) * 10**6
    return intervals, edges


def optimal(system, ppm, saved, reference, fn=ceil):
    limits, edges = system
    loss = {}
    for k, _, _, _ in limits:
        loss[k] = tuple(fn(v * SCALE) for v in saved.get(k, (0, 0)))
    gross = sum(max(v) for v in loss.values())
    inf = 1 + sum(abs(a - b) for a, b in loss.values())
    cap = {(i, j): inf for (i, j), rate in edges.items() if rate > ppm}
    for k, (a, b) in loss.items():
        if a > b:
            cap[SRC, k] = cap.get((SRC, k), 0) + a - b
        elif b > a:
            cap[k, DST] = cap.get((k, DST), 0) + b - a
    flow, left, positive = maxflow(cap)
    if flow >= inf:
        return None
    score = sum(v[0] if k in left else v[1] for k, v in loss.items())
    require(gross - flow == score, "primal cost")
    rate = F(ppm, 10**6)
    cones = [(u, lower) for k, u, lower, h in limits if k in left] + (
        [(F(43200), F(-1))] if reference else []
    )
    # No lower bound means a sufficiently small constant works.
    low = min(h for k, u, lower, h in limits) - 1

    def clock(t):
        return max((v - rate * abs(t - x) for x, v in cones), default=low)

    if reference:
        require(-1 <= clock(43200) <= 1, "reference")
    for k, u, lower, h in limits:
        require(clock(u) >= lower if k in left else clock(u) <= h, "witness direction")
    return score, gross, positive, left, loss


def numbers(system, ppm, values, reference, n):
    a = optimal(system, ppm, values, reference, floor)
    b = optimal(system, ppm, values, reference, ceil)
    if a is None:
        require(b is None, "empty mismatch")
        return None
    require(0 <= b[0] - a[0] <= len(values), "oracle rounding")
    return [a[0], b[0], b[0] / (n * SCALE)]


def transition(system, values, n):
    # Raising the rate removes an edge exactly at its threshold.
    tests = sorted(set(system[1].values()) | {F(0)})
    result = []
    for fn in (floor, ceil):
        low, high = -1, len(tests)
        while high - low > 1:
            m = (high + low) // 2
            if 200 * optimal(system, tests[m], values, False, fn)[0] >= n * SCALE:
                high = m
            else:
                low = m
        if high == len(tests):
            result.append(None)
        else:
            result.append(
                {
                    "ppm": float(tests[high]),
                    "below": numbers(system, tests[low], values, False, n) if low >= 0 else None,
                    "at": numbers(system, tests[high], values, False, n),
                }
            )
    return result


def base(root):
    raw = raw_marks(root)
    x, y, seeds, runs, _, _, obs, _ = templates(raw)
    seq = minute_data(root)
    rows, probs = scheduled(seq, (x, y))
    events, _ = signals(raw, (x, y), rows, seeds)
    lookup = {r[0]: i for i, r in enumerate(runs, 1)}
    ids = defaultdict(dict)
    for i, keys, _ in events:
        (key,) = keys
        ids[lookup[key]][rows[i].wearer] = i
    require(len(ids) == 44 and all(set(p) == {0, 1} for p in ids.values()), "target pairs")
    return obs, {k: gains(rows, ids, p)["perfect"] for k, p in probs.items()}, len(rows)


def compute(root):
    obs, values, n = base(root)
    subset = [e for e in obs if e.key in values["activity"]]
    out = {"n": n, "units": SCALE, "cases": {}}
    for name, depth, anchor in (
        ("depth", True, True),
        ("depth_free_offset", True, False),
        ("order_anchored", False, True),
        ("order", False, False),
    ):
        system = restrictions(obs if depth else subset, depth, anchor)
        out["cases"][name] = {
            str(p): {k: numbers(system, p, v, anchor, n) for k, v in values.items()}
            for p in (0, 25, 50, 100, 200, 500)
        }
        if name == "order":
            out["transition"] = transition(system, values["activity"], n)
    out["slack_ms"] = {
        str(t): numbers(restrictions(subset, False, False, t), 50, values["activity"], False, n)
        for t in (0, 5, 10, 20, 40, 100)
    }
    return out


if __name__ == "__main__":
    print(json.dumps(compute(Path(sys.argv[1])), sort_keys=True, indent=2))
