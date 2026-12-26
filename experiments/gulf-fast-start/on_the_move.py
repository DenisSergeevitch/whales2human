#!/usr/bin/env python3
"""Found after both counts, without a vote: are deep callers on their way up or down more often than whales that hunt at the same depth?

    python3 on_the_move.py            from the tables, also those of sure.py
    python3 on_the_move.py KEEP       writes control-echo.csv first: how loud the echoes of the hunting whales of control.csv are. KEEP: the folder that scan.py filled
"""
import csv, pathlib, sys
import numpy as np
from collections import Counter
from multiprocessing import Pool
from score import DEPTH, delay, heard, key, readable
import second as q

HERE = pathlib.Path(__file__).resolve().parent
MOVES = ("up", "down")


def loudness(a):
    """Echo less straight click, in dB, for the hunting whales of one stretch, as control.py finds them. Echoes as loud as the click itself are read in another way and left out."""
    import hearing as h
    return [dict(deployment=a[0].parent.name, stretch=a[0].stem, middle=round(near["middle"], 2), echo_db=round(float(near["db"]), 2)) for near, _ in h.hunting(a) if h.readable(near) and h.heard(near) and not h.strong(near)]


def share(X, unit, draws=20000):
    """Part going up or down and its 95% limits, by drawing whole units."""
    U = sorted({unit(x) for x in X}); a = np.array([[sum(x["way"] in MOVES for x in X if unit(x) == u), sum(unit(x) == u for x in X)] for u in U], float); b = a[np.random.default_rng(1).integers(0, len(U), (draws, len(U)))].sum(1); low, high = np.percentile(b[:, 0] / b[:, 1], (2.5, 97.5))
    n = Counter(x["way"] for x in X); m = n["up"] + n["down"]; return f"{m} of {len(X)} go up or down ({m / len(X):.0%}, {low:.0%} to {high:.0%}): {n['up']} up, {n['down']} down, {n['level']} level, in {len(U)}"


def main():
    eye, _ = q.words(); C = [r for r in q.calls() if readable(r) and heard(r) and r["way"] in q.KNOWN and eye.get(key(r)) == "call"]; H = [r for r in q.rows("control.csv") if r["way"] in q.KNOWN]; again = [r for f in ("recount.csv", "whole-recount.csv") for r in q.rows(f) if r.get("way") in q.KNOWN and eye.get(r["call"]) == "call"]
    ms, moves = np.array([float(r["own_ms"]) for r in H]), np.array([r["way"] in MOVES for r in H]); print("delay of the echo; 100 ms or more means at least 75 m deep")
    for low, high in ((21, 50), (50, 100), (100, 900)):
        X = [r for r in C if low <= delay(r) < high]; Y = [r for r in H if low <= float(r["own_ms"]) < high]; Z = {r["call"]: r for r in again if r["ms"] and low <= float(r["ms"]) < high}
        print(f"{low} to {high} ms\n  callers: {share(X, lambda r: r['encounter'])} encounters\n  hunting whales: {share(Y, lambda r: (r['deployment'], r['stretch'][:8]))} days\n  callers that would go up or down if they did as hunting whales whose delay is within a fifth of theirs: {sum(moves[abs(np.log(ms / delay(r))) < np.log(1.2)].mean() for r in X):.1f} of {len(X)}\n  callers by the second program: {dict(Counter(r['way'] for r in Z.values()))}")
        for k in ("fast", "slower"): print(f"  {k} callers: {dict(Counter(r['way'] for r in X if r['kind'] == k))}")
    print("\nbeyond doubt (sure.py): the best line scores 6 or more and 2 more than the best one of the other kind, moving or level"); W = {r["name"]: r["way"] for r in q.rows("sure-callers.csv") if r["turned"] == "0"}; S = [dict(r, way=W[key(r)]) for r in q.calls() if W.get(key(r)) in q.KNOWN and eye.get(key(r), "call") == "call"]; B = [r for r in q.rows("sure-callers.csv") if r["turned"] == "1" and float(r["ms"]) >= 100]
    for low, high in ((21, 50), (50, 100), (100, 900)):
        X = [r for r in S if low <= delay(r) < high]; Y = [r for r in q.rows("sure-hunting.csv") if r["way"] in q.KNOWN and low <= float(r["ms"]) < high]; print(f"  {low} to {high} ms, callers: {share(X, lambda r: r['encounter'])} encounters\n  {low} to {high} ms, hunting whales: {share(Y, lambda r: (r['deployment'], r['name'][:8]))} days")
    T = {r["name"]: max(float(r["move"]), float(r["level"])) for r in q.rows("sure-callers.csv") if r["turned"] == "0" and r["move"]}; n = Counter(r["way"] for r in S if delay(r) >= 100 and T[key(r)] >= 8); print(f"  callers at 100 ms or more whose line scores 8 or more: {n['up']} up, {n['down']} down, {n['level']} level")
    print(f"  with time turned round, where no echo can be: {len(B)} calls with an echo at 100 ms or more, {sum(r['way'] in q.KNOWN for r in B)} of them with a way\n")
    E = {}
    for r in C:
        if delay(r) >= 100: E.setdefault(r["encounter"], []).append(r["way"])
    print("encounters with a caller at 100 ms or more:", len(E), "; in most of them the callers go", dict(Counter(Counter(c).most_common(1)[0][0] for c in E.values())))
    W = {(r["deployment"], r["stretch"], f"{float(r['middle']):.2f}"): r for r in H}; print("\ndo we hear whales that come up better? hunting whales: echo less straight click, dB, median (number); and how many have an echo as loud as the click, which is the easiest to hear")
    for low, high in ((21, 50), (50, 100), (100, 200), (200, 900)):
        o = {k: [float(r["echo_db"]) for r in q.rows("control-echo.csv") if (c := W.get((r["deployment"], r["stretch"], f"{float(r['middle']):.2f}"))) and c["way"] == k and low <= float(c["own_ms"]) < high] for k in q.KNOWN}; loud = {k: [int(r["loud"]) for r in H if r["way"] == k and low <= float(r["own_ms"]) < high] for k in q.KNOWN}
        print(f"  {low} to {high} ms: " + ", ".join(f"{k} {np.median(v):.1f} ({len(v)}), as loud {sum(loud[k])} of {len(loud[k])}" for k, v in o.items()))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with Pool(4) as p: R = [r for o in p.imap(loudness, [(f, DEPTH[x.name]) for x in sorted(pathlib.Path(sys.argv[1]).iterdir()) if x.is_dir() for f in sorted(x.glob("*.npz"))], chunksize=4) for r in o]
        with open(HERE / "control-echo.csv", "w", newline="") as f: O = csv.DictWriter(f, list(R[0]), lineterminator="\n"); O.writeheader(); O.writerows(R)
    main()
