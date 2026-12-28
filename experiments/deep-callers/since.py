#!/usr/bin/env python3
"""Count three once more, among moments with the same time since a whale was last heard to come up (promised by plan.md, without a vote).
A whale that has just come up breathes for some ten minutes and then dives, with or without a call. So a moment of the same encounter is a fair one only if the last whale came up about as long ago.

    KEEP=around python3 since.py sound calls.csv around.csv after.csv since.csv     from the sound that leaving.py has kept: for every moment the seconds since the last piece of an echo line that goes up (after.py), empty if none was heard since the sound begins, 68 minutes before the call
    python3 since.py after.csv departures.csv since.csv                   the count
"""
import csv, sys
import numpy as np
from multiprocessing import Pool
import leaving as l
from after import BEFORE, KNOWN, LONG, MOMENTS, SLOPE, pieces, value
from depart import WHEN
from score import key, load

NEAR = (120., 180., 300.)                                          # s: how much longer or shorter ago
DRAWS = 100000


def one(a):
    r, clock = a; P = pieces(*l.table(l.span(r["deployment"], clock, BEFORE, LONG - BEFORE), LONG)); up = P[P[:, 1] <= -SLOPE + 1e-6, 0]
    return [(r["call"], int(s), f"{s + BEFORE - q.max():.0f}" if len(q := up[up <= s + BEFORE - KNOWN]) else "") for s in MOMENTS]


def sound(calls, around, table, out):
    """Only the encounters that count: the sound around their call is whole."""
    clock = {key(r): l.middle(r) for r in load(calls)}; whole = {r["call"] for r in csv.DictReader(open(table)) if r["moment"] == "0" and r["turned"] == "" and r["whole"] == "1"}; J = [(r, clock[r["call"]]) for r in csv.DictReader(open(around)) if r["call"] in whole]
    with Pool(4) as p, open(out, "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(["call", "moment", "s_since_up"]); W.writerows(x for o in p.imap(one, J, chunksize=1) for x in o)


def main(table, departures, since):
    by, T, S = {}, {}, {}
    for r in csv.DictReader(open(table)):
        if r["turned"] == "": by.setdefault(r["call"], []).append(r)
    for r in csv.DictReader(open(departures)): T.setdefault(r["call"], []).append(float(r["s_after_call"]))
    for r in csv.DictReader(open(since)): S[r["call"], float(r["moment"])] = float(r["s_since_up"]) if r["s_since_up"] else np.nan
    E = [r for r in by.values() if next(x for x in r if x["moment"] == "0")["whole"] == "1"]; n = lambda c, m: sum(m + WHEN[0] < t <= m + WHEN[1] for t in T.get(c, [])); g = np.random.default_rng(1)
    own = {r[0]["call"]: S[r[0]["call"], 0.] for r in E}; some = [c for c, s in own.items() if s == s]; print(f"{len(E)} encounters, in {len(some)} of them a whale was heard to come up in the hour before the call, {np.median([own[c] for c in some]) / 60:.0f} minutes before it in the middle. 6 to 12 minutes after the calls {sum(n(c, 0.) for c in some)} whales leave in these encounters and {sum(n(c, 0.) for c in own if c not in some)} in the others")
    like = lambda a, b, near: abs(a - b) <= near if a == a and b == b else a != a and b != b      # none heard is a class of its own
    for near in NEAR:
        for name, C in (("a whale was heard to come up", some), ("none was heard", [c for c in own if c not in some]), ("all", list(own))):
            seen = used = many = 0; x = np.zeros(DRAWS)
            for r in E:
                c = r[0]["call"]; same = [m for m in (float(q["moment"]) for q in r if q["whole"] == "1") if m == 0 or like(S[c, m], own[c], near)]
                if c in C and len(same) > 1: used += 1; many += len(same); seen += n(c, 0.); x += g.choice([n(c, m) for m in same], DRAWS)
            print(f"   within {near / 60:.0f} minutes, {name}: {used} encounters with such moments, {many / max(1, used):.1f} each with the call. {seen} whales leave after the calls, {x.mean():.1f} after a moment drawn by lot, p = {(x >= seen).mean():.2g}")


if __name__ == "__main__": sound(*sys.argv[2:]) if sys.argv[1] == "sound" else main(*sys.argv[1:])
