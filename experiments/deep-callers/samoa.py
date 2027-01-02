#!/usr/bin/env python3
"""The counts of plan-samoa.md, round two, American Samoa alone. Runs in the folder that work.py fills, on the tables of samoa/.

    python3 samoa.py draw KEEP FOLDER        pictures of the calls that need a look, in an order drawn by lot
    python3 samoa.py join FOLDER words.txt   writes the words into whole-looks.csv. Then draw again, until nothing is left
    python3 samoa.py                         both counts
"""
import datetime, sys
from collections import Counter
import numpy as np
from scipy.stats import beta
import move as m, second as q
from score import BAR, key, readable

WRONG, FEWEST, TWO, DRAWS = .0125, 12, 2, 10000                   # chance of a wrong word on one side; votes needed; calls of each kind from an encounter; drawings of encounters
week = lambda r: datetime.datetime.fromtimestamp(r["clock"], datetime.timezone.utc).strftime("%G-%V")
month = lambda r: datetime.datetime.fromtimestamp(r["clock"], datetime.timezone.utc).strftime("%Y-%m")


def limits(k, n, a=WRONG): return beta.ppf(a, k, n - k + 1) if k else 0., beta.ppf(1 - a, k + 1, n - k) if k < n else 1.
def two(R): return m.by_lot(m.every(R), lambda r: (r["encounter"], r["kind"]), TWO)


def next_ones(R, eye):
    """Of each encounter the first call by lot for count one that the eye has not struck out."""
    G = {}
    for r in m.deep(R): G.setdefault(r["encounter"], []).append(r)
    return [r for C in G.values() for r in [next((r for r in C if eye.get(key(r)) != "not"), None)] if r]


def beside(R, n): return sorted((r for r in R if readable(r) and r["way"] == "no echo"), key=q.lot)[:int(np.ceil(n / 4))]


def draw(keep, folder):
    R = q.calls(); eye, _ = q.words(); A = {key(r): r for r in next_ones(R, eye) + two(R)}; B = beside(R, len(A)) if not eye else []; q.deep, q.beside, q.ballots = lambda R: list(A.values()), lambda R: B, lambda R: {}; q.draw(keep, folder)


def one(V, H, name):
    if not V: print(f"{name}: no vote"); return 1., 0, 0
    S, p = m.by_chance(V, H); n = Counter(r["way"] for r in V); k = n["up"] + n["down"]; a, b = limits(k, len(V)); print(f"{name}: {k} of {len(V)} on the move ({k / len(V):.0%}, {a:.0%} to {b:.0%}), {n['up']} up, {n['down']} down, {n['level']} level; hunting whales at the same delay {S.mean():.0%}, so {S.sum():.1f} would be; p = {p:.2g}"); return p, k, len(V)


def shares(C, name):
    E = sorted({r["encounter"] for r in C}); T = np.zeros((max(1, len(E)), 4)); N = {x: Counter(r["way"] for r in C if r["kind"] == x) for x in q.KINDS}
    for r in C: i, k = E.index(r["encounter"]), 2 * q.KINDS.index(r["kind"]); T[i, k] += r["way"] == "down"; T[i, k + 1] += 1
    D = T[np.random.default_rng(1).integers(0, len(T), (DRAWS, len(T)))].sum(1); c = (1.25, 2.5, 5, 95, 97.5, 98.75)
    with np.errstate(all="ignore"): a, b = D[:, 0] / D[:, 1], D[:, 2] / D[:, 3]; a, b, d = (np.nanpercentile(x, c) for x in (a, b, a - b))
    print(name)
    for x, y, j in zip(q.KINDS, (a, b), (1, 3)): n = sum(N[x].values()); print(f"   {x}: {N[x]['down']} of {n} go down ({N[x]['down'] / max(1, n):.0%}, {y[0]:.0%} to {y[5]:.0%}), {N[x]['level']} level, {N[x]['up']} up, in {int((T[:, j] > 0).sum())} encounters")
    share = N["fast"]["down"] / max(1, sum(N["fast"].values())); print(f"   difference, fast less slower: {share - N['slower']['down'] / max(1, sum(N['slower'].values())):+.0%} (90% limits {d[2]:+.0%} to {d[3]:+.0%})")
    return "a tie" if share >= BAR and d[1] > 0 else "no tie" if (T[:, 1] > 0).sum() >= 10 and a[5] < BAR and not d[2] > 0 else "open"


def count():
    R = q.calls(); eye, _ = q.words(); H = m.hunting(); sure = [r for r in m.sure(R) if m.delay(r) >= m.DEEP]; V = m.votes(R, eye); C = two(R); said = lambda X: f"{sum(eye[key(r)] == 'not' for r in X if key(r) in eye)} of {sum(key(r) in eye for r in X)}"
    print(f"{len(R)} calls, {sum(map(readable, R))} readable, in {len({r['encounter'] for r in R})} encounters; {len(sure)} with an echo at {m.DEEP:.0f} ms or more and a known way, in {len({r['encounter'] for r in sure})} encounters")
    print(f"struck out by the eye: {said(sure)} deep callers, {said(C)} calls of count two ({said([r for r in C if r['kind'] == 'fast'])} fast, {said([r for r in C if r['kind'] == 'slower'])} slower), {said([r for r in R if r['way'] == 'no echo'])} without an echo\n\nCOUNT ONE, ARE DEEP CALLERS ON THE MOVE?")
    p, k, n = one(V, H, "votes"); high = limits(k, n)[1] if n else 1.
    print("  ", ("UNDECIDED, TOO FEW VOTES" if n < FEWEST else "ON THE MOVE THERE" if p <= WRONG and k >= BAR * n - 1e-9 else "MORE OFTEN THAN OTHER WHALES, BUT NOT MOST OF THEM" if p <= WRONG and high < BAR else "NOT SO THERE" if p > WRONG and high < BAR else "UNDECIDED") + ", if the second program agrees")
    print("\nCOUNT TWO, DOES A FAST CALL MARK THE WAY DOWN?"); good = [r for r in C if eye.get(key(r)) == "call"]; print("  ", shares(good, "callers with a readable echo and a known way, taken for a call by the eye").upper())
    print("\nWithout a vote"); W = {}
    for r in sorted(V, key=q.lot): W.setdefault(week(r), r)
    one(list(W.values()), H, "one vote a week"); X = [r for r in sure if eye.get(key(r)) == "call"]; one(X, H, "all deep callers that the eye took for a call")
    for x in sorted({month(r) for r in V}): n = Counter(r["way"] for r in V if month(r) == x); print(f"   votes of {x}: {n['up']} up, {n['down']} down, {n['level']} level")
    if good: big = Counter(r["encounter"] for r in good).most_common(1)[0][0]; shares([r for r in good if r["encounter"] != big], "count two without the encounter that has the most calls in it")
    shares([r for r in C if eye.get(key(r)) == "call" and m.delay(r) >= m.DEEP], f"count two, echoes at {m.DEEP:.0f} ms or more only"); m.more(R, eye)


if __name__ == "__main__": {"draw": draw, "join": q.join}.get(sys.argv[1] if sys.argv[1:] else "", lambda *a: count())(*sys.argv[2:])
