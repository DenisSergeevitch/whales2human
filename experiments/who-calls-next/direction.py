#!/usr/bin/env python3
"""A third way to tell callers apart: the direction. Off Hawaii a ship towed a line of hydrophones in 2017, and T-1539 lists the calls with the time between the two ends of the line (../hawaii-codas.csv). One whale stays at one delay, two whales mostly have two.

    python3 direction.py            needs only the two tables of T-1539, here or in the folder above

The rules stood in the dated note of plan.md before we put a delay beside a pause. No vote: these are few encounters, and the calls were found by another program.
"""
import csv, pathlib, sys
import numpy as np
from collections import defaultdict

HERE = pathlib.Path(__file__).resolve().parent
UP = HERE if (HERE / "hawaii-codas.csv").exists() else HERE.parent       # the tables of T-1539
SHORT, LONG, LATER, SAME, MOST = (.6, 2.5), (2.5, 10.), (60., 300.), .3, 5.        # s, s, s, ms between the delays of two calls from one direction (T-2686), highest weight of an encounter


def tables(): return [list(csv.DictReader(open(UP / f"hawaii-codas{n}.csv"))) for n in ("", "-encounters")]


def pairs(R, E, ok, same=SAME):
    """Next calls and calls minutes apart: encounter, pause, from one direction or not. The next call is the next of the rows that are taken, and a pair counts if the angle of both can be used."""
    group = {r["encounter"]: r["field_encounter"] for r in E}; by = defaultdict(list); P, far = [], []
    for r in R:
        if ok(r): by[r["encounter"]].append(r)
    for e, v in by.items():
        v.sort(key=lambda r: float(r["start"])); a, b, d = (np.array([float(r[k]) for r in v]) for k in ("start", "end", "delay_ms")); use = np.array([not {"endfire", "turning"} & set(r["flags"].split()) for r in v])
        P += [(group[e], a[i + 1] - b[i], abs(d[i + 1] - d[i]) <= same) for i in range(len(v) - 1) if use[i] and use[i + 1]]
        for i in np.flatnonzero(use): far += [(group[e], abs(d[j] - d[i]) <= same) for j in np.flatnonzero(use & (a - b[i] >= LATER[0]) & (a - b[i] < LATER[1]))]
    return P, far


def count(name, P, far, drop=None):
    T = defaultdict(lambda: [[], []])
    for e, p, s in P:
        for k, (lo, hi) in enumerate((SHORT, LONG)):
            if lo <= p < hi and e != drop: T[e][k].append(s)
    both = {e: v for e, v in T.items() if v[0] and v[1]}; N = np.array([[len(v[0]), len(v[1])] for v in both.values()]); X = np.array([[np.mean(v[0]), np.mean(v[1])] for v in both.values()]); W = np.minimum(MOST, N.prod(1) / N.sum(1)); f = lambda k: (W[k][..., None] * X[k]).sum(-2) / W[k].sum(-1)[..., None]; x = f(np.arange(len(W))); D = f(np.random.default_rng(0).integers(0, len(W), (10000, len(W)))); lim = lambda v: "{:.0f} to {:.0f}".format(*(100 * np.percentile(v, (2.5, 97.5)))); s, l = ([q for v in T.values() for q in v[k]] for k in (0, 1)); m = [q for e, q in far if e != drop]
    print(f"{name}: {len(both)} encounters with both kinds of pairs, {N[:, 0].sum()} after .6 to 2.5 s and {N[:, 1].sum()} after 2.5 to 10 s\n   from the same direction {x[0]:.0%} ({lim(D[:, 0])}) after short pauses, {x[1]:.0%} ({lim(D[:, 1])}) after long ones, step {100 * (x[1] - x[0]):+.0f} points ({lim(D[:, 1] - D[:, 0])}). All pairs alike, whatever the encounter: {np.sum(s)} of {len(s)} ({np.mean(s):.0%}) and {np.sum(l)} of {len(l)} ({np.mean(l):.0%}). Calls 1 to 5 minutes apart: {np.mean(m):.0%} of {len(m)}"); return both


def rules(R):
    """Two ways to choose calls: likely ones, as the card of T-1539 asks, and clear ones, by loudness over the sound around and steady delay alone. `likely` looks at what comes from there before and after, clearness does not."""
    likely = lambda r: "double" not in r["flags"].split() and float(r["likely"] or 0) >= .5; q = lambda k, p: np.percentile([float(r[k]) for r in R if likely(r)], p); rules.db, rules.ms = q("sharp_db", 10), q("delay_sd_ms", 90)
    return likely, lambda r: "double" not in r["flags"].split() and float(r["sharp_db"] or 0) >= rules.db and float(r["delay_sd_ms"]) <= rules.ms


def late(R):
    """Rows that repeat a row of the 8 s before click by click at one lag, all clicks but one, within 3 ms: far whales come back from the sea floor after 1.5 s and more, from the same direction. T-1539 marks echoes up to 1.5 s."""
    by, o = defaultdict(list), set(); [by[r["encounter"]].append((float(r["start"]) + np.r_[0, np.cumsum([float(g) for g in r["gaps_ms"].split()])] / 1e3, r["start"])) for r in R]
    for e, v in by.items():
        v.sort(key=lambda x: x[0][0])
        for j, (b, name) in enumerate(v):
            for a, _ in v[:j]:
                x = b[None] - a[:, None]
                if b[0] - a[0] <= 8 and any((np.abs(x - q).min(1) <= .003).sum() >= max(4, min(len(a), len(b)) - 1) for q in x[x > .02]): o.add((e, name)); break
    return o


def main():
    R, E = tables(); likely, clear = rules(R); P, far = pairs(R, E, likely); both = count("Likely calls (the rule of the card of T-1539)", P, far); big = max(both, key=lambda e: len(both[e][0]) * len(both[e][1]) / (len(both[e][0]) + len(both[e][1]))); count(f"Without the biggest encounter, {big}", P, far, big)
    for e, (a, b) in sorted(both.items()): print(f"      {e}: {sum(a)} of {len(a)} and {sum(b)} of {len(b)}")
    P2, far2 = pairs(R, E, clear); count(f"Calls by their clearness alone ({rules.db:.0f} dB or more, delay steady to {rules.ms:.3f} ms)", P2, far2); count(f"The same without {big}", P2, far2, big)
    L = late(R); first = lambda ok: lambda r: ok(r) and (r["encounter"], r["start"]) not in L; print(f"{len(L)} of {len(R)} rows repeat an earlier one within 8 s, {sum(likely(r) for r in R if (r['encounter'], r['start']) in L)} of them likely calls and {sum(clear(r) for r in R if (r['encounter'], r['start']) in L)} clear ones. Without them:")
    count("Likely calls, no late copies", *pairs(R, E, first(likely))); count("Clear calls, no late copies", *pairs(R, E, first(clear)))
    for same in (.15, .6): count(f"Likely calls, one direction is up to {same} ms", *pairs(R, E, likely, same))
    print("By pause, likely calls, all pairs alike:"); [print(f"   {a:4.1f} to {b:4.1f} s: {sum(s for _, p, s in P if a <= p < b)} of {sum(a <= p < b for _, p, _ in P)}") for a, b in ((0, .6), (.6, 1.5), (1.5, 2.5), (2.5, 4), (4, 6), (6, 10), (10, 30))]


if __name__ == "__main__": main()
