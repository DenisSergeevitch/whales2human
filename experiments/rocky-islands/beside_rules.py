#!/usr/bin/env python3
"""Beside the two rules of plan.md, all without a vote.

    python3 beside_rules.py counted.csv known_three.csv [sonar.csv] > beside_rules.txt
"""
import csv, itertools, sys
from collections import Counter, defaultdict
import numpy as np
import islands
from rules import chance, column, enough, middles, rest
from verdict import NUMBERS, RECORDINGS, groups, load, orders, pairs, rule1, rule2, strengths, two, units

NAMES = dict(NUMBERS) | {"first_db": "the first return alone", "late_db": "the late energy alone"}


def part(n, text): print(f"\n{n}. {text}")


def alone(R, k, cut):
    """Rule 1 without the whales for which cut says so."""
    S = [r for r in R if not cut(r)]; return rule1(S, k, tries=4000)


def main(counted, known, sonar=None):
    R, Q = load(counted), load(known); print("Middle distance of two hydrophones, chance by lot as in rule 1")
    part(1, "The recorder's own part. Two hydrophones differ by (middle, number of pairs)")
    for k, name in NUMBERS: d = pairs(units(R, k)); print(f"   {name}: " + ", ".join(f"{t} {np.median(d[q]):.2f} ({len(d[q])})" for q, t in (("place", "at one place"), ("hydrophone", "the same one at two places"), ("neither", "nothing in common")) if d[q]))
    part(2, "Rule 1 with other units")
    for k, name in NUMBERS:
        y = rest(R, column(R, k)); p, _, v = middles(R, y); a = chance(*enough(p, v)); U = groups(R, y, ("place", "deployment"), RECORDINGS); g, v = two(U); print(f"   {name}: with every recording as a unit {a:.5f}, with every recorder as a unit {chance(g, v):.5f} ({len(v)} recorders)")
    part(3, "Do the known recordings foretell the order of the places? Rank correlation, chance")
    for k, name in NUMBERS:
        a, b = ({p[0]: v for p, v in groups(x, rest(x, column(x, k)), ("place",), 3).items()} for x in (Q, R)); s = sorted(set(a) & set(b)); print(f"   {name}: " + ("{:+.2f}, {:.4f}".format(*orders([a[q] for q in s], [b[q] for q in s])) if len(s) > 2 else "too few") + f" ({len(s)} places with three recordings or more in both)")
    part(4, "Rule 1 without one place, and without any two")
    P = sorted({r["place"] for r in R})
    for k, name in NUMBERS: o = {q: alone(R, k, lambda r: r["place"] == q) for q in P}; z = {q: alone(R, k, lambda r: r["place"] in q) for q in itertools.combinations(P, 2)}; w = sorted(z.items(), key=lambda x: -np.nan_to_num(x[1], nan=1)); print(f"   {name}: " + ", ".join(f"without {q} {v:.4f}" for q, v in o.items()) + f". Of {len(z)} pairs {sum(v <= .05 for v in z.values())} leave .05 or less; the largest: " + ", ".join(f"without {' and '.join(q)} {v:.4f}" for q, v in w[:3]))
    part(5, "The two parts of the energy by themselves, rule 1"); print("   " + ", ".join(f"{NAMES[k]} {rule1(R, k):.5f}" for k in ("first_db", "late_db")))
    part(6, "More taken out, rule 1")
    WORDS = dict(angle="angle", noise_db="noise", loud="loudness", pulse_ms="own second pulse of the whale (its size)", surface_ms="echo off the surface (how deep the whale is)")
    for out in ((), ("angle", "noise_db"), ("angle", "loud"), ("angle", "noise_db", "loud"), ("angle", "pulse_ms"), ("angle", "surface_ms"), ("angle", "noise_db", "loud", "pulse_ms", "surface_ms")): print(f"   taken out {', '.join(WORDS[x] for x in out) or 'nothing'}: " + ", ".join(f"{name} {rule1(R, k, out):.5f}" for k, name in NUMBERS))
    S = [r for r in R if np.isfinite(r["nowhere_db"]) and r["delay_ms"] <= 12]; print(f"   what 'comes back' 14.5 to 19 ms after the click, {len(S)} whales whose first return comes before 12 ms (a hydrophone at 14.5 m can hear the ground until 19.3 ms): rule 1 {rule1(S, 'nowhere_db'):.4f}, middle {np.median(column(S, 'nowhere_db')):.1f} dB; the stretch of a perfect copy of the clicks: {rule1([r for r in R if np.isfinite(r['copy_stretch'])], 'copy_stretch'):.4f}")
    part(7, "How much nearer is a guess if the place is known? Middle distance between a hydrophone and the middle of the others at its place, and of the other places")
    for k, name in NUMBERS: U = units(R, k); n = Counter(p for p, _ in U); a = [abs(v - np.median([x for u, x in U.items() if u[0] == p and u[1] != h])) for (p, h), v in U.items() if n[p] > 1]; b = [abs(v - np.median([np.median([x for u, x in U.items() if u[0] == q]) for q in n if q != p])) for (p, h), v in U.items() if n[p] > 1]; print(f"   {name}: {np.median(a):.2f} and {np.median(b):.2f}")
    part(8, "Depth of the water and slope of the ground (recorders.csv) against the numbers of the places, three recordings or more: rank correlation, share of orders that go as far to either side")
    D = defaultdict(lambda: ([], [])); [(D[r["place"]][0].append(float(r["depth_m"])), D[r["place"]][1].append(float(r["slope"]))) for r in csv.DictReader(open(islands.HERE / "recorders.csv"))]
    for k, name in NUMBERS:
        U = {p[0]: v for p, v in groups(R, rest(R, column(R, k)), ("place",), RECORDINGS).items()}; s = sorted(U)
        for i, what in enumerate(("depth", "slope")): x = [np.median(D[q][i]) for q in s]; r, p = orders(x, [U[q] for q in s]); print(f"   {name} and {what}: {r:+.2f}, {min(1., 2 * min(p, orders(x, [-U[q] for q in s])[1])):.3f} ({len(s)} places)")
    if sonar:
        part(9, "Rule 2 in other ways: rank correlation with the sonar, chance"); J, K = strengths(sonar), strengths(sonar, False)
        for k in ("all_db", "stretch", "first_db", "late_db"): s, r, p, _ = rule2(R, k, J); print(f"   {NAMES[k]}, sites: {r:+.2f}, {p:.4f} ({len(s)})")
        s, r, p, _ = rule2(R, "all_db", K, "place"); print(f"   what comes back, every place by itself: {r:+.2f}, {p:.4f} ({len(s)})")
        for q in sorted(set(J) & {r["site"] for r in R}):
            s, r, p, _ = rule2([x for x in R if x["site"] != q], "all_db", J); print(f"   what comes back, without {q}: {r:+.2f}, {p:.4f} ({len(s)})")


if __name__ == "__main__": main(*sys.argv[1:4])
