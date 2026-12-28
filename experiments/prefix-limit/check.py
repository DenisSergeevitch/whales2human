"""Independent exact recount by contiguous spans and directed unit flow."""
import csv
import hashlib
import sys
from collections import defaultdict, deque
from decimal import Decimal as D
from itertools import accumulate
from pathlib import Path

PINS = ["17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
        "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
        "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"]
RADII = (0, 500, 1000, 2000, 5000)
WAITS = (0, 100, 200)


def table(path, pin):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != pin:
        sys.exit("Unexpected CSV digest")
    with open(path, encoding="utf-8-sig", newline="") as f:
        return dict(enumerate(csv.DictReader(f), 2))


def flow(edges):
    # Rows have line numbers >=2. Source 0, sink 1, negative nodes on right.
    graph = defaultdict(set)
    for a, b in edges:
        graph[0].add(a)
        graph[a].add(-b)
        graph[-b].add(1)
    value = 0
    while True:
        parent = {0: None}
        queue = deque([0])
        while queue and 1 not in parent:
            u = queue.popleft()
            for v in graph[u]:
                if v not in parent:
                    parent[v] = u
                    queue.append(v)
        if 1 not in parent:
            break
        value += 1
        v = 1
        while v:
            u = parent[v]
            graph[u].remove(v)
            graph[v].add(u)
            v = u
    left = {a for a, _ in edges if a not in parent}
    right = {b for _, b in edges if -b in parent}
    assert all(a in left or b in right for a,b in edges)
    assert len(left) + len(right) == value
    return value


def spans(row):
    gaps = [D(row["ICI" + str(i)] or "0") for i in range(1, 5)]
    if min(gaps) <= 0:
        return ()
    # The ten contiguous spans remove the unknown origin.
    return tuple(x for start in range(4) for x in accumulate(gaps[start:]))


def critical(x, y):
    return max(abs(a-b) for a, b in zip(x, y))*250000  # seconds to radius in microseconds


def survey(name, rows, links, dates, emit):
    remove, any_link = set(), set()
    controls = []
    for p in links.values():
        if p["table"] != {"R":"S19A", "D":"dialogues"}[name]:
            continue
        i, j = int(p["line"]), int(p["other_line"])
        remove.add(int(p["click_twice"] or max(i, j)))
        any_link.update([i, j])
        if p["part"] == "0" and not p["click_twice"] and D(rows[i]["nClicks"]) == D(rows[j]["nClicks"]) >= 5:
            x, y = spans(rows[i]), spans(rows[j])
            if x and y:
                controls.append(critical(x, y))
    end, cont, day, sixth = {}, {}, {}, {}
    for i, r in rows.items():
        n = D(r["nClicks"])
        if i in remove or n < 5:
            continue
        v = spans(r)
        if not v or (n > 5 and D(r["ICI5"] or 0) <= 0):
            continue
        day[i] = dates[r["REC"].strip()[:6]]
        if n == 5:
            end[i] = v
        else:
            cont[i] = v
            sixth[i] = D(r["ICI5"]) * 1000
    best = {lag: (D("Infinity"),) for lag in WAITS}
    distances = {}
    for i, x in end.items():
        for j, y in cont.items():
            d = critical(x, y)
            if d <= max(RADII):
                distances[i, j] = d
            for lag in WAITS:
                if sixth[j] > lag:
                    best[lag] = min(best[lag], (d, i, j))
    if not emit:
        print(name, "end, continue", len(end), len(cont), "nearest in us", best)
        if name == "R":
            print("recorder pairs", len(controls), [sum(d <= u for d in controls) for u in RADII])
    for lag in WAITS:
        for u in RADII:
            edges = sorted((i,j) for (i,j),d in distances.items() if d <= u and sixth[j] > lag)
            if emit:
                for i, j in edges:
                    print(name, lag, u, i, j, sep="\t")
                continue
            print(name, lag, u, len(edges), flow(edges), min(len(end), sum(t > lag for t in sixth.values())))
            if name == "R" and lag == 0 and u == 5000:
                def sub(keep):
                    return (flow([(i,j) for i,j in edges if keep(i) and keep(j)]),
                            min(sum(map(keep, end)), sum(map(keep, cont))))
                for d in sorted(set(day.values())):
                    print(d, "only", sub(lambda i: day[i] == d), "omit", sub(lambda i: day[i] != d))
                print("omit every linked row", sub(lambda i: i not in any_link))


if __name__ == "__main__":
    args = [p for p in sys.argv[1:] if p != "--edges"]
    if len(args) != 2:
        sys.exit("check.py [--edges] R.csv D.csv")
    r, d, pairs = [table(path, pin) for path,pin in
                   zip(args + ["tools/coda-pairs.csv"], PINS)]
    dates = {}
    for row in r.values():
        date = row["Date"].replace("מרץ", "03").replace("מאי", "05").replace("/", "-")
        if date == "01-04-2015":
            date = "31-03-2015"
        assert dates.setdefault(row["Tag"], date) == date
    for name, source in (("R",r), ("D",d)):
        survey(name, source, pairs, dates, "--edges" in sys.argv)
