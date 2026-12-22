"""Post-review checks for T-497. Keep the original decisions in switch_flag.py."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from fractions import Fraction
from itertools import accumulate
from pathlib import Path
from statistics import mean, median

sys.path.insert(0, str(Path(__file__).resolve().parent))
import switch_flag as base

CUT = base.CUT
NAMES = ("joint", "A", "B")


def decisions(delta, cut):
    a, b = delta
    return min(a, b) > cut or max(a, b) < -cut, abs(a) > cut, abs(b) > cut


def counts(group, cut):
    """SS hits, RR flags and J, on exactly the same transitions for all rules."""
    out = []
    for label in ("SS", "RR"):
        flags = [decisions(e.difference, cut) for e in group if e.label == label]
        out.append([len(flags), *(sum(f[i] for f in flags) for i in range(3))])
    (s, *hits), (r, *false) = out
    j = [Fraction(h, s) - Fraction(f, r) for h, f in zip(hits, false)] if s and r else None
    return out, j


def daily(group):
    dates = defaultdict(list)
    for e in group:
        dates[e.day].append(e)
    return dict(sorted(dates.items()))


def fmt(scores):
    return [f"{float(x):.6f}" for x in scores] if scores else ["NA"] * 3


def sweep(name, screen, group, writer):
    dates = daily(group)
    mixed = {}
    for day, sample in dates.items():
        totals, j = counts(sample, CUT)
        print(name, screen, day, "SS/RR", *totals, "J", *fmt(j))
        if j:
            mixed[day] = j
    if len(mixed) > 1:
        for omit in mixed:
            rest = [v for day, v in mixed.items() if day != omit]
            print(name, screen, "without", omit, *fmt(map(mean, zip(*rest))))
    for k in range(31):
        cut = D(k) / 100
        (s, r), pooled = counts(group, cut)
        js = [j for sample in dates.values() if (j := counts(sample, cut)[1])]
        equal = [mean(v) for v in zip(*js)]
        if cut == CUT:
            print(name, screen, "pooled SS/RR", s, r, "J", *fmt(pooled),
                  "mixed dates", len(js), "equal J", *fmt(equal))
        if writer:
            writer.writerow([name, screen, f"{cut:.2f}", *s, *r, *fmt(pooled), len(js), *fmt(equal)])


def center(values, i):
    return median(values[i].values())


def precision(raw, kept, old, values, original, root):
    relaxed = base.join(root, raw, kept, gap_tolerance=D(".000001"))
    for i in sorted(relaxed.keys() - values.keys()):
        x = raw[i]
        y, = (r for r in base.csv_rows(root / "S19A/roles.csv")
              if r["REC"] == x["REC"] and D(r["TsTo"]) == D(x["TsTo"]))
        gaps = zip(base.ipi.intervals(x), base.ipi.intervals(y), strict=True)
        print("additional match", i, "unequal gaps (s)", [(a, b) for a, b in gaps if a != b])
    for mode, table in (("exact", values), ("tolerant", relaxed)):
        scored = original
        if mode == "tolerant":
            edges = base.opportunities(raw, kept, old, table)
            scored = eligible(edges)
            before = {e.ids for e in original}
            for e in scored:
                if e.ids not in before:
                    print("added", *e.ids, e.label, "old endpoints", e.old)
        floating = {i: {k: float(v) for k, v in row.items()} for i, row in table.items()}
        for binary in (False, True):
            flags = Counter()
            for e in scored:
                d = base.delta(e.ids, floating) if binary else e.difference
                f = decisions(d, .10 if binary else CUT)
                if f != decisions(e.difference, CUT):
                    print(mode, "float differs", *e.ids, *e.difference, "vs", *d)
                if e.label == "RR":
                    flags["all", f[0]] += 1
                    if e.old < 2:
                        flags["primary", f[0]] += 1
            for name in ("primary", "all"):
                n = flags[name, True]
                print(mode, "float" if binary else "decimal", name, "RR", n, "/", n+flags[name, False])


def median_lag(raw, link):
    a, b = (raw[i] for i in link)
    start = D(b["TsTo"]) - D(a["TsTo"])
    increments = (v-u for u, v in zip(base.ipi.intervals(a), base.ipi.intervals(b), strict=True))
    return 1000 * median(accumulate(increments, initial=start))


def lag_check(raw, primary):
    subset = []
    for e in primary:
        d = median_lag(raw, e.ids[2:]) - median_lag(raw, e.ids[:2])
        if e.label == "RR" and decisions(e.difference, CUT)[0]:
            a, b, c, z = (D(raw[i]["TsTo"]) for i in e.ids)
            print("flagged RR", *e.ids, "first vs median lag change", 1000 * ((z-c) - (b-a)), d,
                  "threshold margin", min(map(abs, e.difference)) - CUT)
        if (e.label == "SS" and abs(d) > D(".3")) or (e.label == "RR" and abs(d) <= D(".2")):
            subset.append(e)
    totals, j = counts(subset, CUT)
    print("timing subset SS/RR", *totals, "pooled J", *fmt(j))
    for day, sample in daily(subset).items():
        totals, j = counts(sample, CUT)
        if j:
            print("timing subset", day, *totals, "J", *fmt(j))


def bouts(raw, kept):
    starts = defaultdict(list)
    for a, b in kept:
        pair = raw[a]["REC"][:6], raw[b]["REC"][:6]
        starts[pair].append((D(raw[a]["TsTo"]), a))
    result = {}
    for pair, series in starts.items():
        prev, k = None, 0
        for t, a in sorted(series):
            if prev is None or t-prev > 120:
                k += 1
            result[a] = pair, k
            prev = t
    return result


def omissions(group, ids):
    for day, sample in daily(group).items():
        if not counts(sample, CUT)[1]:
            continue
        blocks = {ids[e.ids[0]] for e in sample}
        switches = [e for e in sample if e.label == "SS"]
        print("switches, distinct codas and bouts", len(switches),
              len({i for e in switches for i in e.ids[::2]}), len({ids[e.ids[0]] for e in switches}))
        gaps = []
        for block in sorted(blocks):
            rest = [e for e in sample if ids[e.ids[0]] != block]
            _, j = counts(rest, CUT)
            if j:
                gaps.append([j[0]-j[1], j[0]-j[2]])
        print(day, "leave one bout out", len(gaps), "/", len(blocks),
              "joint minus A, B ranges", *[fmt([min(x), max(x)]) for x in zip(*gaps)])


def eligible(edges):
    return [e for e in edges if e.difference is not None and e.label in ("SS", "RR")]


def run(root, writer):
    kept, old = base.match(root)
    raw = dict(enumerate(base.csv_rows(root / "S01/sperm-whale-dialogues.csv"), 2))
    values = base.join(root, raw, kept)
    scored = eligible(base.opportunities(raw, kept, old, values))
    primary = [e for e in scored if e.old < 2]
    if (len(primary), len(scored)) != (93, 165):
        raise ValueError("Original panel changed")
    low = {i: center(values, i) for e in scored for i in e.ids if center(values, i) < 2}
    print("below 2 ms, S01 rows", [(i, str(low[i])) for i in sorted(low)])
    ids = bouts(raw, kept)
    if writer:
        writer.writerow(["panel", "screen", "cut_ms", "SS", *["hits_"+n for n in NAMES],
                         "RR", *["false_"+n for n in NAMES], *["pooled_J_"+n for n in NAMES],
                         "mixed_dates", *["equal_J_"+n for n in NAMES]])
    for name, group in (("primary", primary), ("all", scored)):
        screened = [e for e in group if low.keys().isdisjoint(e.ids)]
        print(name, "dropped", [e.ids for e in group if not low.keys().isdisjoint(e.ids)])
        for screen, sample in (("none", group), ("floor2", screened)):
            sweep(name, screen, sample, writer)
            if name == "primary":
                omissions(sample, ids)
    lag_check(raw, primary)
    precision(raw, kept, old, values, scored, root)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--grid", type=Path, help="write a new TSV of all 124 comparisons")
    args = parser.parse_args()
    if args.grid:
        with args.grid.open("x", newline="") as f:
            run(args.root, csv.writer(f, delimiter="\t", lineterminator="\n"))
    else:
        run(args.root, None)
