#!/usr/bin/env python3
"""Does the stretch go with the strength of the ground in the ship's sonar? The plan had promised this count beside its rules, without a vote and without a direction (beside_rules.py: +.94 over six sites). Here we try to break it. All of this was looked at after the count.

    python3 stretch_sonar.py known_three.csv sonar_files.csv sonar_spots.csv counted.csv counted_first.csv counted_five.csv counted_firstplan.csv counted_strongest.csv > stretch_sonar.txt

A recording is the middle of its whales, a site, a place or a recorder the middle of its recordings, the angle taken out, as in verdict.py. Chance: the share of all orders in which the rank correlation goes as far to either side.
sonar_spots.csv holds the strength right at each recorder, from the same 20 files. It was made like this:

    python3 stretch_sonar.py lists counted.csv known_three.csv judge.csv recorders.csv judge_spots.csv recorders_spots.csv      every recorder with a whale that counts is a place of its own
    python3 sonar.py judge_spots.csv recorders_spots.csv FOLDER | grep -v ,500, > sonar_spots.csv
"""
import csv, math, sys
from collections import defaultdict
import numpy as np
from scipy.stats import rankdata
import islands
import sonar
from verdict import NEAR, NUMBERS, PLACE, RECORDINGS, column, groups, load, orders, rest

FIRST, TRIES = "Hi'ialakai", 20000


def table(f, near=250): return [r for r in csv.DictReader(open(f)) if r.get("beams_20_65") and int(r["near_m"]) == near]


def levels(T, slope):
    """place, ship: the level at 45 degrees, the middle of its files. Steps and limits are those of sonar.lines, the slope of each ship is given."""
    far = lambda k: 20 * math.log10(math.cos(math.radians(k + 2.5)) / math.cos(math.radians(45))); S = defaultdict(list)
    for r in T:
        v = [float(r[f"db_{k}"]) - slope[r["ship"]] * far(k) for k in range(sonar.LOW, sonar.HIGH, 5) if int(r[f"beams_{k}"] or 0) >= sonar.STEP]
        if v and int(r["beams_20_65"]) >= sonar.LEAST: S[r["place"], r["ship"]].append(np.mean(v))
    return {k: np.median(v) for k, v in S.items()}


def scale(T, slope=None):
    """What sonar.places does: the slope of each ship (or one for all, if it is given), and by how much it reads more than the first ship where both passed."""
    own = sonar.lines(T)[0]; own = own if slope is None else dict.fromkeys(own, slope); L = levels(T, own); return own, {s: float(np.mean([v - L[p, FIRST] for (p, q), v in L.items() if q == s and (p, FIRST) in L] or [0.])) for s in own}


def strengths(T, slope, more, sites=True, only=None):
    S, G = defaultdict(list), defaultdict(list); [S[p].append(v - more[s]) for (p, s), v in levels(T, slope).items() if only in (None, s)]; [G[NEAR.get(p, p) if sites else p].append(np.mean(v)) for p, v in S.items()]; return {p: float(np.mean(v)) for p, v in G.items()}


def held(J, G):
    """Rank correlation and its chance to either side."""
    s = sorted(set(J) & set(G), key=lambda q: (J[q], q))
    if len(s) < 4: return "too few"
    x, y = np.array([J[q] for q in s]), np.array([G[q] for q in s]); r, p = orders(x, y); return f"{r:+.2f} ({min(1., 2 * min(p, orders(x, -y)[1])):.4f}, {len(s)})"


def numbers(R, key, least, out=("angle",)): return {k: {u[0]: v for u, v in groups(R, rest(R, column(R, k), out), (key,), least).items()} for k, _ in NUMBERS}


def row(name, J, G): print(f"   {name:66s}" + "".join(f"{held(J, G[k]):24s}" for k, _ in NUMBERS).rstrip())


def within(J, G, home):
    """Recorders of one place alone: how many pairs stand in the same order, and how often as many do if the numbers are dealt out within the places."""
    s = sorted(set(J) & set(G)); P = np.array([home[d] for d in s]); x, y = np.array([J[d] for d in s]), np.array([G[d] for d in s]); a, b = np.nonzero(np.triu((P[:, None] == P[None]) & (np.abs(x[:, None] - x[None]) > .01), 1)); same = lambda y: int(((x[a] - x[b]) * (y[a] - y[b]) > 0).sum()); rng = np.random.default_rng(3); more = 0
    for _ in range(TRIES):
        z = y.copy()
        for q in sorted(set(P)): k = np.nonzero(P == q)[0]; z[k] = y[rng.permutation(k)]
        more += same(z) >= same(y)
    return f"{same(y)} of {len(a)} pairs, chance {(more + 1) / (TRIES + 1):.3f}"


def lists(counted, known, judge, recorders, judge_out, recorders_out):
    W = {r["deployment"] for f in (counted, known) for r in load(f)}; R = [r for r in csv.DictReader(open(recorders)) if r["deployment"] in W]; J = [r | {"places": "; ".join(q["deployment"] for p in r["places"].split("; ") for q in R if q["place"] == p)} for r in csv.DictReader(open(judge))]
    for f, X in ((judge_out, [r for r in J if r["places"]]), (recorders_out, [r | {"place": r["deployment"]} for r in R])):
        with open(f, "w", newline="") as g: o = csv.DictWriter(g, list(X[0]), lineterminator="\n"); o.writeheader(); o.writerows(X)


def main(known, files, spots, counted, *others):
    R, K = load(counted), load(known); T = table(files); slope, more = scale(T); J = strengths(T, slope, more); P = strengths(T, slope, more, False); G = numbers(R, "site", PLACE); H = numbers(R, "place", 1)
    print("1. THE SITES. Rank correlation with the strength of the ground in the ship's sonar (chance to either side, number of sites or places)\n" + " " * 69 + "what comes back         the stretch"); row(f"the count: sites with {PLACE} recordings or more, beams within 250 m", J, G)
    for near in (100, 500): t = table(files, near); row(f"beams within {near} m", strengths(t, *scale(t)), G)
    row("Lambert's law as in the book, for both ships", strengths(T, *scale(T, 1.)), G); row("nothing taken off for the angle of the beams", strengths(T, *scale(T, 0.)), G)
    row(f"every place by itself, {PLACE} recordings or more", P, numbers(R, "place", PLACE)); row("all ten places, one recording or more", P, H); row("only places that the Hi'ialakai passed, one recording or more", strengths(T, slope, more, False, FIRST), H)
    for q in sorted(G["stretch"], key=J.get): row(f"without {q}", {p: v for p, v in J.items() if p != q}, G)
    for f, name in zip(others, ("the first list alone", "whales of five windows in a row", "everything as the plan first stood", "the window at the strongest return")): Q = load(f); row(name + ", sites", J, numbers(Q, "site", PLACE)); row(name + ", places", P, numbers(Q, "place", PLACE))
    Q = [r for r in R if r["all_db"] > -37.9]; row(f"without the {len(R) - len(Q)} whales from whose ground nothing comes back", J, numbers(Q, "site", PLACE)); first = {}; [first.setdefault(r["recording"], r) for r in R]; row("only the first whale of each recording", J, numbers(list(first.values()), "site", PLACE))
    row("noise taken out, too", J, numbers(R, "site", PLACE, ("angle", "noise_db"))); row("noise and loudness taken out, too", J, numbers(R, "site", PLACE, ("angle", "noise_db", "loud"))); print(f"   {'what comes back taken out of the stretch, too':66s}{'':24s}{held(J, numbers(R, 'site', PLACE, ('angle', 'all_db'))['stretch'])}")
    print("  The known recordings of T-2959 (another sound, the same places and the same sonar)"); row(f"known recordings alone, sites with {RECORDINGS} or more", J, numbers(K, "site", RECORDINGS)); row(f"known recordings alone, places with {RECORDINGS} or more", P, numbers(K, "place", RECORDINGS)); row("known and new together, sites", J, numbers(R + K, "site", PLACE)); row("known and new together, places", P, numbers(R + K, "place", PLACE))
    home = {r["deployment"]: r["place"] for r in R + K}; print(f"\n2. RIGHT AT EACH RECORDER, with {RECORDINGS} recordings or more. Strength from the beams around it, on the scale of the places. Recorders of one place are neighbours, and at Saipan three have the same listed position: this is no count of separate cases"); t = table(spots); S = strengths(t, slope, more, False); u = strengths(table(spots, 100), slope, more, False)
    for name, Q in (("new recordings", R), ("known recordings", K), ("both together", R + K)): V = numbers(Q, "deployment", RECORDINGS); row(name, S, V); row(name + ", beams within 100 m", u, V); print("      recorders of one place alone, in the same order as the sonar: " + "; ".join(f"{n} {within(S, V[k], home)}" for k, n in NUMBERS))
    V = numbers(R, "deployment", RECORDINGS); n = {d: len({r["recording"] for r in R if r["deployment"] == d}) for d in V["stretch"]}; m = {k: np.median(column(R, k)) for k, _ in NUMBERS}; print("\n   place         recorder      recordings   sonar, dB   what comes back, dB   the stretch"); [print(f"   {home[d]:12s}  {d:12s}  {n[d]:10d}   {S[d]:9.1f}   {V['all_db'][d] + m['all_db']:19.1f}   {V['stretch'][d] + m['stretch']:11.2f}") for d in sorted(set(S) & set(n), key=lambda d: (S[d], d))]


if __name__ == "__main__": lists(*sys.argv[2:]) if sys.argv[1] == "lists" else main(*sys.argv[1:])
