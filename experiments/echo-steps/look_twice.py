#!/usr/bin/env python3
"""A question asked after the count, so exploratory and without a vote. Where do the false lines come from, and is the finder better if it looks twice?

    python3 look_twice.py read FOLDER OUT.csv [PROCESSES]      reads every piece that holds a line again (about 50 MB each). FOLDER: new or known, the tables of read_steps.py
    python3 look_twice.py count FOLDER OUT.csv                 the sums
    python3 look_twice.py all > look_twice.txt                 the sums of the tables in new, known and lot

**Why false lines need not be mistakes.** The plan counts a line as false if it is found with time turned round, because no echo comes before its click. But a loud echo stands in the list of clicks as a click of its own.
Before it stand the click and its other echoes, always by the same time. So one whale with several loud echoes makes lines with time turned round, too, and nothing is wrong with them.

**Looking twice.** The finder looks, and every listed click that stands where one of its lines says that the echo of another click has to be (fainter.behind) comes off the list. Then it looks again, forward and with time turned round.
A control: as many clicks taken off by lot. And a second way that knows nothing of lines and treats both directions of time alike: only the strongest click in each GAP s stays on the list, with its own control by lot.
"""
import csv, os, sys, time
from collections import defaultdict
from multiprocessing import get_context
import numpy as np
import fainter as f

GAP = .35
WAYS = dict(once="the finder of the test", twice="looking twice", twice_lot="as many clicks taken off by lot", strongest=f"only the strongest click in each {GAP} s", strongest_lot="as many clicks taken off by lot")
FIELDS = ["recording", "place", "piece", *(f"{w}{e}" for w in WAYS for e in ("_clicks", "", "_turned"))]


def look(z):
    """Looking twice: the lines, and the lines with time turned round, once the loud echoes are off the list. For use_steps.py."""
    import read_steps as rs
    k = ~f.behind(z, rs.find(z)); d = dict(L=z["L"], t=z["t"][k], s=z["s"][k]); return rs.find(d), rs.find(d, -1)


def one(j):
    import read_steps as rs, whale as w
    z = w.clicks(f.piece_of(j)); t, s = z["t"], z["s"]; F = rs.find(z); g = np.random.default_rng(int(w.clock(j[0]["file"])) + j[1]); T = []; q = dict(recording=j[0]["recording"], place=j[0]["place"], piece=j[1])
    for i in np.argsort(-s, kind="stable"):
        if all(abs(t[i] - u) > GAP for u in T): T.append(t[i])
    keep = dict(once=np.ones(len(t), bool), twice=~f.behind(z, F), strongest=np.isin(t, T))
    for k in ("twice", "strongest"): keep[k + "_lot"] = np.isin(np.arange(len(t)), g.choice(len(t), int(keep[k].sum()), replace=False))
    for k, v in keep.items(): d = dict(L=z["L"], t=t[v], s=s[v]); q.update({k + "_clicks": int(v.sum()), k: len(rs.find(d)), k + "_turned": len(rs.find(d, -1))})
    return q


def read(folder, out, processes=4):
    """Rows are written as they come, and a run that was cut off goes on where it stopped."""
    import read_steps as rs
    rs.load(); R = {r["recording"]: r for r in f.table(folder, "recordings") if not r["error"]}; there = {(r["recording"], int(r["piece"])) for r in csv.DictReader(open(out))} if os.path.exists(out) else set(); t = time.time()
    J = [(R[a], b) for a, b in sorted({(r["recording"], int(r["piece"])) for r in f.table(folder, "lines") if r["recording"] in R} - there)]
    with open(out, "a", newline="") as o, get_context("fork").Pool(processes, maxtasksperchild=8) as pool:
        w = csv.DictWriter(o, FIELDS, lineterminator="\n"); w.writeheader() if not there else None
        for i, q in enumerate(pool.imap_unordered(one, J), 1): w.writerow(q); o.flush(); print(i, "of", len(J), q["recording"], q["piece"], "lines, turned round:", *(f"{q[k]} {q[k + '_turned']}," for k in WAYS), f"{time.time() - t:.0f} s", flush=True)
    Q = sorted(csv.DictReader(open(out)), key=lambda r: (r["recording"], int(r["piece"])))
    with open(out, "w", newline="") as o: w = csv.DictWriter(o, FIELDS, lineterminator="\n"); w.writeheader(); w.writerows(Q)


def count(folder, out):
    """All pieces, then by the rule of the plan: a half of a recording (its even or its odd pieces) counts if the other half is clean."""
    import count_steps as c
    R = [r for r in f.table(folder, "recordings") if not r["error"]]; G = defaultdict(list); [G[r["recording"]].append(r) for r in csv.DictReader(open(out))]; total = lambda Q, k: sum(int(q[k]) for q in Q); Q = [q for r in R for q in G[r["recording"]]]; plan = {}
    for e, w in (("", "1"), ("_turned", "-1")): assert total(Q, "once" + e) == sum(r["sense"] == w and r["recording"] in G for r in f.table(folder, "lines"))          # the finder gives what stands in the table of the count
    print(f"{folder}: {len(R)} recordings, {len(Q)} pieces of {len({q['recording'] for q in Q})} of them hold a line\n\n1. Every piece\n   way                                         clicks on the list      lines   turned round, so false")
    for k, name in WAYS.items(): print(f"   {name:42s} {total(Q, k + '_clicks'):8d} = {100 * total(Q, k + '_clicks') / total(Q, 'once_clicks'):3.0f} of 100 {total(Q, k):10d} {total(Q, k + '_turned'):10d}")
    print("\n2. By the rule of the plan (a half counts if the other half is clean)")
    for k, name in WAYS.items():
        U, clean = defaultdict(list), set()
        for r in R:
            q = G[r["recording"]]; L = [dict(piece=v["piece"], sense=w) for v in q for w, e in ((1, ""), (-1, "_turned")) for _ in range(int(v[k + e]))]; n, m = total(q, k), total(q, k + "_turned"); U[r["place"]] += [(int(h[1]), int(h[0])) for h in c.halves(L)]
            if n >= c.LINES and m <= c.TURNED * n: clean.add(r["recording"])
        plan[k] = U, clean; print(f"   {name:42s} false {c.say(c.share([u for v in U.values() for u in v]))}; {len(clean)} recordings clean")
    print("\n3. The same by place: false lines, lines, clean recordings of all. The finder of the test, looking twice")
    for p in [p for p in c.ORDER if any(r["place"] == p for r in R)]: x = lambda k: (lambda u: f"{sum(a for a, _ in u):4d} of {sum(b for _, b in u):4d} = {100 * sum(a for a, _ in u) / max(1, sum(b for _, b in u)):4.1f}, {sum(r['recording'] in plan[k][1] for r in R if r['place'] == p):3d} of {sum(r['place'] == p for r in R):3d}")(plan[k][0][p]); print(f"   {p:12s} {x('once')} | {x('twice')}")
    print("\n4. Every recording with five false lines or more: lines and lines turned round of the finder of the test, looking twice, as many clicks taken off by lot")
    for k, q in sorted(G.items(), key=lambda v: -total(v[1], "once_turned")):
        if total(q, "once_turned") >= 5: print(f"   {k[2:]:32s} " + " | ".join(f"{total(q, w):4d} {total(q, w + '_turned'):4d}" for w in ("once", "twice", "twice_lot")))
    big = lambda k: total(G[k], "once_turned") > 0; S = [k for k in G if big(k)]; print(f"   all {len(S)} recordings with a false line: none left in {sum(total(G[k], 'twice_turned') == 0 for k in S)} after looking twice, in {sum(total(G[k], 'twice_lot_turned') == 0 for k in S)} by lot")
    a, b = (plan[k][1] for k in ("once", "twice")); both = [q for k in a & b for q in G[k]]; say = lambda K: "; ".join(f"{k[2:]} {total(G[k], 'once')} {total(G[k], 'once_turned')}, {total(G[k], 'twice')} {total(G[k], 'twice_turned')}" for k in sorted(K)) or "none"
    print(f"\n5. Clean recordings: lines and lines turned round of the finder of the test, looking twice\n   clean both times, {len(a & b)}: {total(both, 'once')} {total(both, 'once_turned')}, {total(both, 'twice')} {total(both, 'twice_turned')}\n   clean only after looking twice, {len(b - a)}: {say(b - a)}\n   clean no longer, {len(a - b)}: {say(a - b)}")


def every():
    for i, f in enumerate(("new", "known", "lot")): print("\n" if i else "", end=""); count(f, f"{f}/look_twice.csv")


if __name__ == "__main__": dict(all=every, read=lambda a, b, p=4: read(a, b, int(p)), count=count)[sys.argv[1]](*sys.argv[2:])
