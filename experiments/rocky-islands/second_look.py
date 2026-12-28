#!/usr/bin/env python3
"""A second look for loud whales, where an older reading had already heard a sperm whale.

    python3 second_look.py seen.csv second_looked.csv [PROCESSES]        loud clicks in 30 s of each minute of seen.csv
    python3 second_look.py choose second_looked.csv second_hours.csv > second_hours.txt
    python3 second_look.py join all.csv second_hours.csv counted.csv counted_first.csv        after the reading: both lists as one, and the first list alone

The first look (first_look.py) counts loud clicks of any animal. At Hawaii most of them are not from sperm whales. For T-2639 we had read copies of this sound with 10,000 samples a second. In two fixed minutes of every 37.5, if they held 25 clicks, that program tried for a line of echoes off the sea surface, and gave it a score.
seen.csv has the minutes with a score of 6 or more and the echo 200 ms or more after the click: recorder, recording, seconds after its start, score, delay. Of the recordings that can be chosen, 30 s in the middle of each such minute are read at full quality, and clicks of 28 dB or more over the noise are counted. No echo is measured.
The choice: recordings with LOUD such clicks or more in one of their minutes, those with the most first. Up to EACH for a hydrophone, each a day or more from the others, two days or more from every recording that we had opened at this place at full quality before, and none that stands in hours.csv.
Two recorders are left out, OUT: their sound drops out for some hundredths of a second again and again, and the edges look like clicks (T-3086).
Both lists are counted as one. If a hydrophone has a recording with a whale that counts in each list, less than a day from each other, the one of the second list is left out.
"""
import csv, sys, time
from collections import defaultdict
from multiprocessing import get_context
import numpy as np
import islands
import whale as w
from read_islands import pieces

CLICK, LOUD, EACH, AWAY, APART, OUT = 28., 5, 20, 2 * 86400., 86400., ("kauai_a_01", "phr_a_05")


def may():
    """Which recordings can be chosen at all: only these are looked at."""
    from choose_hours import opened
    known = opened(); H = {r["file"] for r in csv.DictReader(open(islands.HERE / "hours.csv"))}
    def f(d, name): q = islands.RECORDERS[d]; t = w.clock(name); s = w.stamp(name)[:8]; return d not in OUT and name not in H and q["first_day"].replace("-", "") <= s <= q["last_day"].replace("-", "") and all(abs(t - x) >= AWAY for x in known[q["place"]])
    return f


def look(j):
    name, size, M = j; o = []
    try:
        P = pieces(name)
        for r in M:
            t = P[0][1] + float(r["after_s"]) + 15; k = max(i for i in range(len(P) - 1) if P[i][1] <= t); a = P[k][0] + t - P[k][1]; b = min(a + 30, P[k + 1][0])          # a minute can run into a rest
            if b - a < 5: o.append(dict(r, seconds=0, loud="", why="rest")); continue
            x, _ = w.sound(name, size, a, b); s = w.clicks(x)["s"]; o.append(dict(r, seconds=round(b - a, 1), loud=int((s >= CLICK).sum()), why=""))
    except Exception as e: o += [dict(r, seconds=0, loud="", why=repr(e)[:80]) for r in M[len(o):]]
    return o


def choose(table, out):
    ok = may(); best, C = {}, defaultdict(list)
    for r in csv.DictReader(open(table)):
        if r["loud"]: v = 60 * int(r["loud"]) / float(r["seconds"]); best[r["deployment"], r["file"]] = max(best.get((r["deployment"], r["file"]), (0, 0)), (int(r["loud"]), v))
    for (d, f), (n, v) in best.items():
        q = islands.RECORDERS[d]
        if n >= LOUD and ok(d, f): C[q["place"], q["hydrophone"]].append((-v, w.clock(f), d, f))
    R, F = [], {}
    for u in sorted(C):
        took = []
        for x in sorted(C[u]):
            if len(took) < EACH and all(abs(x[1] - y[1]) >= APART for y in took): took.append(x)
        print(f"{u[0]:12s} hydrophone {u[1]:4s} with loud clicks and far from known sound {len(C[u]):3d}, taken {len(took):2d}")
        for v, t, d, f in sorted(took, key=lambda x: x[1]):
            if d not in F: F[d] = {a: (b, c) for a, b, c in w.recordings(d)}
            R.append(dict(place=u[0], hydrophone=u[1], deployment=d, file=f, bytes=F[d][f][0], md5=F[d][f][1], loud_a_minute=round(-v, 1)))
    with open(out, "w", newline="") as f: o = csv.DictWriter(f, list(R[0]), lineterminator="\n"); o.writeheader(); o.writerows(R)
    print(len(R), "recordings,", round(sum(r["bytes"] for r in R) / 1e9), "GB,", len({(r["place"], r["hydrophone"]) for r in R}), "hydrophones at", len({r["place"] for r in R}), "places")


def join(table, second, out, first):
    """Column `no` of the whales of the second list that lie less than a day from a recording of the first list with a whale that counts."""
    R = list(csv.DictReader(open(table))); S = {f"p_{r['deployment']}_{w.stamp(r['file'])}" for r in csv.DictReader(open(second))}; A = defaultdict(set); n = set()
    t = lambda r: w.clock(f"x_{r['recording'][-13:]}."); [A[r["place"], r["hydrophone"]].add(t(r)) for r in R if r["recording"] not in S and not r["no"]]
    for r in R:
        if r["recording"] in S and not r["no"] and any(abs(t(r) - x) < APART for x in A[r["place"], r["hydrophone"]]): r["no"] = "less than a day from a recording of the first list"; n.add(r["recording"])
    for name, Q in ((out, R), (first, [r for r in R if r["recording"] not in S])):
        with open(name, "w", newline="") as f: o = csv.DictWriter(f, list(R[0])); o.writeheader(); o.writerows(Q)
        print(f"{name}: {len(Q)} whales, {sum(not r['no'] for r in Q)} count, in {len({r['recording'] for r in Q if not r['no']})} recordings")
    print(len(n), "recordings of the second list left out, less than a day from one of the first")


if __name__ == "__main__":
    if sys.argv[1] in ("choose", "join"): globals()[sys.argv[1]](*sys.argv[2:]); sys.exit()
    G, ok = defaultdict(list), may(); [G[r["deployment"], r["file"]].append(r) for r in csv.DictReader(open(sys.argv[1]))]; G = {k: v for k, v in G.items() if ok(*k)}; size = {}
    for d in {k[0] for k in G}: size.update({a: b for a, b, _ in w.recordings(d)})
    J = [(f, size[f], M) for (d, f), M in sorted(G.items())]; t = time.time(); w.clicks(np.random.default_rng(0).normal(size=w.FS * 2).astype("f4") * 1e-3)
    with get_context("fork").Pool(int(sys.argv[3]) if sys.argv[3:] else 3) as pool: R = [r for o in pool.imap(look, J, 2) for r in o]
    with open(sys.argv[2], "w", newline="") as f: o = csv.DictWriter(f, list(R[0]), lineterminator="\n"); o.writeheader(); o.writerows(R)
    print(len(R), "minutes in", len(J), "recordings,", round(time.time() - t), "s;", sum(r["loud"] == "" for r in R), "could not be read or fell into a rest")
