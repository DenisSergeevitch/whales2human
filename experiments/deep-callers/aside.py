#!/usr/bin/env python3
"""What the page says beside the counts, none of it with a vote: how the calls lie on days, every count without its biggest encounter, level whales that call together, the Gulf beside the Pacific, and how sure so small a test can be.

    python3 aside.py GULF after.csv departures.csv        in the folder of work.py, after every_call.py. GULF is ../gulf-fast-start. Written after the counts
"""
import csv, pathlib, sys
from collections import Counter
import numpy as np
from scipy.stats import binom, fisher_exact, poisson
import depart as d, move as m, second as q
from after import QUARTER, forecast, value
from score import PLACES, delay, key

NEAR, SAME = 120., 12.                    # calls of one exchange: at most so many seconds and ms apart
DOMINICA, GULF = .91, .84
most = lambda n: max(x for x in range(n + 1) if m.limits(x, n)[1] < m.BAR)          # votes on the move that still give a no
share = lambda C: (sum(r["way"] in m.MOVES for r in C), len(C))
say = lambda k, n: f"{k} of {n} ({k / max(1, n):.0%})"


def spread(R):
    D = {(r["deployment"], key(r)[:8]) for r in R}; n = Counter(r["encounter"] for r in R); print(f"{len(R)} calls in {len(n)} encounters, on {len(D)} recorder days, {len({x for _, x in D})} dates. The five biggest encounters hold {sum(k for _, k in n.most_common(5))} of them")
    for x in sorted({r["deployment"] for r in R}): C = [r for r in R if r["deployment"] == x]; print(f"   {x}: {len(C)} calls, {sum(r['kind'] == 'fast' for r in C)} fast, {len({r['encounter'] for r in C})} encounters, {len({key(r)[:8] for r in C})} dates")


def without(name, C, f):
    """The same share with one encounter after the other left out."""
    n = Counter(r["encounter"] for r in C); big = n.most_common(1)[0]; day = min(key(r) for r in C if r["encounter"] == big[0])[:8]; T = {e: f([r for r in C if r["encounter"] != e]) for e in n}
    print(f"{name}: all {say(*f(C))}, without the biggest encounter ({day}, {big[1]} of them) {say(*T[big[0]])}. Leaving out one encounter after the other gives {min(k / x for k, x in T.values()):.0%} to {max(k / x for k, x in T.values()):.0%}")


def ways(C):
    G = {}
    for r in C: G.setdefault(r["encounter"], Counter())[r["way"]] += 1
    return ", ".join(f"{e}: " + " ".join(f"{n[w]} {w}" for w in q.KNOWN if n[w]) for e, n in sorted(G.items()))


def together(C):
    """Level callers with another one at nearly the same delay within two minutes."""
    L = sorted((r for r in C if r["way"] == "level"), key=lambda r: (r["deployment"], r["clock"])); G = []
    for r in L:
        if G and G[-1][-1]["deployment"] == r["deployment"] and r["clock"] - G[-1][-1]["clock"] <= NEAR and abs(delay(r) - delay(G[-1][-1])) <= SAME: G[-1].append(r)
        else: G.append([r])
    print(f"\nLevel callers: {len(L)}, {sum(len(g) for g in G if len(g) > 1)} of them in {sum(len(g) > 1 for g in G)} exchanges")
    for g in G: print(f"   {key(g[0])}: {len(g)} call{'s' * (len(g) > 1)} in {g[-1]['clock'] - g[0]['clock']:.0f} s, echo at {min(map(delay, g)):.0f} to {max(map(delay, g)):.0f} ms")


def gulf(path, R, eye, here):
    """One vote from each encounter in both seas. The Gulf gave the idea, so this is no test."""
    G = [r for r in csv.DictReader(open(pathlib.Path(path) / "sure-callers.csv")) if r["turned"] == "0" and float(r["ms"]) >= m.DEEP]; K = [r for r in G if r["way"] in q.KNOWN]; day = {}
    for r in K: day.setdefault((r["deployment"], r["name"][:8]), []).append(r["way"] in m.MOVES)
    print(f"\nGulf of Mexico: {len(G)} callers with an echo at 100 ms or more, the way of {len(K)} beyond doubt, in {len(day)} encounters. In {sum(all(x) for x in day.values())} of these all are on the move, in {sum(not any(x) for x in day.values())} none"); a, b = sum(all(x) for x in day.values()), len(day); V = m.votes(R, eye); k = sum(r["way"] in m.MOVES for r in V)
    print(f"votes on the move: Gulf {a} of {b}, Pacific {k} of {len(V)}; as different or more by chance p = {fisher_exact([[a, b - a], [k, len(V) - k]])[1]:.2g}"); N = [r for r in q.rows("sure-callers.csv") if r["turned"] == "0" and float(r["ms"]) >= m.DEEP]
    for x, C in (("Gulf", G), ("Pacific", N)): s = [max(float(r["move"]), float(r["level"])) for r in C]; print(f"   {x}: the best line behind a caller scores {np.median(s):.1f} in the middle, {say(sum(a >= 6 for a in s), len(s))} reach the 6 that the rule asks for")
    return k, len(V)


def surface(table, departures):
    by = {}
    for r in csv.DictReader(open(table)):
        if r["turned"] == "": by.setdefault(r["call"], []).append(r)
    E = [r for r in by.values() if value(r, "whole")[d.at(r)][0] == 1]; far = lambda r: (np.abs(value(r, "moment")) >= QUARTER) & (value(r, "whole") == 1); c = sum(value(r, "leave")[far(r)].sum() for r in E) / sum(forecast(r)[far(r)].sum() for r in E)
    Y, L = ({r[0]["call"]: float(f(r)[d.at(r)][0]) for r in E} for f in (lambda r: value(r, "leave"), lambda r: c * forecast(r))); print(f"\nWhales that leave the surface in the quarter hour after the call: {sum(Y.values()):.0f}, forecast {sum(L.values()):.1f}, in {sum(y > 0 for y in Y.values())} of {len(Y)} encounters"); T = {}
    for r in csv.DictReader(open(departures)): T.setdefault(r["call"], []).append(float(r["s_after_call"]) / 60)
    for k in sorted(Y):
        if Y[k]: print(f"   {k}: {Y[k]:.0f} where {L[k]:.2f} were forecast, " + ", ".join(f"{t:.1f}" for t in sorted(T[k]) if 0 < t <= 15) + " min after the call")
    big = max(Y, key=Y.get); y, l = sum(Y.values()) - Y[big], sum(L.values()) - L[big]; print(f"   without {big[:8]}: {y:.0f} where {l:.1f} were forecast, {y / l:.1f} times")
    n = next(n for n in range(1, 40) if poisson.sf(n - 1, sum(L.values())) <= d.LEVEL); print(f"   {n} whales would have been needed for p = {d.LEVEL} in c. If calls did what they seem to do in the Gulf, 2.06 times the forecast, that comes in {poisson.sf(n - 1, 2.06 * sum(L.values())):.0%} of tries")


def main(path, table, departures):
    R = q.calls(); eye, _ = q.words(); spread(R); C = [r for r in m.sure(R) if delay(r) >= m.DEEP and eye.get(key(r), "call") == "call"]; D = [r for r in m.fast_or_not(R) if eye.get(key(r)) == "call"]
    print("\nCount one, by encounter: " + ways(C)); without("Deep callers on the move", C, share); down = lambda k: lambda X: (sum(r["way"] == "down" for r in X if r["kind"] == k), sum(r["kind"] == k for r in X))
    H = [h for h in m.hunting() if h["ms"] >= m.DEEP]; n = Counter(h["day"] for h in H); big = n.most_common(1)[0]; print(f"Hunting whales on the move: all {say(sum(h['moves'] for h in H), len(H))} on {len(n)} days, without the biggest day ({big[1]} of them) {say(sum(h['moves'] for h in H if h['day'] != big[0]), len(H) - big[1])}")
    without("Fast callers that go down", D, down("fast")); without("Slower callers that go down", D, down("slower")); together(C); k, n = gulf(path, R, eye, C); surface(table, departures)
    print(f"\nIf {GULF:.0%} of deep callers were on the move here too, as in the Gulf, {k} or fewer of {n} votes would come in {binom.cdf(k, n, GULF):.2%} of tries. If two of three were, in {binom.cdf(k, n, 2 / 3):.0%}. With {n} votes the upper limit falls below two of three at {most(n)} or fewer. With 10 more votes and a share of 34%, like that of hunting whales, it would do so in {binom.cdf(most(n + 10), n + 10, .34):.0%} of tries")


if __name__ == "__main__": main(*sys.argv[1:])
