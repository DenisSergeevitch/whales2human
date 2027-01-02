#!/usr/bin/env python3
"""Is it the call, or only the moment in the whales' own rhythm at which calls come? Counts without a vote, asked by @siriusfreak in the review of #4386, after the count.

    python3 phase_turn.py          works on the tables in new/, known/, pacific/ and nolook/, no sound

The phase that one microphone hears: the net way of the pieces in the 15 minutes before a moment (below zero: lines came up), and the number of pieces in the 6 minutes before it (few: whales went silent). The call is held against those other moments of its encounter
    strict    that came up at least as much and are at least as quiet
    alike     whose phase is nearest to that of the call (the three nearest, both numbers measured in their spread)
Then what single recorders and single encounters carry.
"""
import csv

import numpy as np
import turn as T

UP, QUIET = 900., 360.                           # s before the moment


def phase(r, m): P = r["pieces"]; t = P[:, 0]; return T.net(P[(t > m - UP) & (t <= m), 2]), int(((t > m - QUIET) & (t <= m)).sum())


def limits(d, unit=None):
    """Mean of the differences with 95% limits, encounters drawn again, or whole recorders"""
    d = np.array(d); g = np.random.default_rng(3)
    if unit is None: b = g.choice(d, (20000, len(d))).mean(1)
    else: u = [d[np.array(unit) == x] for x in sorted(set(unit))]; s, n = np.array([x.sum() for x in u]), np.array([len(x) for x in u]); k = g.integers(0, len(u), (20000, len(u))); b = s[k].sum(1) / n[k].sum(1)
    return f"{d.mean():+.3f} ({np.percentile(b, 2.5):+.3f} to {np.percentile(b, 97.5):+.3f})"


def held(name, A, pick):
    """The call against the moments that pick() leaves"""
    B = {c: (v, o[k], m[k]) for c, (v, o, m) in A.items() for k in [pick(c, m)] if k.any()}
    if not B: return print(f"  {name}: none")
    q = T.lots(B); print(f"  {name}: {len(B)} encounters, {np.mean([len(o) for _, o, _ in B.values()]):.1f} moments each, {q['seen']:+.3f} and {q['other']:+.3f}, difference {limits([v - o.mean() for v, o, _ in B.values()])}, chance {q['p']:.2g}")


def phases(folder):
    E = {r["encounter"]: r for r in T.read(folder)}; F = {}
    def f(c, m):
        if (c, m) not in F: F[c, m] = phase(E[c], m)
        return F[c, m]
    get = lambda c, m: np.array([f(c, x) for x in m], float); A, L = T.table(folder, "net"), T.table(folder, "leave"); H, X = np.array([f(c, 0.) for c in A], float), np.concatenate([get(c, m) for c, (_, _, m) in A.items()]); sd = X.std(0)
    print(f"\n{folder.upper()}: before the call net way {H[:, 0].mean():+.3f} and {H[:, 1].mean():.1f} pieces, before the other moments {X[:, 0].mean():+.3f} and {X[:, 1].mean():.1f}")
    up = lambda c, m: get(c, m)[:, 0] <= f(c, 0.)[0] + 1e-9; quiet = lambda c, m: get(c, m)[:, 1] <= f(c, 0.)[1]; strict = lambda c, m: up(c, m) & quiet(c, m)
    def clicks(c, m): n = lambda x: E[c]["clicks"][int((x + T.BEFORE - 120) // 30):int((x + T.BEFORE + 60) // 30)].sum(); a = n(0.); return np.array([a / 1.25 - 20 <= n(x) <= 1.25 * a + 20 for x in m])
    def alike(c, m): d = (((get(c, m) - f(c, 0.)) / sd) ** 2).sum(1); k = np.zeros(len(m), bool); k[np.argsort(d, kind="stable")[:3]] = True; return k
    def came(c, m): return (get(c, m)[:, 0] <= 0) & quiet(c, m)
    for what, D in (("net way 6 to 18 minutes later", A), ("whales that leave the surface 6 to 12 minutes later", L)):
        print(f" {what}")
        for name, pick in (("all other moments", lambda c, m: np.ones(len(m), bool)), ("as many clicks in the three minutes around", clicks), ("came up as much or more", up), ("as quiet or quieter", quiet), ("strict: both", strict), ("came up at all and as quiet or quieter", came), ("alike: the three nearest", alike)): held(name, D, pick)
    s = [get(c, m)[strict(c, m)] for c, (_, _, m) in A.items() if strict(c, m).any()]; h = np.array([f(c, 0.) for c, (_, _, m) in A.items() if strict(c, m).any()], float); s = np.array([x.mean(0) for x in s]); print(f" the strict moments go further than the call itself: net way before {s[:, 0].mean():+.3f} (the calls {h[:, 0].mean():+.3f}), pieces {s[:, 1].mean():.1f} ({h[:, 1].mean():.1f})")
    return A, L, E


def carried(A, L, E):
    dep = {c: E[c]["deployment"] for c in A}; D = sorted(set(dep.values())); C = T.table("new", "others"); print(f"\nWHAT CARRIES IT, new sound: {len(D)} recorders (deployments) with encounters")
    for d in D: print(f"  {d}: {sum(x == d for x in dep.values())} encounters, {sum(v for c, (v, _, _) in L.items() if dep[c] == d):.0f} leave, {sum(o.mean() for c, (_, o, _) in L.items() if dep[c] == d):.1f} expected")
    print(" whales that leave, without one recorder at a time")
    for d in D: q = T.lots({c: v for c, v in L.items() if dep[c] != d}); b = T.lots({c: v for c, v in L.items() if dep[c] != d}, lambda m: m < 0); print(f"  without {d}: {q['seen'] * q['n']:.0f} leave, {q['other'] * q['n']:.1f} expected, chance {q['p']:.3f}, against the moments before the call {b['p']:.3f}")
    print(" without the longest sinking line, without one recorder at a time: chance", " ".join(f"{d} {T.lots({c: v for c, v in C.items() if dep[c] != d})['p']:.3f}" for d in D))
    for name, S in (("net way", A), ("whales that leave", L)): d = [v - o.mean() for v, o, _ in S.values()]; print(f" {name}, call less other moments: {limits(d)}, whole recorders drawn {limits(d, [dep[c] for c in S])}")
    B = sorted(A, key=lambda c: A[c][1].mean() - A[c][0])[10:]; T.tell(" without the ten encounters that weigh most, net way", {c: A[c] for c in B})


def struck():
    """Nothing struck out by the eye (folder nolook): the encounters whose call the eye had taken, and those whose call it had struck out"""
    eye = {r["call"]: r["eye"] for r in csv.DictReader(open("looks.csv"))}; call = {r["encounter"]: r["call"] for r in T.read("nolook")}; print("\nNOTHING STRUCK OUT, by what the eye had said of the call")
    for what, S in (("net way", T.table("nolook", "net")), ("whales that leave", T.table("nolook", "leave"))):
        for word, name in (("call", "taken for a call"), ("not", "struck out")): T.tell(f"  {what}, {name}", {c: v for c, v in S.items() if eye[call[c]] == word})


if __name__ == "__main__": N = phases("new"); phases("known"); phases("pacific"); carried(*N); struck()
