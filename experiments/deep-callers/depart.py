#!/usr/bin/env python3
"""Third count of plan.md: after a call, do more whales leave the surface than the sound before it foretells? On the table of after.py and the words of the blind look.

    KEEP=keep python3 depart.py sound calls.csv around.csv departures.csv     the second of every departure, for count three
    python3 depart.py after.csv surface departures.csv      surface: folder with key.csv (after.py pictures) and words.txt (number of the picture, number of lines)
"""
import csv, pathlib, sys
import numpy as np
from multiprocessing import Pool
import leaving as l
from after import BEFORE, LONG as HOURS, QUARTER, draw_lots, forecast, value
from score import DEPTH, key, load

DRAWS, LEVEL, SECOND, LEAST, LIMIT = 100000, .025, .05, 40, 1.5
WHEN = 360., 720.                                # s after the call: count three
at = lambda r: value(r, "moment") == 0


def one(a):
    """The call and the second of every whale that leaves the surface around it, as after.moments finds them."""
    r, clock = a; z = l.span(r["deployment"], clock, BEFORE, HOURS - BEFORE); A, N = l.table(z, HOURS); return r["call"], [x[0] * l.COLUMN - BEFORE for x in l.whales(A, N, DEPTH[r["deployment"]] - 10)]


def sound(calls, around, out):
    clock = {key(r): l.middle(r) for r in load(calls)}; J = [(r, clock[r["call"]]) for r in csv.DictReader(open(around))]
    with Pool(4) as p, open(out, "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(["call", "s_after_call"]); W.writerows((c, round(t)) for c, T in p.imap(one, J, chunksize=1) for t in T)


def when(path, E):
    """Whales that leave 6 to 12 minutes after the call against the same minutes after a moment drawn by lot from each encounter."""
    T = {}
    for r in csv.DictReader(open(path)): T.setdefault(r["call"], []).append(float(r["s_after_call"]))
    n = lambda r: np.array([sum(m + WHEN[0] < t <= m + WHEN[1] for t in T.get(r[0]["call"], [])) for m in value(r, "moment")], float); assert all((np.array([sum(m < t <= m + QUARTER for t in T.get(r[0]["call"], [])) for m in value(r, "moment")]) == value(r, "leave"))[value(r, "whole") == 1].all() for r in E), "the departures differ from the table"
    seen = float(sum(n(r)[at(r)][0] for r in E)); return [draw_lots("a. all moments", E, seen, n), draw_lots("b. only moments whose twelve minutes end before the call", E, seen, n, lambda s: s <= -WHEN[1])]


def look(folder, count):
    """Lines after the calls less lines after the other moments. The two pictures of an encounter are swapped by lot."""
    said = dict(line.split() for line in open(folder / "words.txt")); D = {}
    for r in csv.DictReader(open(folder / "key.csv")): D.setdefault(r["call"], {})[float(r["moment"]) == 0] = count(int(said[r["number"]]))
    d = np.array([x[True] - x[False] for x in D.values()]); x = (np.random.default_rng(1).choice([-1, 1], (DRAWS, len(d))) * d).sum(1); p = float((x >= d.sum()).mean())
    print(f"by eye: {sum(x[True] for x in D.values())} after the calls, {sum(x[False] for x in D.values())} after the other moments, p = {p:.2g}"); return p


def main(path, folder, departures=None):
    by = {}
    for r in csv.DictReader(open(path)):
        if r["turned"] == "": by.setdefault(r["call"], []).append(r)
    E = [r for r in by.values() if value(r, "whole")[at(r)][0] == 1]; far = lambda r: (np.abs(value(r, "moment")) >= QUARTER) & (value(r, "whole") == 1); g = np.random.default_rng(1)
    c = sum(value(r, "leave")[far(r)].sum() for r in E) / sum(forecast(r)[far(r)].sum() for r in E); Y, L = (np.array([f(r)[at(r)][0] for r in E]) for f in (lambda r: value(r, "leave"), lambda r: c * forecast(r)))
    print(f"{len(E)} encounters, the forecast is multiplied by {c:.2f}\n\nCOUNT ONE, all whales: {Y.sum():.0f} leave in the quarter hour after the call, forecast {L.sum():.1f}")
    less = lambda r: value(r, "leave") - c * forecast(r); p = [draw_lots("a. less the forecast, all moments", E, less_sum := float((Y - L).sum()), less), draw_lots("b. only moments whose quarter hour ends before the call", E, less_sum, less, lambda s: s <= -QUARTER), float((g.poisson(L.sum(), DRAWS) >= Y.sum()).mean())]
    print(f"c. whales that leave one by one, as often as foretold: p = {p[2]:.2g}"); p.append(look(folder, lambda n: n)); i = g.integers(0, len(E), (DRAWS, len(E))); ratio = Y[i].sum(1) / L[i].sum(1); low, high = np.percentile(ratio, [2.5, 97.5]); print(f"times the forecast: {Y.sum() / L.sum():.2f} (95% limits {low:.2f} to {high:.2f})")
    held = max(p[:3]) <= LEVEL and p[3] <= .05 and len(E) >= LEAST; print("VERDICT:", "held" if held else "not so here" if high < LIMIT and len(E) >= LEAST else "undecided")
    rest = lambda l: l - 1 + np.exp(-l); more = lambda r: np.maximum(0, value(r, "leave") - 1) - rest(c * forecast(r)); seen = np.maximum(0, Y - 1); s = float((seen - rest(L)).sum())
    print(f"\nCOUNT TWO, beyond the first{'' if held else ' (without a vote, because count one does not hold)'}: {seen.sum():.0f}, forecast {rest(L).sum():.1f}")
    q = [draw_lots("a. less the forecast, all moments", E, s, more), draw_lots("b. only moments whose quarter hour ends before the call", E, s, more, lambda s: s <= -QUARTER), float((np.maximum(0, g.poisson(L, (DRAWS, len(E))) - 1).sum(1) >= seen.sum()).mean())]; print(f"c. whales that leave one by one, as often as foretold: p = {q[2]:.2g}"); q.append(look(folder, lambda n: max(0, n - 1)))
    if held: print("VERDICT:", "more than one whale leaves, more often than foretold" if max(q) <= SECOND else "open whether more than one whale leaves")
    if departures:
        print(f"\nCOUNT THREE, whales that leave 6 to 12 minutes after the call{'' if held else ' (without a vote, because count one does not hold)'}"); w = when(departures, E)
        if held: print("VERDICT:", "held" if max(w) <= SECOND else "not held")


if __name__ == "__main__":
    if sys.argv[1] == "sound": sound(*sys.argv[2:])
    else: main(sys.argv[1], pathlib.Path(sys.argv[2]), *sys.argv[3:])
