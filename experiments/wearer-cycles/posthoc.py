"""Post hoc robustness checks on S01 cells. Requires openpyxl."""
import sys
from collections import defaultdict
from graphlib import CycleError, TopologicalSorter
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean, median

import openpyxl

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import UNITS, bounds, calls, dimension, minimum

BOOK = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"


def recorded(rows, path):
    if sha256(path.read_bytes()).hexdigest() != BOOK:
        raise ValueError("Check S82R version")
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    records = book["allcodas"].values
    header = next(records)
    requested = {key: (a, d, g) for kind, a, d, g, key in rows}
    rec = {}
    for row in records:
        r = dict(zip(header, row))
        k = r["codaNUM2018"]
        if k in requested:
            a, d, g = requested[k]
            assert k not in rec and r["REC"] and r["nClicks"] == 5
            assert r["Unit"] == UNITS[a] and str(r["IDN"]) == a
            assert r["Date"].date().isoformat() == d
            assert round(r["ICI1"] * 1e6) == round(float(g[0]) * 1e6)
            rec[k] = r["REC"]
    book.close()
    assert len(rec) == len(rows)
    return rec


def order_error(cells):
    # For some common ordering of names, allow a different nondecreasing
    # duration scale each day. Any disjoint pair of intervals forces an arc.
    groups = defaultdict(list)
    for (a, d), x in cells.items():
        groups[d].append((x, a))
    pairs = sorted(((y-x)/2, a, b, d) for d, xs in groups.items()
                   for (x, a), (y, b) in combinations(sorted(xs), 2) if x < y)
    graph = defaultdict(dict)
    for cost, a, b, day in reversed(pairs):
        graph[b].setdefault(a, day)
        try:
            TopologicalSorter(graph).prepare()
        except CycleError as e:
            cycle = e.args[1]
            return cost, [(i, graph[j][i], j) for i, j in zip(cycle, cycle[1:])]
    return Q(0), []


def split(g, full):
    ratio = 5*sum(g[:2]) >= 7*sum(g[2:])
    return ratio and (not full or (all(200 <= x*1000 <= 320 for x in g[:2])
                                   and all(100 <= x*1000 <= 200 for x in g[2:])))


def evaluate(label, calls_by_edge, min_count, func=mean):
    groups = {e: ys for e, ys in calls_by_edge.items() if len(ys) >= min_count}
    cells = {e: func(xs) for e, xs in groups.items()}
    order, cycle = order_error(cells)
    print(label, min_count, sum(map(len, groups.values())), len(cells),
          dimension(cells), f"{float(minimum(cells)[0]):.6f}", f"{float(order):.6f}")
    if label == "day" and min_count == 5:
        for a, d, b in cycle:
            print(d, "shorter/longer ID, n, ms",
                  [(x, len(groups[x,d]), round(float(cells[x,d]), 6)) for x in (a, b)])
        errors = []
        for edge, values in groups.items():
            for x in values:
                change = cells.copy()
                if len(values) > min_count:
                    change[edge] = (sum(values)-x)/(len(values)-1)
                else:
                    del change[edge]
                errors.append(minimum(change)[0])
        print("drop one eligible call,", len(errors), "checks,", bounds(errors))


def run(path, book):
    # One day forces A before B by 20 ms, another the reverse by 10.
    sample = {("A", 1): Q(10), ("B", 1): Q(30), ("A", 2): Q(20), ("B", 2): Q(10)}
    assert order_error(sample)[0] == 5
    rows = calls(path)
    rec = recorded(rows, book)
    print("variant min_n calls cells contrasts additive_ms order_ms")
    for kind in ("1+1+3", "5R1"):
        print(kind)
        panels = defaultdict(lambda: defaultdict(list))
        for k, a, d, g, key in rows:
            if kind != k:
                continue
            y = sum(g)*1000
            panels["day"][a, d].append(y)
            panels["unit-day"][a, (UNITS[a], d)].append(y)
            panels["recording"][a, (d, rec[key])].append(y)
            if k == "1+1+3":
                for full, label in ((False, "ratio"), (True, "split")):
                    if split(g, full):
                        panels[label][a, d].append(y)
        # Compare file and calendar groupings on exactly the same calls.
        for (a, (d, rec_id)), values in panels["recording"].items():
            if len(values) >= 5:
                panels["day-file-subset"][a, d].extend(values)
        for label, groups in panels.items():
            for n in ((5,) if label == "day-file-subset" else (1, 5)):
                evaluate(label, groups, n)
                if label == "day":
                    evaluate("median", groups, n, median)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: posthoc.py DominicaCodas.csv Results.xlsx")
    run(Path(sys.argv[1]), Path(sys.argv[2]))
