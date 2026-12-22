"""Check the timing-only explanation in #159, without treating S05 roles as identities."""
from bisect import bisect_left
from collections import defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate

S05 = "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"


def ticks(value):
    return round(Fraction(value or "0") * 10**9)


def graph(entries, strict=False):
    """Edge i -> j becomes visible at i's first click at or after j's start."""
    ends = {}
    edges = {}
    for start, row, times in sorted(entries):
        incoming = []
        for other, earlier in list(ends.items()):
            if earlier[-1] < start or (strict and earlier[-1] == start):
                del ends[other]
            else:
                incoming.append((other, earlier[bisect_left(earlier, start)]))
        edges[row] = incoming
        ends[row] = times
    return edges


def depths(edges, cutoff=None, target=None):
    depth = {}
    for row, incoming in edges.items():
        predecessors = (depth[i] for i, seen in incoming if cutoff is None or seen <= cutoff)
        depth[row] = 1 + max(predecessors, default=0)
        if row == target:
            break
    return depth


def check(path, forecasts):
    if sha256(path.read_bytes()).hexdigest() != S05:
        raise ValueError("unexpected S05 file")
    recordings = defaultdict(list)
    second = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            start = ticks(r["TfS"])
            # Internal zeros do not change the time of the last click.
            times = list(accumulate((ticks(r[f"ICI{k}"]) for k in range(1, 40)), initial=start))
            if any(v < u for u, v in zip(times, times[1:])):
                raise ValueError(f"nonmonotone row {i}")
            recordings[r["Recording"]].append((start, i, times))
            second[i] = times[1]
    graphs = {rec: graph(rows) for rec, rows in recordings.items()}
    full = {i: n for edges in graphs.values() for i, n in depths(edges).items()}
    strict = {i: n for rows in recordings.values() for i, n in depths(graph(rows, True)).items()}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        labels = {i: int(r["SegmentWhale"]) for i, r in enumerate(csv.DictReader(stream), 2)}
    targets = [f.case.b for f in forecasts if f.case.day == "2023-07-08"]
    changed = [b.row for b in targets if
               depths(graphs[b.rec], second[b.row], b.row)[b.row] != full[b.row]]
    return (len(labels), sum(full[i] == n for i, n in labels.items()),
            sum(strict[i] == n for i, n in labels.items()), len(targets), len(changed))
