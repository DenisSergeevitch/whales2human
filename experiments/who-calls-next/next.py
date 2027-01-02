#!/usr/bin/env python3
"""Who calls next: the counts of plan.md from a table of calls, a table of their voices and a table of whales that click alone. No sound is needed.

    python3 next.py calls.csv voices.csv alone.csv [looks.csv]      looks.csv, the words of the blind look: recorders with more than a third of "not" have no vote.
                                                                    Then the count without the calls that were struck out, and the one with all recorders

Several tables of a kind are given with commas between them: gulf-voices-1.csv,gulf-voices-2.csv
"""
import csv, sys
import numpy as np
import voice
from alone import CLASSES
from who import what

APART, CAP, DRAWS, SOON = 6 * 3600., 5., 10000, .5       # s between encounters; most weight of one encounter; drawings; s between starts of a call and its echo
SHORT, LONG, LATER = (.6, 2.5), (2.5, 10.), (60., 300.)  # s of silence
HALF, FEW = .18, 12                                      # half of the step off Dominica; encounters with both kinds of pairs that are needed
PAUSES = ((.6, 1.5), (1.5, 2.5), (2.5, 4.), (4., 6.), (6., 10.), (10., 30.))


class Calls:
    """Calls in order of time, without echoes, with encounters and all pairs up to five minutes apart."""
    def __init__(s, calls, voices, words=None, without=()):
        V = {(r["deployment"], r["file"], r["start"]): r for r in tables(voices)}; R = []
        for r in tables(calls):
            if r["deployment"] in without: continue
            v = V.get((r["deployment"], r["file"], r["start"])); t = float(r["clock"]) + np.r_[0, np.cumsum([float(g) for g in r["gaps"].split()])] / 1e3
            if v: R.append(dict(d=r["deployment"], t=t, s=float(r["level"]), name=f"{r['file']}@{float(r['start']):.4f}", odd=v["odd"], even=v["even"]))
        R.sort(key=lambda r: (r["d"], r["t"][0])); out = set()
        for i, a in enumerate(R):
            for j in range(i + 1, len(R)):
                b = R[j]
                if b["d"] != a["d"] or b["t"][0] - a["t"][0] >= SOON: break
                k, _, lag = what(a, b)
                if k == "copy": out.add(j if lag > 0 else i)
        s.echoes = len(out); s.R = R = [r for i, r in enumerate(R) if i not in out and (words is None or words.get(r["name"]) != "not")]; n = len(R)
        s.O, s.E = voice.read([r["odd"] for r in R]), voice.read([r["even"] for r in R]); s.half = np.maximum((s.O * s.E).sum(1), 0)
        s.start, z, s.where = np.array([r["t"][0] for r in R]), np.array([r["t"][-1] for r in R]), np.array([r["d"] for r in R]); s.at = np.cumsum(np.r_[0, (s.where[1:] != s.where[:-1]) | (np.diff(s.start) >= APART)]); s.n = s.at.max() + 1; I, J, q, b = [], [], [], []
        for i in range(n):
            for j in range(i + 1, n):
                if s.at[j] != s.at[i] or s.start[j] - z[i] >= LATER[1]: break
                I.append(i); J.append(j); q.append(s.start[j] - z[i]); b.append(j - i - 1)
        s.i, s.j, s.quiet, s.between = map(np.array, (I, J, q, b)); s.of = s.at[s.i]; s.like = voice.alike(s.O, s.E, s.i, s.j); s.top = np.sqrt(s.half[s.i] * s.half[s.j]); s.next = s.between == 0

    def near(s, span): return (s.quiet >= span[0]) & (s.quiet < span[1])

    def far(s):
        """Calls of one recorder on different days: likeness over halves."""
        i, j = s.days(); return voice.alike(s.O, s.E, i, j).sum() / np.sqrt(s.half[i] * s.half[j]).sum()

    def days(s): g = np.random.default_rng(1); i, j = g.integers(0, len(s.R), (2, 200000)); k = (s.where[i] == s.where[j]) & (np.abs(s.start[i] - s.start[j]) > 86400); return i[k], j[k]

    def finds(s, i, j):
        """How often one half of a call is more like its other half than like a half of the other call: all four ways."""
        o, e = (s.O[i] * s.E[i]).sum(1), (s.O[j] * s.E[j]).sum(1); a, b = (s.O[i] * s.E[j]).sum(1), (s.E[i] * s.O[j]).sum(1); return np.mean([o > a, o > b, e > a, e > b])


class Alone:
    """How much of its likeness one whale keeps over a silence: each run of clicks weighs the same in each class."""
    def __init__(s, path, places=None):
        R = [r for r in tables(path) if places is None or r["deployment"] in places]; f = lambda k: np.array([[float(r[f"{k}_{x:g}_{y:g}"]) for x, y in CLASSES] for r in R]); n = f("pairs"); s.a, s.h = np.where(n > 0, f("alike") / np.maximum(n, 1), 0), np.where(n > 0, f("halves") / np.maximum(n, 1), 0); s.n = len(R); s.runs = (n > 0).sum(0)

    def keeps(s, draw=None):
        a, h = (s.a.sum(0), s.h.sum(0)) if draw is None else (s.a[draw].sum(0), s.h[draw].sum(0)); return a / np.maximum(h, 1e-9)


def tables(names): return [r for n in names.split(",") for r in csv.DictReader(open(n))]
def limits(v, p=(2.5, 97.5)): return tuple(np.percentile(v, p))


def step(C, A, draws=DRAWS, only=None):
    """Share of the same whale after short and after long pauses and the step between them, for drawings of whole encounters. Row 0 is the count itself."""
    g = np.random.default_rng(0); one = C.next if only is None else C.next & only; k = {n: one & C.near(p) for n, p in (("short", SHORT), ("long", LONG))}; k["later"] = C.near(LATER); m = {}
    for n, q in k.items(): c = np.bincount(C.of[q], minlength=C.n); m[n] = c, np.bincount(C.of[q], C.like[q], C.n) / np.maximum(c, 1), np.bincount(C.of[q], C.top[q], C.n) / np.maximum(c, 1)
    a, b, l = (m[n][0] for n in ("short", "long", "later")); w = np.where((a > 0) & (b > 0), np.minimum(CAP, a * b / np.maximum(a + b, 1)), 0.); draw = np.vstack([np.arange(C.n), g.integers(0, C.n, (draws, C.n))]); W = w[draw]; r = {}
    for n in m: x = W * (l[draw] > 0) if n == "later" else W; r[n] = (x * m[n][1][draw]).sum(1) / np.maximum((x * m[n][2][draw]).sum(1), 1e-9)
    K = np.vstack([A.keeps()] + [A.keeps(g.integers(0, A.n, A.n)) for _ in range(200)])[np.r_[0, g.integers(1, 201, draws)]]; own = {}      # what one whale keeps, by the pauses of the pairs that count
    for n in ("short", "long"):
        q = k[n]; j = np.searchsorted([c[1] for c in CLASSES], C.quiet[q], "right"); v = w[C.of[q]] / np.maximum(m[n][0][C.of[q]], 1); p = np.bincount(j, v, len(CLASSES)); own[n] = (K * p).sum(1) / max(p.sum(), 1e-9)
    f = lambda n, top: (r[n] - r["later"]) / np.maximum(top - r["later"], .05); s, z, flat = f("short", own["short"]), f("long", own["long"]), f("long", own["short"])
    return dict(short=s, long=z, step=z - s, flat=flat - s, ratio=r, own=own, w=w, pairs=(int(a.sum()), int(b.sum())))


def verdict(r):
    if (r["w"] > 0).sum() < FEW: return "UNDECIDED, TOO FEW ENCOUNTERS"
    if limits(r["flat"][1:])[0] > 0: return "AS OFF DOMINICA, AFTER A LONG PAUSE MORE OFTEN THE SAME WHALE"
    return "NO STEP LIKE THE ONE OFF DOMINICA" if limits(r["step"][1:])[1] < HALF else "UNDECIDED"


def say(r):
    p = lambda v: f"{v[0]:.0%} ({limits(v[1:])[0]:.0%} to {limits(v[1:])[1]:.0%})"; q = lambda v: f"{100 * v[0]:+.0f} points ({100 * limits(v[1:])[0]:+.0f} to {100 * limits(v[1:])[1]:+.0f})"; R, o = r["ratio"], r["own"]
    return f"{(r['w'] > 0).sum()} encounters with both kinds of pairs, {r['pairs'][0]} next calls after {SHORT[0]} to {SHORT[1]} s, {r['pairs'][1]} after {LONG[0]} to {LONG[1]} s\n   likeness in parts of what two halves of one call have: {R['short'][0]:.2f} and {R['long'][0]:.2f}, one whale alone {o['short'][0]:.2f} and {o['long'][0]:.2f}, calls 1 to 5 minutes apart {R['later'][0]:.2f}\n   the same whale calls next after a short pause in {p(r['short'])}, after a long one in {p(r['long'])}\n   step {q(r['step'])}, if a whale stayed as like itself over a long pause as over a short one {q(r['flat'])}, off Dominica +36"


def table(C, A, out=print):
    """Without a vote: all next calls alike, by the pause."""
    g = np.random.default_rng(0); D = g.integers(0, C.n, (2000, C.n)); cell = lambda q: (np.bincount(C.of[q], C.like[q], C.n), np.bincount(C.of[q], C.top[q], C.n)); f = lambda c: (c[0].sum() / c[1].sum(), c[0][D].sum(1) / np.maximum(c[1][D].sum(1), 1e-9)); o, O = f(cell(C.near(LATER))); own = A.keeps(); far = C.far()
    once = C.next & (C.quiet < 0); out(f"\nWithout a vote, all pairs alike. Of what two halves have: other days {far:.2f}, 1 to 5 minutes apart {o:.2f}, two calls at once {C.like[once].sum() / max(C.top[once].sum(), 1e-9):.2f} ({once.sum()} pairs)\nOne half of a call finds its other half against a call at the same time in {C.finds(C.i[once], C.j[once]) if once.any() else 0:.0%}, one 1 to 5 minutes apart in {C.finds(C.i[C.near(LATER)], C.j[C.near(LATER)]):.0%}, one of another day in {C.finds(*C.days()):.0%}\n   pause, s   pairs encounters  alike  one whale alone  the same whale")
    for j, p in enumerate(PAUSES):
        q = C.next & C.near(p)
        if q.sum() > 9: x, X = f(cell(q)); y = (X - O) / (own[j] - O); out(f"   {p[0]:4} to {p[1]:3g} {q.sum():6} {len(set(C.of[q])):6}      {x:.2f}   {own[j]:.2f}             {(x - o) / (own[j] - o):.0%} ({limits(y)[0]:.0%} to {limits(y)[1]:.0%})")


def no_vote(L):
    """Recorders where the eye took more than a third of the calls for something else."""
    n = {}
    for r in L: n.setdefault(r["deployment"], []).append(r["eye"] == "not")
    return {d for d, v in n.items() if sum(v) > len(v) / 3}


def voters(L): return {r["deployment"] for r in L} - no_vote(L)


def main(calls, voices, alone, looks=None):
    L = tables(looks) if looks else []; words = {r["call"]: r["eye"] for r in L}; out = no_vote(L); C = Calls(calls, voices, None, out); A = Alone(alone, voters(L) if L else None); r = step(C, A)
    if L: print("No vote, because the eye took more than a third of their calls for something else:", ", ".join(sorted(out)) or "none", "\n")
    print(f"{len(C.R)} calls in {C.n} encounters, {C.echoes} echoes left out, {A.n} runs of a whale that clicks alone\n\n{say(r)}\n   {verdict(r)}")
    big = np.argsort(-r["w"] * 1e6 - np.bincount(C.of[C.next & C.near((.6, 10.))], minlength=C.n))[0]; short = lambda q: f"step {100 * q['step'][0]:+.0f} points ({100 * limits(q['step'][1:])[0]:+.0f} to {100 * limits(q['step'][1:])[1]:+.0f}), flat reading {100 * q['flat'][0]:+.0f} ({100 * limits(q['flat'][1:])[0]:+.0f} to {100 * limits(q['flat'][1:])[1]:+.0f})"
    print(f"\nWithout the biggest encounter: {short(step(C, A, 2000, C.of != big))}"); table(C, A)
    if not L: return
    one = np.array([(C.of == e) & C.near(LATER) for e in range(C.n)]); alone_there = np.array([C.like[k].sum() > .5 * C.top[k].sum() if k.any() else False for k in one]); print(f"\nWithout the {alone_there.sum()} encounters whose calls 1 to 5 minutes apart have more than half of the likeness of two halves (perhaps one whale): {short(step(C, A, 2000, ~alone_there[C.of]))}")
    X = Calls(calls, voices, words, out); print(f"\nWithout the calls that the eye struck out ({sum(v == 'not' for v in words.values())} of {len(words)} looked at): {(q := step(X, A))['pairs']} pairs, {short(q)}, {verdict(q).lower()}")
    X = Calls(calls, voices); print(f"With all recorders and all calls: {(q := step(X, A))['pairs']} pairs, {short(q)}, {verdict(q).lower()}")


if __name__ == "__main__": main(*sys.argv[1:])
