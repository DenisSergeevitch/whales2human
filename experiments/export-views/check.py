"""Independent recount. Collapse each table first, then connect those pieces."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path

PINS = [
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
]


def read(path, pin):
    if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(f"unexpected input: {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def day(r):
    date = r["Date"].replace("/", "-").replace("מרץ", "03").replace("מאי", "05")
    return datetime.strptime(date, "%d-%m-%Y").date().isoformat()


def merge(groups, x, y):
    if groups[x] is not groups[y]:
        joined = groups[x] | groups[y]
        for item in joined:
            groups[item] = joined


def incidence(r):
    five = int(r["nClicks"]) >= 5
    gaps = [Decimal(r["ICI" + k] or 0) for k in "1234"]
    return (Decimal(r["Focal"] or 0) == 1, five, five and min(gaps) > 0 and sum(gaps) < Decimal(".5"))


def rates(items):
    labels = [incidence(r) for r in items if r["Focal"]]
    mark = sum(1 for f, b, q in labels if f)
    y1 = sum(f and q for f, b, q in labels)
    n1 = sum(f and b for f, b, q in labels)
    y0 = sum(not f and q for f, b, q in labels)
    n0 = sum(not f and b for f, b, q in labels)
    return (mark, y1, n1, y0, n0)


def compare(items):
    m, y1, n1, y0, n0 = items
    return (m, None if min(n1, n0) == 0 else Fraction(y1, n1) - Fraction(y0, n0))


def post(sample, views, twice, rows, dates, tags):
    multi = [list(s) for s in sample if len(s) > 1]
    singles = [rows[next(iter(s))] for s in sample if len(s) == 1]
    byday = defaultdict(list)
    for s in multi:
        byday[dates[s[0]]].append(s)
    counts = Counter((dates[s[0]], len(s), sum(incidence(rows[u])[0] for u in s),
                      sum(not rows[u]["Focal"] for u in s)) for s in multi)
    print("flags", sorted(counts.items()))
    values = [rates([]), rates(singles)]
    for extra in values:
        for prefer in (False, True):
            all_orders = []
            for day0, oneday in sorted(byday.items()):
                taglist = sorted({tags[u] for s in oneday for u in s})
                rows_for = []
                for order in permutations(taglist):
                    def pref(u):
                        return (prefer and bool(views[u] & twice), order.index(tags[u]))
                    rows_for.append(rates(rows[min(s, key=pref)] for s in oneday))
                all_orders.append(rows_for)
            scores = [compare([sum(k) for k in zip(extra, *ds)]) for ds in product(*all_orders)]
            counts = [m for m, q in scores]
            valid = [q for m, q in scores if q is not None]
            print("scope", "all" if any(extra) else "many", "prefer", prefer, "policies", len(scores), "abstain", len(scores) - len(valid),
                  "focal min/max", min(counts), max(counts), "contrast min/max", min(valid), max(valid), "asc/desc", scores[0], scores[-1])
        picks = rates(rows[min(s, key=lambda u: (bool(views[u] & twice), u))] for s in multi)
        print("joint", compare([x + y for x, y in zip(picks, extra)]))


def recount(run, data, pairs, cases):
    tables = run.split("-")[0]
    rows = {(t, i): row for t in tables for i, row in enumerate(data[t], 2)}
    dates = {u: day(row) for u, row in rows.items() if u[0] != "D"}
    tags = {u: row["REC"].strip()[:6] for u, row in rows.items() if u[0] != "C"}
    tag_dates = defaultdict(set)
    for (t, i), tag in tags.items():
        if t == "R":
            tag_dates[tag].add(dates[t, i])
    for u, tag in tags.items():
        if u[0] == "D":
            dates[u] = next(iter(tag_dates[tag])) if len(tag_dates[tag]) == 1 else None

    same = {u: {u} for u in rows}
    partial, twice, removed, repeated = set(), set(), set(), set()
    for p in pairs:
        t = {"S19A": "R", "dialogues": "D", "DominicaCodas": "C"}[p["table"]]
        if t not in tables:
            continue
        a, b = (t, int(p["line"])), (t, int(p["other_line"]))
        merge(same, a, b)
        if int(p["part"]):
            partial.update((a, b))
        if p["click_twice"]:
            mark = t, int(p["click_twice"])
            assert mark in (a, b)
            twice.add(mark)
            removed.add(mark)
        else:
            removed.add(max(a, b))

    groups = same.copy()
    links = defaultdict(set)
    for other in tables[1:]:
        keys = defaultdict(lambda: defaultdict(list))
        for u, r in rows.items():
            if u[0] in ("R", other):
                if other == "D":
                    rec = r["REC"].strip() if run.endswith("-full") else tags[u]
                    key = rec, Decimal(r["TsTo"])
                else:
                    key = dates[u], int(r["codaNUM2018"])
                keys[key][u[0]].append(u)
        for sides in keys.values():
            for side in sides.values():
                if len(side) > 1:
                    repeated.update(side)
            if len(sides["R"]) == len(sides[other]) == 1:
                a, b = sides["R"][0], sides[other][0]
                merge(groups, a, b)
                links[a].add(b)

    flags, by_day, many, full, losses = Counter(), Counter(), Counter(), Counter(), Counter()
    bounds = [[0, 0, 0] for _ in range(3)]
    details, sample, viewmap = [], [], {}
    for row, g in groups.items():
        if min(g) != row:
            continue
        flags["groups"] += 1
        views = {v: links[v] | {v} for v in g if v[0] == "R" and len(links[v]) + 1 == len(tables)}
        if not views:
            flags["no_view"] += 1
        per = [{v for v in g if v[0] == t} for t in tables]
        days = {dates[v] for v in g}
        bad = dict(part=bool(g & partial), repeated=bool(g & repeated),
                   tag=any(len({tags[v] for v in s}) < len(s) for s in per if s and min(s)[0] != "C"),
                   date=len(days) != 1 or None in days,
                   disconnected=any(s and s != same[min(s)] for s in per))
        flags.update(k for k, v in bad.items() if v)
        if not views or any(bad.values()):
            continue
        if any(len(s - removed) != 1 for s in per):
            flags["survivors"] += 1
            continue
        lost = int(all(s & removed for s in views.values()))
        complete = int(set().union(*views.values()) == g)
        chosen = min(views, key=lambda v: (bool(views[v] & twice), v))
        if cases:
            details.append((run, ",".join(str(n) for _, n in sorted(views)), lost, complete, chosen[1]))
            continue
        if run == "RDC":
            sample.append(views)
            viewmap.update(views)
        d = days.pop()
        enc = "2015-03-31" if d == "2015-04-01" else d
        by_day[d] += lost
        losses[enc] += lost
        many[len(views), lost] += 1
        full[complete, lost] += 1
        features = {u: incidence(rows[u]) for u in views}
        for i, values in enumerate(zip(*features.values())):
            for j, val in enumerate([min(values), features[chosen][i], max(values)]):
                bounds[i][j] += val
    if not cases:
        total = sum(by_day.values())
        print(run, "eligible", sum(many.values()), "lost", total, "counts", sorted(flags.items()))
        print("views/loss", sorted(many.items()), "complete/loss", sorted(full.items()))
        print("date losses", sorted(by_day.items()))
        print("losses without each encounter", sorted((k, total-v) for k, v in losses.items()))
        print("focal, five, fast [min, joint, max]", bounds)
    if not cases and run == "RDC":
        post(sample, viewmap, twice, rows, dates, tags)
    return details


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cases", action="store_true")
    p.add_argument("files", type=Path, nargs=3, metavar="CSV")
    p.add_argument("--clock", action="store_true", help="Apply the equivalent correction on the R side")
    args = p.parse_args()
    r, d, c, pair_rows = map(read, args.files + [Path("tools/coda-pairs.csv")], PINS)
    if args.clock:
        for row in r:
            if row["Tag"] == "sw133a":
                row["TsTo"] = str(Decimal(row["TsTo"]) + Decimal("7446.3355"))
    output = []
    for label in ("RD", "RC", "RDC", "RD-full", "RDC-full"):
        output.extend(recount(label, dict(R=r, D=d, C=c), pair_rows, args.cases))
    for result in sorted(output):
        print(*result, sep="\t")
