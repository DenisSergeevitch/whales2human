#!/usr/bin/env python3
"""The count of plan.md.

    python3 verdict.py counted.csv [sonar.csv] > verdict.txt          counted.csv from who_counts.py; sonar.csv: place, strength_db (the judge, read only after counted.csv is public)

Each recording is worth the middle of its whales. The angle is taken out first, by one curve for all whales (second degree in its sine), as in ../two-numbers.
Rule 1, the place and not the recorder. Unit: one hydrophone at one place, the middle of its recordings, three or more. Do two hydrophones at one place give the same numbers? By chance: the places are dealt out by lot among the units, 20,000 times. Fewer than ten such hydrophones or four such places: undecided.
Rule 2, the judge. Unit: one site, the middle of its recordings, five or more. Places less than 3 km apart are one site. Does more come back where the ship's sonar hears a stronger ground? Rank correlation, one-sided, all orders of the sites.
"""
import csv, itertools, sys
from collections import Counter, defaultdict
import numpy as np
from scipy.stats import rankdata
import islands
from rules import chance, column, rest, verdict

NUMBERS = [("all_db", "what comes back"), ("stretch", "the stretch")]
RECORDINGS, PLACE, SITES, TRIES, UNITS, PLACES = 3, 5, 6, 20000, 10, 4                # recordings that a hydrophone and a site need; sites that rule 2 needs; lots; hydrophones and places that rule 1 needs
NEAR = {"PHR B north": "PHR B", "PHR B south": "PHR B", "Wake west": "Wake", "Wake east": "Wake"}
TEXT = {"place", "deployment", "recording", "hydrophone", "no", "site"}


def load(f, all_=False): return [{k: v if k in TEXT else float(v or "nan") for k, v in (r | {"site": NEAR.get(r["place"], r["place"])}).items()} for r in csv.DictReader(open(f)) if all_ or not r["no"]]


def groups(R, y, keys, least):
    """The middle of the recordings of each group, a recording being the middle of its whales. least: recordings that a group needs."""
    A, B = defaultdict(list), defaultdict(list)
    for r, v in zip(R, y): A[tuple(r[k] for k in keys), r["recording"]].append(v)
    for (g, _), v in A.items(): B[g].append(np.median(v))
    return {g: float(np.median(v)) for g, v in sorted(B.items()) if len(v) >= least}


def units(R, k, out=("angle",)): return groups(R, rest(R, column(R, k), out), ("place", "hydrophone"), RECORDINGS)


def two(U):
    """Units at places that have two or more: place, value."""
    n = Counter(p for p, _ in U); g = [u for u in U if n[u[0]] > 1]; return np.array([p for p, _ in g]), np.array([U[u] for u in g])


def rule1(R, k, out=("angle",), tries=TRIES): P, v = two(units(R, k, out)); return chance(P, v, tries) if len(v) > len(set(P)) > 1 else np.nan


def orders(a, b, lots=0):
    """Rank correlation, and the share of all orders in which it is as high (with more than 9 places 200,000 of them by lot, or as many as asked)."""
    a, b = (x - x.mean() for x in (rankdata(a), rankdata(b))); s = np.sqrt((a @ a) * (b @ b)); n = len(a)
    o = np.array(list(itertools.permutations(range(n)))) if n < 10 and not lots else np.concatenate([[range(n)], np.random.default_rng(1).permuted(np.tile(np.arange(n), (lots or 200000, 1)), axis=1)]); return a @ b / s, float(np.mean(b[o] @ a >= a @ b - 1e-9))


def pairs(U):
    """Middle distance of two units: other hydrophone at one place, one hydrophone at two places, other hydrophone and other place."""
    o = defaultdict(list)
    for (a, x), (b, y) in itertools.combinations(U.items(), 2): o["place" if a[0] == b[0] else "hydrophone" if a[1] == b[1] else "neither"].append(abs(x - y))
    return o


def strengths(f, by_site=True):
    """The sonar's strength of each site (the mean of its places), or of each place."""
    J = defaultdict(list); [J[NEAR.get(r["place"], r["place"]) if by_site else r["place"]].append(float(r["strength_db"])) for r in csv.DictReader(open(f))]; return {p: float(np.mean(v)) for p, v in J.items()}


def rule2(R, k, J, key="site"):
    """Sites (or places) with enough recordings and a strength; rank correlation, chance, what they send back."""
    G = {p[0]: v for p, v in groups(R, rest(R, column(R, k)), (key,), PLACE).items()}; s = sorted(set(G) & set(J), key=J.get); return s, *(orders([J[q] for q in s], [G[q] for q in s]) if len(s) > 2 else (np.nan, np.nan)), G


def spread(v): return f"{np.median(v):6.2f} ({np.quantile(v, .25):.2f} to {np.quantile(v, .75):.2f})"


def main(counted, sonar=None):
    every, R = load(counted, True), load(counted); print(f"{len(R)} whales count of {len(every)} that were followed, in {len({r['recording'] for r in R})} recordings, {len({(r['place'], r['hydrophone']) for r in R})} hydrophones at {len({r['place'] for r in R})} places\n")
    print("place        hydrophone  recorders                recordings  whales   what comes back, dB       the stretch            angle")
    for u in sorted({(r["place"], r["hydrophone"]) for r in R}): S = [r for r in R if (r["place"], r["hydrophone"]) == u]; g = {k: list(groups(S, column(S, k), ("recording",), 1).values()) for k in ("all_db", "stretch", "angle")}; print(f"{u[0]:12s} {u[1]:10s}  {' '.join(sorted({r['deployment'].rsplit('_', 1)[1] for r in S})):22s} {len(g['angle']):10d}  {len(S):6d}   {spread(g['all_db'])}   {spread(g['stretch'])}   {np.median(g['angle']):3.0f}")
    print(f"\nRULE 1: one place, another hydrophone ({RECORDINGS} recordings or more each). A yes: the smaller chance is .025 or less, the other .05 or less"); c = []
    for k, name in NUMBERS: U = units(R, k); P, v = two(U); c.append(rule1(R, k)); d = pairs(U); print(f"{name}: chance {c[-1]:.5f}, {len(v)} hydrophones at {len(set(P))} places. Two of them differ, at one place by {np.median(d['place']):.2f}, " + (f"the same one at two places by {np.median(d['hydrophone']):.2f} ({len(d['hydrophone'])} pairs), " if d["hydrophone"] else "") + f"others at other places by {np.median(d['neither']):.2f}")
    print("VERDICT 1:", verdict([x if np.isfinite(x) else 1. for x in c]) if len(v) >= UNITS and len(set(P)) >= PLACES else f"undecided, fewer than {UNITS} hydrophones or {PLACES} places")
    G = {k: {p[0]: v for p, v in groups(R, rest(R, column(R, k)), ("site",), PLACE).items()} for k, _ in NUMBERS}; print(f"\nSITES with {PLACE} recordings or more, angle taken out: " + ", ".join(f"{p} {v:+.1f} dB {G['stretch'][p]:+.2f}" for p, v in sorted(G["all_db"].items(), key=lambda x: -x[1])))
    if sonar:
        J = strengths(sonar); s, r, p, B = rule2(R, "all_db", J); print(f"\nRULE 2: does more come back where the ship's sonar hears a stronger ground? A yes: chance .05 or less, {SITES} sites or more\nweakest ground first, strength by the sonar and what comes back: " + ", ".join(f"{q} {J[q]:.1f} and {B[q]:+.1f} dB" for q in s)); print(f"rank correlation {r:+.2f}, chance {p:.4f}, {len(s)} sites\nVERDICT 2: " + (f"undecided, fewer than {SITES} sites" if len(s) < SITES else "yes" if p <= .05 else "not shown"))
    return R


if __name__ == "__main__": main(*sys.argv[1:3])
