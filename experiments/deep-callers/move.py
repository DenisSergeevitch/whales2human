#!/usr/bin/env python3
"""The counts of plan.md. Runs in the folder that work.py fills, on the tables whole.csv, whole-ways.csv, sure-callers.csv, sure-hunting.csv, whole-looks.csv and hearing.csv.

    python3 move.py draw KEEP FOLDER        pictures of the calls that need a look, in orders drawn by lot
    python3 move.py join FOLDER words.txt   writes the words into whole-looks.csv. Then draw again, until nothing is left
    python3 move.py                         both counts
"""
import sys
from collections import Counter
import numpy as np
from scipy.stats import beta
import second as q
from score import BAR, PLACES, delay, heard, key, limits, readable

DEEP, FIFTH, ENOUGH, FEWEST, TRIES = 100., np.log(1.2), 30, 8, 5
MOVES = ("up", "down")
every = q.deep                                                     # all calls with an echo and a way by rule E, for the second count


def by_lot(R, group, most=TRIES):
    """The first five by lot of each group."""
    G = {}
    for r in sorted(R, key=q.lot): G.setdefault(group(r), []).append(r)
    return [r for C in G.values() for r in C[:most]]


def fast_or_not(R): return by_lot(every(R), lambda r: (r["encounter"], r["kind"]))


def sure(R):
    """All calls whose way is known by rule G, for the first count."""
    W = {r["name"]: r["way"] for r in q.rows("sure-callers.csv") if r["turned"] == "0"}; return [dict(r, way=W[key(r)]) for r in R if r["new"] and W.get(key(r)) in q.KNOWN]


def deep(R): return by_lot([r for r in sure(R) if delay(r) >= DEEP], lambda r: r["encounter"])


def votes(R, eye):
    V = {}
    for r in deep(R):
        if eye.get(key(r)) == "call": V.setdefault(r["encounter"], r)
    return [V[e] for e in sorted(V)]


def hunting(): return [dict(ms=float(r["ms"]), moves=r["way"] in MOVES, place=PLACES[r["deployment"]]["place"], day=(r["deployment"], r["name"][:8]), way=r["way"]) for r in q.rows("sure-hunting.csv") if r["way"] in q.KNOWN]


def by_chance(V, H, draws=2000, each=50):
    """For each vote the share of hunting whales on the move at the same delay, and how often so many votes would be on the move by chance."""
    days = sorted({h["day"] for h in H}); at = {d: i for i, d in enumerate(days)}; D = np.array([at[h["day"]] for h in H]); M = np.array([h["moves"] for h in H], float); near = []
    for r in V:
        n = np.array([abs(np.log(h["ms"] / delay(r))) < FIFTH for h in H]); same = n & np.array([h["place"] == PLACES[r["deployment"]]["place"] for h in H]); near.append(same if same.sum() >= ENOUGH else n)
    N = np.array(near, float); g = np.random.default_rng(1); W = g.multinomial(len(days), np.ones(len(days)) / len(days), draws)[:, D]; S = ((W * M) @ N.T) / np.maximum(1, W @ N.T)
    seen = sum(r["way"] in MOVES for r in V); got = (g.random((draws, each, len(V))) < S[:, None]).sum(2); return N @ M / N.sum(1), (1 + (got >= seen).sum()) / (1 + draws * each)


def move(R, eye):
    C, H = [r for r in sure(R) if delay(r) >= DEEP], hunting(); V = votes(R, eye); L = deep(R); print(f"{len(C)} callers with an echo at {DEEP:.0f} ms or more and a known way, in {len({r['encounter'] for r in C})} encounters; looked at {len(L)}, struck out {sum(eye[key(r)] != 'call' for r in L)}; {len(V)} votes")
    if not V: return "undecided"
    S, p = by_chance(V, H); n = Counter(r["way"] for r in V); k = n["up"] + n["down"]; low, high = limits(k, len(V)); print(f"votes: {k} of {len(V)} on the move ({k / len(V):.0%}, {low:.0%} to {high:.0%}): {n['up']} up, {n['down']} down, {n['level']} level\nhunting whales at the same delay: {S.mean():.0%} on the move, so {S.sum():.1f} of {len(V)} would be; p = {p:.2g}")
    a, b = limits(n["up"], k); print(f"of those on the move {n['up']} of {k} come up ({a:.0%} to {b:.0%}): " + ("mostly up" if a > .5 else "mostly down" if b < .5 else "open which way"))
    return "undecided" if len(V) < FEWEST else "on the move here too" if p <= .025 and k >= BAR * len(V) - 1e-9 else "not so here" if high < BAR else "undecided"


def more(R, eye):
    print("\nWithout a vote, all callers but those struck out"); H = hunting(); B = [r for r in q.rows("sure-callers.csv") if r["turned"] == "1" and float(r["ms"]) >= DEEP]; print(f"   with time turned round, where no echo can be: {len(B)} calls with an echo at {DEEP:.0f} ms or more, {sum(r['way'] in q.KNOWN for r in B)} of them with a way by the same rule")
    for name, X in (("callers", [r["way"] for r in every(R) if delay(r) >= DEEP and eye.get(key(r), "call") == "call"]), ("hunting whales", [r["way"] for r in q.rows("control.csv") if r["way"] in q.KNOWN and float(r["own_ms"]) >= DEEP])): n = Counter(X); print(f"   by rule E alone, {DEEP:.0f} ms or more, {name}: {n['up'] + n['down']} of {len(X)} on the move, {n['up']} up, {n['down']} down, {n['level']} level")
    for low, high in ((21, 50), (50, 100), (100, 900)):
        X = [r for r in sure(R) if low <= delay(r) < high and eye.get(key(r), "call") == "call"]; Y = [h for h in H if low <= h["ms"] < high]
        for name, Z in (("callers", X), ("fast ones", [r for r in X if r["kind"] == "fast"]), ("slower ones", [r for r in X if r["kind"] == "slower"]), ("hunting whales", Y)): n = Counter(z["way"] for z in Z); print(f"   {low} to {high} ms, {name}: {n['up'] + n['down']} of {len(Z)} on the move, {n['up']} up, {n['down']} down, {n['level']} level" + (f", in {len({z['encounter'] for z in Z})} encounters" if name != "hunting whales" else ""))
    for x in sorted({PLACES[r["deployment"]]["place"] for r in R}): n = Counter(r["way"] for r in sure(R) if delay(r) >= DEEP and PLACES[r["deployment"]]["place"] == x and eye.get(key(r), "call") == "call"); print(f"   {x}, {DEEP:.0f} ms or more: {n['up']} up, {n['down']} down, {n['level']} level")


def main():
    R = q.calls(); eye, _ = q.words(); print("ARE DEEP CALLERS ON THE MOVE?"); print("  ", move(R, eye).upper()); more(R, eye); print("\nDOES A FAST CALL MARK THE WAY DOWN?"); q.deep = fast_or_not
    rows = q.rows; q.rows = lambda name: [dict(r, speed=r["speed"] or 0) if "speed" in r else r for r in rows(name)]; q.count()  # a call without any line has no speed, and second.py stops at it in a part without a vote


def also(R):
    """Ten calls by lot of every encounter with an echo at 90 ms or more, whatever its way: the second program may read a way there."""
    return by_lot([r for r in R if r["new"] and readable(r) and heard(r) and delay(r) >= .9 * DEEP], lambda r: r["encounter"], 2 * TRIES)


def draw(keep, folder):
    q.deep = lambda R: list({key(r): r for r in fast_or_not(R) + deep(R) + also(R)}.values()); q.draw(keep, folder)


if __name__ == "__main__": {"draw": draw, "join": q.join}.get(sys.argv[1] if sys.argv[1:] else "", lambda *a: main())(*sys.argv[2:])
