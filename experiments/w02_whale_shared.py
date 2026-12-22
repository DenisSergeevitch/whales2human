"""W02 by whale, second post hoc check after review: trips that are the same dive.

Added after the pre-publication review of this branch, not part of the frozen
plan. It does not import the scorer, the check or the first review script.

Some W02 dates have two tagged whales. When both tags record the same exchange
and both wearers then dive, the two trips are one event counted twice. This
script puts each same-date tag pair with a published clock offset on one clock,
lists trip pairs whose codas fall within 120 s (same exchange) or 1,200 s (the
20-minute outcome windows overlap), and reruns the exact exchange tests with
each same-exchange dive counted once.

Offsets (second tag time = first tag time + offset, seconds) are the published
values in experiments/README.md (vowel-move replay): 119a/b -1870.161,
078a/c -2466.838, 090a/b -1449.715. Other same-date pairs (078a/b, 078b/c,
106a/b) have no published offset and are not checked.

Usage:
  python3 -I experiments/w02_whale_shared.py DIALOGUES_CSV RETAG_CSV
"""
import csv
import sys
from fractions import Fraction
from itertools import combinations
from pathlib import Path

OFFSETS = {("sw119a", "sw119b"): -1870.161, ("sw078a", "sw078c"): -2466.838,
           ("sw090a", "sw090b"): -1449.715}
SAME_EXCHANGE_S = 120.0
WINDOW_S = 1200.0
DISPUTED = {"2100", "2152"}


def load(dialogues, retag):
    here = Path(__file__).resolve().parent
    with (here / "dive-events.csv").open(newline="", encoding="utf-8") as fh:
        trips = list(csv.DictReader(fh))
    with open(dialogues, newline="", encoding="utf-8-sig") as fh:
        lines = list(csv.reader(fh))
    head = lines[0]
    i_t, i_rec = head.index("TsTo"), head.index("REC")
    wearer = {}
    with open(retag, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            wearer.setdefault(r["Tag"], set()).add(r["Name"].strip())
    for t in trips:
        line = lines[int(t["dialogue_row"]) - 1]  # file line number, header is line 1
        assert line[i_rec].startswith(t["tag"]), (t, line[i_rec])
        t["time"] = float(line[i_t])
        names = wearer[t["tag"]]
        assert len(names) == 1, (t["tag"], names)
        t["whale"] = next(iter(names))
        for k in ("fast", "descending", "away"):
            t[k] = int(t[k])
    return trips


def block_distribution(group, label):
    """Exact distribution of hits when `label` is exchanged among the group's trips."""
    n, k = len(group), sum(g[label] for g in group)
    dist = {}
    for chosen in combinations(range(n), k):
        hits = sum((i in chosen) == (g["away"] == 1) for i, g in enumerate(group))
        dist[hits] = dist.get(hits, 0) + 1
    return dist


def exact_test(trips, block, label="fast"):
    blocks = {}
    for t in trips:
        blocks.setdefault(t[block], []).append(t)
    total = {0: 1}
    for group in blocks.values():
        d, new = block_distribution(group, label), {}
        for a, x in total.items():
            for b, y in d.items():
                new[a + b] = new.get(a + b, 0) + x * y
        total = new
    count = sum(total.values())
    observed = sum(t[label] == t["away"] for t in trips)
    expected = Fraction(sum(h * c for h, c in total.items()), count)
    p = Fraction(sum(c for h, c in total.items() if h >= observed), count)
    return observed, len(trips), float(expected), float(p)


def show(name, trips, block, label="fast"):
    o, n, e, p = exact_test(trips, block, label)
    print(f"  {name:<58} {o}/{n} vs {e:.2f} expected, p {p:.3g}")


def main():
    trips = load(sys.argv[1], sys.argv[2])
    print("Cross-tag trip pairs on one clock (published offsets):")
    same = []
    for (a, b), off in OFFSETS.items():
        for x in (t for t in trips if t["tag"] == a):
            for y in (t for t in trips if t["tag"] == b):
                gap = y["time"] - (x["time"] + off)
                if abs(gap) <= WINDOW_S:
                    kind = "same exchange" if abs(gap) <= SAME_EXCHANGE_S else "windows overlap"
                    print(f"  {x['date']} {a} row {x['dialogue_row']} ({x['whale']}, fast {x['fast']}, away {x['away']})"
                          f" ~ {b} row {y['dialogue_row']} ({y['whale']}, fast {y['fast']}, away {y['away']}):"
                          f" {gap:+.1f} s, {kind}")
                    if abs(gap) <= SAME_EXCHANGE_S:
                        same.append((x, y))
    print(f"  same-exchange pairs: {len(same)}")

    first = {x["dialogue_row"] for x, _ in same}
    second = {y["dialogue_row"] for _, y in same}
    drop = lambda rows: [t for t in trips if t["dialogue_row"] not in rows]

    print("\nPer whale (exchange within the whale):")
    pinchy = [t for t in trips if t["whale"] == "PINCHY"]
    fork = [t for t in trips if t["whale"] == "FORK"]
    show("PINCHY, all 9", pinchy, "whale")
    show("PINCHY, without disputed rows 2100, 2152", [t for t in pinchy if t["dialogue_row"] not in DISPUTED], "whale")
    show("PINCHY, without its same-exchange trips", [t for t in pinchy if t["dialogue_row"] not in first], "whale")
    show("PINCHY, without both", [t for t in pinchy if t["dialogue_row"] not in DISPUTED | first], "whale")
    show("FORK, all 16", fork, "whale")
    show("FORK, without its same-exchange trips", [t for t in fork if t["dialogue_row"] not in second], "whale")

    print("\nPooled, each same-exchange dive counted once:")
    for block in ("tag", "whale"):
        show(f"within {block}, all 45", trips, block)
        show(f"within {block}, keep {sorted(first)}, drop {sorted(second)}", drop(second), block)
        show(f"within {block}, keep {sorted(second)}, drop {sorted(first)}", drop(first), block)
        show(f"within {block}, movement, drop {sorted(second)}", drop(second), block, "descending")

    print("\nChance that every informative whale reaches its expected hits (exchange within whale):")
    prod = Fraction(1)
    for whale in sorted({t["whale"] for t in trips}):
        g = [t for t in trips if t["whale"] == whale]
        if 0 < sum(t["fast"] for t in g) < len(g):
            d = block_distribution(g, "fast")
            total = sum(d.values())
            exp = Fraction(sum(h * c for h, c in d.items()), total)
            q = Fraction(sum(c for h, c in d.items() if h >= exp), total)
            prod *= q
            print(f"  {whale:<8} n {len(g):>2}  P(hits >= expected) {float(q):.3f}")
    print(f"  all six together, if independent: {float(prod):.3f}")


if __name__ == "__main__":
    main()
