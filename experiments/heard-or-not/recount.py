"""Second count of the two votes. Shares no code with score.py.

python3 -I experiments/heard-or-not/recount.py
"""
import csv
import random
from fractions import Fraction
from math import comb
from pathlib import Path
from statistics import quantiles

D = Path(__file__).resolve().parent


def table(name):
    with open(D / name, newline="") as f:
        return list(csv.DictReader(f))


def value(text):
    return Fraction(text.translate({0x2212: "-", ord(","): None, ord("%"): None}).lstrip("+"))


owner = {p["page"]: p["owner"] for p in table("frame.csv")}
first = {(r["page"], r["type"]): r for r in table("codes.csv")}


def later(old, name):
    new = dict(old)
    for r in table(name):
        new.pop((r["page"], "nothing"), None)
        new[r["page"], r["type"]] = r
    return new


both = later(first, "added.csv")
third = later(both, "third.csv")
stages = ("first pass", first), ("corrected", both), ("third pass", third)

for title, codes in stages:
    for kind in ("displaced", "unheard"):
        halves = {}                                      # owner -> list of 2, 1, 0 for ahead, equal, behind
        for (page, t), r in codes.items():
            if t == kind and r["sub"] != "all" and r["better"] in ("higher", "lower"):
                gap = value(r["real"]) - value(r["control"])
                gap = -gap if r["better"] == "lower" else gap
                halves.setdefault(owner[page], []).append((gap > 0) - (gap < 0) + 1)
        flat = [h for v in halves.values() for h in v]
        names, rng, shares = sorted(halves), random.Random(20261227), []
        for _ in range(20000):
            pool = [h for _ in names for h in halves[names[int(rng.random() * len(names))]]]
            shares.append(50 * sum(pool) / len(pool))
        cut = quantiles(shares, n=80)                    # 1.25% steps
        signs = [sum(v) - len(v) for v in halves.values()]
        print(f"{title:10} {kind:9} {flat.count(2)} ahead, {flat.count(0)} behind, {flat.count(1)} equal of {len(flat)}, "
              f"{len(names)} owners: {50 * sum(flat) / len(flat):.1f}% ({cut[0]:.1f} to {cut[-1]:.1f}), "
              f"owners mostly ahead {sum(s > 0 for s in signs)}, mostly behind {sum(s < 0 for s in signs)}")

# Not planned. Looked at after the score: do pages that print a tail, as in T-2970, lean more than the others?
print()
for title, codes in stages:
    rows = [r for (p, t), r in codes.items() if t == "displaced" and r["sub"] != "all" and r["better"] in ("higher", "lower")]
    tails = [r for r in rows if value(r["control"]) == Fraction(1, 2) and r["better"] == "lower" and value(r["real"]) <= 1]
    other = [r for r in rows if r not in tails]
    wins = sum(value(r["real"]) < Fraction(1, 2) for r in tails)
    rest = sum((value(r["real"]) - value(r["control"])) * (1 if r["better"] == "higher" else -1) > 0 for r in other)
    low = sum(value(r["real"]) <= Fraction(1, 20) for r in tails)
    print(f"{title:10} tails: {wins} of {len(tails)} below .5, {low} at or below .05 where {len(tails) / 20:.0f} are expected. "
          f"Other scores: {rest} of {len(other)} ahead")

# After review. Do comparisons that were found late lean like those of the first pass? Exact two-sided test of the counts.
print()
for kind in ("displaced", "unheard"):
    side = {}
    for key, r in third.items():
        if key[1] == kind and r["sub"] != "all" and r["better"] in ("higher", "lower"):
            gap = (value(r["real"]) - value(r["control"])) * (1 if r["better"] == "higher" else -1)
            if gap:
                side[key[0]] = (key in first, gap > 0)
    a, b, c, d = (sum(v == w for v in side.values()) for w in ((True, True), (True, False), (False, True), (False, False)))
    ways = {k: comb(a + b, k) * comb(c + d, a + c - k) for k in range(max(0, a - d), min(a + b, a + c) + 1)}
    p = sum(w for w in ways.values() if w <= ways[a]) / sum(ways.values())
    print(f"{kind:9} first pass {a} ahead, {b} behind. Found later {c} ahead, {d} behind. p = {p:.3f}")
