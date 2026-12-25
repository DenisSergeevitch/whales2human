"""T-497: blind to credit at linkage, compare local changes on full timelines."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from fractions import Fraction
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from statistics import mean, median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import alternating_voices as ipi
import pair_range as clocks

# Anchored pairs in T-297. Never group by tag day alone across years.
DATES = {"078": "2015-03-19", "090": "2015-03-31", "091": "2015-04-01",
         "119": "2014-04-29", "133": "2016-05-12"}
CUT = D("0.10")


def csv_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def match(root):
    rows = clocks.read(root)  # includes S01 hash
    pairs, reports, marks = clocks.link(rows)
    print("clock pairs", reports)
    directed, _ = clocks.direct(pairs, marks)
    old = {(p["ra"], p["rb"]) for group in directed.values() for p in group}
    assert len(old) == 152
    window = [(a["row"], b["row"]) for _, links, _ in pairs.values() for a, b in links]
    multiplicity = Counter(i for link in window for i in link)
    index = {r["row"]: r for r in rows}
    kept, excluded = set(), Counter()
    for x in window:
        if any(multiplicity[i] != 1 for i in x):
            excluded["nonunique"] += 1
        elif any(clocks.competing(index[i], marks) for i in x):
            excluded["competing"] += 1
        else:
            kept.add(x)
    assert old <= kept
    print("window", len(window), dict(excluded), "kept", len(kept),
          "clicks", sum(index[i]["n"] for i, j in kept), "by day",
          dict(Counter(index[i]["tag"][:3] for i, j in kept)))
    return kept, old


def adjacent(raw):
    """Consecutive on each complete timeline, before looking at the pulse fields."""
    tags = defaultdict(list)
    for i, row in raw.items():
        tags[row["REC"][:6]].append((D(row["TsTo"]), i))
    successor = {}
    for times in tags.values():
        counts = Counter(t for t, i in times)
        for (t, i), (u, j) in pairwise(sorted(times)):
            if (counts[t] == counts[u] == 1 and u-t <= 8
                    and raw[i]["REC"] == raw[j]["REC"]):
                successor[i] = j
    return successor


def join(root, raw, links, *, gap_tolerance=D(0)):
    path = root / "S19A/roles.csv"
    if sha256(path.read_bytes()).hexdigest() != ipi.S19A:
        raise ValueError("Wrong S19A version")
    index = defaultdict(list)
    for r in csv_rows(path):
        index[r["REC"], D(r["TsTo"])].append(r)
    values, losses = {}, Counter()
    for i in sorted(i for link in links for i in link):
        r = raw[i]
        hits = index[r["REC"], D(r["TsTo"])]
        if len(hits) != 1:
            losses["missing" if not hits else "multiple"] += 1
        elif int(hits[0]["nClicks"]) != int(r["nClicks"]):
            losses["count"] += 1
        elif any(abs(a - b) > gap_tolerance for a, b in
                 zip(ipi.intervals(r), ipi.intervals(hits[0]), strict=True)):
            losses["gap"] += 1
        else:
            fields = [D(hits[0][f"IPI{k}"] or "0") for k in range(1, 41)]
            values[i] = {k: v for k, v in enumerate(fields, 1)
                         if v.is_finite() and v > 0 and v != 65535}
            if len(values[i]) < 3:
                losses["under three"] += 1
    print("views", 2*len(links), "joined", len(values), "losses", dict(losses))
    return values


def delta(ids, values, omit=()):
    centers = []
    for m, i in enumerate(ids):
        parts = [v for k, v in values.get(i, {}).items() if (m//2, k) != omit]
        if len(parts) < 3:
            return None
        centers.append(median(parts))
    return centers[2]-centers[0], centers[3]-centers[1]


def flag(a, b):
    return min(a, b) > CUT or max(a, b) < -CUT


@dataclass(frozen=True)
class Edge:
    day: str
    ids: tuple
    old: int
    double: bool
    label: str
    difference: tuple | None
    count_change: bool

    def decisions(self):
        a, b = self.difference
        return flag(a, b), abs(a) > CUT, abs(b) > CUT, self.count_change, False


def opportunities(raw, kept, old, values):
    nxt = adjacent(raw)
    overlap = 0
    edges = []
    for first in sorted(kept, key=lambda x: (raw[x[0]]["REC"][:6], D(raw[x[0]]["TsTo"]))):
        second = tuple(nxt.get(i) for i in first)
        if second not in kept:
            continue
        if any(D(raw[i]["TsTo"])+sum(ipi.intervals(raw[i])) >= D(raw[j]["TsTo"])
               for i, j in zip(first, second)):
            overlap += 1
            continue
        ids = first + second
        diff = delta(ids, values)
        label = "".join("R" if raw[i]["Whale"] == raw[j]["Whale"] else "S"
                        for i, j in zip(first, second))
        double = any(all(raw[i]["Whale"] == "1" for i in link) for link in (first, second))
        edges.append(Edge(DATES[raw[ids[0]]["REC"][2:5]], ids,
                          int(first in old)+int(second in old), double, label, diff,
                          raw[ids[0]]["nClicks"] != raw[ids[2]]["nClicks"]))
    print("adjacent", len(edges)+overlap, "overlap/touch", overlap,
          "label x measurable", dict(Counter((e.label, bool(e.difference)) for e in edges)))
    return edges


def disjoint(edges):
    used = set()
    for e in edges:
        if not used.intersection(e.ids):
            used.update(e.ids)
            yield e


def score(name, edges):
    print(name, "pairs", len(edges), "distinct codas", len({e.ids[:2] for e in edges} |
          {e.ids[2:] for e in edges}), "order: both A B count repeat")
    scores = []
    for d in sorted({e.day for e in edges}) + ["pooled"]:
        group = [e for e in edges if d == "pooled" or e.day == d]
        s, r = ([e.decisions() for e in group if e.label == k] for k in ("SS", "RR"))
        hits, false = [list(map(sum, zip(*x))) if x else [0]*5 for x in (s, r)]
        print(d, "SS", len(s), hits, "RR", len(r), false)
        if s and r and d != "pooled":
            scores.append([Fraction(h, len(s))-Fraction(f, len(r)) for h, f in zip(hits, false)])
    if scores:
        for skip in [-1] + (list(range(len(scores))) if len(scores) > 1 else []):
            keep = [v for i, v in enumerate(scores) if i != skip]
            print("J", "all" if skip < 0 else f"omit mixed day {skip+1}",
                  *(round(float(mean(c)), 5) for c in zip(*keep)))


def deletions(edges, values, details):
    counts, trials = Counter(), Counter()
    for e in edges:
        if not e.decisions()[0]:
            continue
        outcomes = set()
        for side, i in enumerate(e.ids[::2]):
            for k in sorted(values[i].keys() | values[e.ids[2*side+1]].keys()):
                dif = delta(e.ids, values, (side, k))
                trials["tried"] += 1
                if dif is None:
                    trials["lost"] += 1
                    outcomes.add("loss")
                elif not flag(*dif):
                    trials["reversed"] += 1
                    outcomes.add("reversal")
                    if details:
                        print("removed", *e.ids, "coda", side+1, "field", k, "change", *dif)
        counts[e.label, tuple(sorted(outcomes))] += 1
    print("flag deletion outcomes", dict(counts), "field omissions", dict(trials))


def pattern(a, b):
    if abs(a) > CUT and abs(b) > CUT:
        return "same" if flag(a, b) else "opposed"
    return "A" if abs(a) > CUT else "B" if abs(b) > CUT else "neither"


def check_parts(halves, edges, details=False):
    outcomes = Counter()
    for e in edges:
        try:
            first, second = halves[e.ids[:2]], halves[e.ids[2:]]
        except KeyError:
            outcomes[e.label, "missing"] += 1
            continue
        a, b = [tuple(y-x for x, y in zip(u, v)) for u, v in zip(first, second)]
        outcomes[e.label, "measured"] += 1
        if flag(*a):
            outcomes[e.label, "opening flag"] += 1
            if flag(*b) and a[0]*b[0] > 0:
                outcomes[e.label, "confirmed"] += 1
                if e.decisions()[0] and e.difference[0]*a[0] > 0:
                    outcomes[e.label, "all three"] += 1
        if e.decisions()[0]:
            outcomes[e.label, "full flag"] += 1
        if details and e.label == "RR" and (e.decisions()[0] or flag(*a) or flag(*b)):
            print("RR", *e.ids, "opening/end/full", flag(*a), flag(*b), e.decisions()[0])
    print("parts", dict(outcomes))


def timing(raw, primary):
    def offsets(i, j):
        a, b = raw[i], raw[j]
        x = D(b["TsTo"])-D(a["TsTo"])
        lags = [1000*x]
        for u, v in zip(ipi.intervals(a), ipi.intervals(b)):
            lags.append(lags[-1]+1000*(v-u))
        return lags

    changes = defaultdict(list)
    for e in primary:
        before, after = offsets(*e.ids[:2]), offsets(*e.ids[2:])
        change = after[0]-before[0]
        changes[e.label].append(abs(change))
        if e.label == "RR" and e.decisions()[0]:
            print("flagged RR", *e.ids, "lag change ms", change, "within spans ms",
                  max(before)-min(before), max(after)-min(after))
    for label, lags in sorted(changes.items()):
        print("median absolute lag change ms", label, median(lags))


def subsets(raw, kept, values, scored, details):
    """Exploratory checks specified in switch-flag-checks.md."""
    for method in ("ends", "odd-even", "two"):
        width = 2 if method == "two" else 3
        halves, counts = {}, defaultdict(Counter)
        for link in sorted(kept):
            n = int(raw[link[0]]["nClicks"])
            count = counts[DATES[raw[link[0]]["REC"][2:5]]]
            if n < 2*width:
                count["short"] += 1
                continue
            spans = (range(1, width+1), range(n-width+1, n+1))
            if method == "odd-even":
                spans = ((1, 3, 5), (2, 4, 6))
            try:
                left, right = [tuple(median(values[i][k] for k in span) for i in link)
                               for span in spans]
            except KeyError:
                count["missing"] += 1
                continue
            halves[link] = (left, right)
            change = tuple(y-x for x, y in zip(left, right))
            count["tested"] += 1
            if flag(*change):
                count["flags"] += 1
                if details:
                    print("within", method, *link, *change)
        for day, count in sorted(counts.items()):
            print(method, day, dict(count))
        total = sum(counts.values(), Counter())
        print(method, "all", dict(total), "flags", total["flags"])
        if method != "odd-even":
            check_parts(halves, scored, details)
            if method == "two":
                print("primary", end=" ")
                check_parts(halves, [e for e in scored if e.old < 2])
    late = {2724, 2726, 2728, 2730, 2734}
    other = [e for e in scored if not late.intersection(e.ids[::2])]
    for name, sample in (("primary", [e for e in scored if e.old < 2]),
                         ("all", scored), ("omit late", other)):
        print(name, "directions", dict(Counter((e.label, pattern(*e.difference)) for e in sample)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    kept, old = match(args.root)
    raw = dict(enumerate(csv_rows(args.root / "S01/sperm-whale-dialogues.csv"), 2))
    values = join(args.root, raw, kept)
    edges = opportunities(raw, kept, old, values)
    scored = [e for e in edges if e.difference and e.label in ("SS", "RR")]
    # Changing from one wearer credit to zero or two forces a change
    # in at least one view. Consensus RR is then impossible by design.
    assert all(e.label == "SS" for e in scored if e.old == 1)
    primary = [e for e in scored if e.old < 2]
    for name, group in (("primary", primary), ("all", scored)):
        unique = {i for e in group for i in e.ids[::2]}
        print(name, "REC pairs", len({(raw[e.ids[0]]["REC"], raw[e.ids[1]]["REC"])
                                      for e in group}),
              "clicks", sum(int(raw[i]["nClicks"]) for i in unique))
        score(name, group)
        deletions(group, values, args.details and name == "all")
        score(name+" no double", [e for e in group if not e.double])
        score(name+" disjoint", list(disjoint(group)))
    for n in range(3):
        score(f"old endpoints {n}", [e for e in scored if e.old == n])
    timing(raw, primary)
    subsets(raw, kept, values, scored, args.details)
    if args.details:
        for e in edges:
            err = [max(abs(a-b) for a, b in zip(ipi.intervals(raw[i]), ipi.intervals(raw[j])))
                   * 1000 for i, j in (e.ids[:2], e.ids[2:])]
            print("pair", e.day, *e.ids, e.old, int(e.double), e.label,
                  *(e.difference or ("NA", "NA")), "gap errors ms", *err,
                  "flag", int(e.decisions()[0]) if e.difference else "NA")


if __name__ == "__main__":
    main()
