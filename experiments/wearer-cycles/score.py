"""Check which recorded timing contrasts can cancel both name and date.

Python 3.10+, standard library. No recording data are included.
"""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
from math import lcm
from pathlib import Path
from statistics import mean, median

RETAGS = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
OLD = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
PAIRS = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
DATES = dict(zip(
    "106 114 119 061 078 085 090 091 097 100 103 115 133 134".split(),
    ("2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 "
     "2015-03-31 2015-04-01 2015-04-07 2015-04-10 2016-04-12 2016-04-24 "
     "2016-05-12 2016-05-13").split()))
UNITS = {i: u for u, ids in {
    "F": "5703 5727 5722 5560 5561 5130 5563", "U": "6035 6058 5151 5562",
    "J": "5978 5987 5979 5981", "A": "5586 5720 5712"}.items()
    for i in ids.split()}


def read(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Input digest changed for {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def numbers(row, stem, k):
    try:
        return tuple(Q(row[f"{stem}{i}"]) for i in range(1, k + 1))
    except ValueError:
        return ()


def retagged(path, pairs):
    rows = read(path, RETAGS)
    tallies = Counter()
    id_count = Counter(r["codaNUM2018"] for r in rows)
    by_name, by_group = defaultdict(set), defaultdict(list)
    for line, row in enumerate(rows, 2):
        day = DATES[row["Tag"][2:5]]
        if (row["Focal"], row["Whale"]) != ("1.0", "1"):
            tallies["not focal role 1"] += 1
            continue
        tallies["focal role 1"] += 1
        if row["Name"] and row["Name"] != "UNID":
            by_name[row["Tag"]].add(row["Name"])
            tallies["named"] += 1
        n = int(row["nClicks"])
        gaps = numbers(row, "ICI", n - 1) if 3 <= n <= 41 else ()
        if gaps and min(gaps) > 0:
            by_group[day, n].append((line, row, gaps))
        else:
            tallies["bad length or gaps"] += 1
    if any(len(v) > 1 for v in by_name.values()):
        raise ValueError("Multiple names per tag")
    wide = {(min(v), DATES[t[2:5]]): None for t, v in by_name.items()}
    twins = set()
    for group in by_group.values():
        for (i, a, x), (j, b, y) in combinations(group, 2):
            if a["Tag"] != b["Tag"] and all(abs(s-t) <= Q(1, 500) for s, t in zip(x, y)):
                twins.update((i, j))
    flagged = {int(r[k]) for r in read(pairs, PAIRS) if r["table"] == "S19A"
               for k in ("line", "other_line")}
    eligible = []
    for group in by_group.values():
        for line, row, gaps in group:
            key, name = row["codaNUM2018"], row["Name"]
            ipi = numbers(row, "IPI", 3)
            if line in twins:
                tallies["gap twin"] += 1
            elif not key or id_count[key] != 1:
                tallies["invalid key"] += 1
            elif name in ("", "UNID"):
                tallies["unnamed"] += 1
            elif not ipi or min(ipi) < 1 or max(ipi) > 7:
                tallies["invalid IPI"] += 1
            else:
                eligible.append((line, row["Tag"], name, median(ipi)))
    print("S19A", len(rows), "rows,", len({r["Tag"] for r in rows}), "tags,",
          len(by_name), "named tags,", dict(tallies), len(eligible), "pre-tag IPI")
    yield "S19A named", wide
    for label, drop in (("S19A IPI", set()), ("S19A IPI remove #3074", flagged)):
        kept = defaultdict(list)
        for line, tag, name, value in eligible:
            if line not in drop:
                kept[tag].append(value)
        cells = defaultdict(list)
        tracks, lost = [], 0
        for tag, values in kept.items():
            if len(values) < 5:
                lost += len(values)
                continue
            name, d, x = min(by_name[tag]), DATES[tag[2:5]], median(values)
            cells[name, d].append(x)
            tracks.append((name, d, x))
        ranks = Counter()
        for a, d, x in tracks:
            for b, e, y in tracks:
                if a == b and d != e:
                    for c, f, z in tracks:
                        if c != b and e == f:
                            u, v = abs(x-y), abs(x-z)
                            ranks["win" if u < v else "loss" if u > v else "tie"] += 1
        print(label, "additional rows cut", sum(i in drop for i, *_ in eligible),
              "short tags", len(kept) - len(tracks), "losing", lost, "rows,",
              len(tracks), "tracks,", sum(map(len, kept.values())) - lost, "rows,",
              "triples", [ranks[k] for k in ("win", "tie", "loss")], "(win/tie/loss)")
        yield label, {e: median(xs) for e, xs in cells.items()}


def calls(path):
    rows = read(path, OLD)
    keys, selected, exclusions = defaultdict(list), [], Counter()
    for r in rows:
        day, month, year = map(int, r["Date"].replace("-", "/").split("/"))
        if not 2005 <= year <= 2010:
            exclusions["other years"] += 1
            continue
        when = date(year, month, day).isoformat()
        gaps = numbers(r, "ICI", 4)
        if (r["CodaType"] not in ("1+1+3", "5R1") or int(r["nClicks"]) != 5
                or not gaps or min(gaps) <= 0):
            exclusions["type, count or gaps"] += 1
            continue
        keys[when, gaps].append(r)
    for (day, g), copies in keys.items():
        who = copies[0]["IDN"].strip()
        if len(copies) > 1:
            exclusions["repeated key"] += len(copies)
        elif who not in UNITS or copies[0]["Unit"] != UNITS[who]:
            exclusions["ID or unit"] += 1
        else:
            selected.append((copies[0]["CodaType"], who, day, g, int(copies[0]["codaNUM2018"])))
    print("S01", len(rows), "rows,", dict(exclusions))
    return selected


def historical(path):
    cells = defaultdict(list)
    for kind, who, day, gaps, _ in calls(path):
        cells[kind, who, day].append(sum(gaps)*1000)
    for kind in ("1+1+3", "5R1"):
        for n in (1, 5):
            kept = {(a, d): ys for (k, a, d), ys in cells.items() if k == kind and len(ys) >= n}
            label = f"S01 {kind} n>={n}"
            print(label, sum(map(len, kept.values())), "calls")
            yield label, {edge: mean(ys) for edge, ys in kept.items()}


def vertices(cells):
    return sorted({(i, e[i]) for e in cells for i in (0, 1)})


def dimension(cells):
    # A spanning forest spends one parameter per joining edge.
    labels = {v: v for v in vertices(cells)}
    free = 0
    for who, day in cells:
        a, b = labels[0, who], labels[1, day]
        if a == b:
            free += 1
        else:
            for v, label in labels.items():
                if label == a:
                    labels[v] = b
    return free


def one_factor(cells, side):
    values = defaultdict(list)
    for edge, x in cells.items():
        values[edge[side]].append(x)
    return max(((max(xs)-min(xs))/2 for xs in values.values()), default=Q(0))


def minimum(cells):
    """Exact maximum mean directed cycle, via longest fixed-length walks.

    For each observed value x put +x on name -> day, -x on the reverse.
    A path of length n = number of vertices repeats a vertex. Removing
    that cycle leaves a shorter path to the same end. The smallest slope
    at that end is at most the removed cycle's mean. For the converse
    see the proof on the result page. Scale to integers for the walks.
    """
    nodes = vertices(cells)
    n = len(nodes)
    if not n:
        return Q(0), []
    index = {node: i for i, node in enumerate(nodes)}
    scale = lcm(*(v.denominator for v in cells.values()))
    incoming = [[] for _ in nodes]
    for (a, d), x in sorted(cells.items()):
        i, j = index[0, a], index[1, d]
        w = int(x * scale)
        incoming[j].append((i, w))
        incoming[i].append((j, -w))
    best = [[0] * n]
    parents = []
    for _ in range(n):
        last = best[-1]
        opt = [max((last[i]+w, i) for i, w in edges) for edges in incoming]
        best.append([x for x, i in opt])
        parents.append([i for x, i in opt])
    score, end = max((min(Q(best[n][v]-best[k][v], n-k)
                          for k in range(n)), v) for v in range(n))
    seen = {}
    path = []
    for k in range(n, -1, -1):
        if end in seen:
            cycle = [nodes[i] for i in reversed(path[seen[end]:] + [end])]
            return score/scale, (cycle if score else [])
        seen[end] = len(path)
        path.append(end)
        if k:
            end = parents[k-1][end]
    raise AssertionError("A repeated vertex is required")


def example():
    cells = {("A", "d1"): Q(10), ("B", "d1"): Q(10), ("B", "d2"): Q(10)}
    assert dimension(cells) == 0 and minimum(cells)[0] == 0
    cells["A", "d2"] = Q(50)
    assert dimension(cells) == 1 and minimum(cells)[0] == 10


def bounds(values):
    return f"{float(min(values)):.8f} to {float(max(values)):.8f}" if values else "none"


def report(label, cells):
    nodes = vertices(cells)
    names = [x for i, x in nodes if i == 0]
    dates = [x for i, x in nodes if i == 1]
    rank = dimension(cells)
    cyclic = sum(dimension(set(cells)-{e}) < rank for e in cells)
    print(label, "names dates cells components contrasts checkable",
          len(names), len(dates), len(cells), len(nodes)-len(cells)+rank, rank, cyclic)
    print("dates:cells", " ".join(f"{d}:{sum(t == d for a, t in cells)}" for d in dates))
    if label == "S19A named":
        shared = gain = both = total = 0
        for a, b in combinations(names, 2):
            together = any((a, d) in cells and (b, d) in cells for d in dates)
            more = dimension(set(cells) | {(a, "new"), (b, "new")}) > rank
            total += 1
            shared += together
            gain += more
            both += together and more
        print("new date, all pairs / gain, co-observed / gain", total, gain, shared, both)
    elif cells:
        score, cycle = minimum(cells)
        print("minimum ms (name, date, both)", *(f"{float(x):.8f}" for x in
              (one_factor(cells, 0), one_factor(cells, 1), score)))
        if cycle:
            delta = sum(cells[a, b] if i == 0 else -cells[b, a]
                        for (i, a), (_, b) in zip(cycle, cycle[1:]))
            assert delta == score*(len(cycle)-1)
            print("witness", " ".join(x for _, x in cycle),
                  "alternating sum ms", f"{float(delta):.8f}")
    for side, axis in enumerate(("name", "date")):
        ranks, errors = [], []
        for i, value in nodes:
            if i != side:
                continue
            reduced = {e: v for e, v in cells.items() if e[i] != value}
            ranks.append(dimension(reduced))
            if label != "S19A named":
                errors.append(minimum(reduced)[0])
        if ranks:
            print("omit one", axis, "contrasts", min(ranks), max(ranks),
                  "minimum ms", bounds(errors))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("retagged", type=Path)
    p.add_argument("historical", type=Path)
    args = p.parse_args()
    example()
    pairs = Path(__file__).resolve().parents[2]/"tools"/"coda-pairs.csv"
    for name, data in retagged(args.retagged, pairs):
        report(name, data)
    for name, data in historical(args.historical):
        report(name, data)
