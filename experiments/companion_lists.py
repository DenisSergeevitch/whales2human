"""T-860. Agreement between companion lists, conditional on focal code."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction as F
from itertools import combinations
from math import comb
from pathlib import Path
from statistics import mean

import openpyxl

DIGESTS = ("53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
           "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29")


def read(catalogue, archive):
    for file, digest in zip((catalogue, archive), DIGESTS):
        if hashlib.sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError("Use the S01 and S82R files in SOURCES.md")
    with catalogue.open(encoding="utf-8-sig", newline="") as stream:
        src = {int(r["codaNUM2018"]): r for r in csv.DictReader(stream)
               if 1 <= int(r["codaNUM2018"]) <= 4930}
    assert len(src) == 4930
    book = openpyxl.load_workbook(archive, data_only=True, read_only=True)
    records = book["allcodas"].values
    names = next(records)
    rows, ids, totals = {}, defaultdict(set), Counter()
    for values in records:
        r = dict(zip(names, values))
        k = r["codaNUM2018"]
        if not isinstance(k, int) or k not in range(1, 4931):
            continue
        c = src.pop(k)
        d = datetime.strptime(c["Date"], "%d/%m/%Y").date()
        code, n = c["IDN"], int(c["nClicks"])
        assert (d, code, c["Unit"], n) == (
            r["Date"].date(), str(r["IDN"]), r["Unit"], r["nClicks"])
        assert abs(float(c["ICI1"])-r["ICI1"]) < 1e-7 and r["REC"]
        key = c["Unit"], d, r["REC"]
        if code.isdigit() and len(code) == 4:
            sig = (d, tuple(float(c[f"ICI{i}"]) for i in range(1, n)))
            ids[sig].add(code)
            rows[k] = key, code, sig
        elif code == "0":
            rows[k] = key, code, None
            totals["anonymous"] += 1
        else:
            totals["excluded codes"] += 1
    book.close()
    assert not src
    groups = defaultdict(lambda: defaultdict(Counter))
    first = {}
    for k, (key, code, sig) in rows.items():
        first[key[2]] = min(first.get(key[2], k), k)
        if sig is not None and len(ids[sig]) > 1:
            totals["cross-code duplicate"] += 1
            continue
        if code != "0":
            totals["retained"] += 1
        unit, day, rec = key
        groups[unit, day][rec][code] += 1
    print(totals)
    return groups, first


def scores(a, b):
    n, m, counts = a.total(), b.total(), a+b
    observed = F(sum(a[k]*b[k] for k in a), n*m)
    expected = F(sum(comb(x, 2) for x in counts.values()), comb(n+m, 2))
    # To avoid any shared code, each code must fall entirely on one side.
    ways = Counter({0: 1})
    for size in counts.values():
        ways += Counter({i+size: w for i, w in ways.items() if i+size <= n})
    return observed, expected, int(not observed), F(ways[n], comb(n+m, n))


def show(label, rows):
    groups = defaultdict(list)
    for u, day, focal, n, m, rich, anon, values in rows:
        groups[day].append(values)
    if not groups:
        print(label, "no pairs")
        return
    daily = [list(map(mean, zip(*v))) for v in groups.values()]
    avg = list(map(mean, zip(*daily)))
    print(label, len(rows), len(groups), *(round(100*float(x), 5) for x in avg),
          "deficit pp", round(100*float(avg[1]-avg[0]), 5))


def bridges(files, edges, first):
    # Fill missing slots jointly. Duplicate assignments within a file
    # never help because only the presence of a code is tested.
    codes = set().union(*files.values()) - {"0"}
    used = {i for pair in edges for i in pair[:2]}
    options = [(i, c) for i in used for c in codes
               if files[i]["0"] and c not in files[i]]
    for n in range(len(options)+1):
        for assignment in combinations(options, n):
            selected = defaultdict(set)
            for i, c in assignment:
                selected[i].add(c)
            if any(len(v) > files[i]["0"] for i, v in selected.items()):
                continue
            def roster(i):
                return files[i].keys() | selected[i]
            if all((roster(i) & roster(j)) - {"0", focal} for i, j, focal in edges):
                return n, len(used), sorted((first[i], c) for i, c in assignment)
    return None, len(used)


def run(groups, first):
    rows, audit = [], Counter()
    recording_pairs, selected, focal_ids = set(), set(), set()
    for (u, day), files in sorted(groups.items()):
        edges = []
        for i, j in combinations(files, 2):
            x, y = files[i], files[j]
            for focal in sorted((x.keys() & y.keys()) - {"0"}):
                audit["focal contrasts"] += 1
                a, b = x.copy(), y.copy()
                for z in (a, b):
                    del z[focal], z["0"]
                if not a or not b:
                    audit["no named alternative"] += 1
                    continue
                result = scores(a, b)
                anon = x["0"] + y["0"]
                if result[2]:
                    edges.append((i, j, focal))
                    audit["disjoint"] += 1
                    audit["one missing label could bridge"] += int(anon > 0)
                recording_pairs.add((u, day, i, j))
                selected.update((i, j))
                focal_ids.add(focal)
                rows.append((u, day, focal, a.total(), b.total(), len(a+b), anon, result))
        if edges:
            print("date, edges, minimum labels and files", day, len(edges), bridges(files, edges, first))
    print(audit)
    print("file pairs, files, focal codes", len(recording_pairs), len(selected), len(focal_ids))
    selected_counts = sum((x for f in groups.values() for rec, x in f.items()
                           if rec in selected), Counter())
    print("selected named and anonymous rows", selected_counts.total()-selected_counts["0"],
          selected_counts["0"])
    print("group pairs dates observed null disjoint null_disjoint")
    show("all", rows)
    show("multiple alternatives", [r for r in rows if r[5] >= 2])
    show("five each", [r for r in rows if min(r[3:5]) >= 5])
    show("no anonymous", [r for r in rows if not r[6]])
    for i in (1, 0):
        for item in sorted({r[i] for r in rows}):
            show(item, [r for r in rows if r[i] == item])
            show("omit " + str(item), [r for r in rows if r[i] != item])
    if "--details" in sys.argv:
        for r in rows:
            print(*r[:-1], *r[-1])


if __name__ == "__main__":
    run(*read(Path(sys.argv[1]), Path(sys.argv[2])))
