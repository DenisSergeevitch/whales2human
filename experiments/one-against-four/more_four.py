#!/usr/bin/env python3
"""Side counts after the count, without a vote: does a verdict hang on one place, and what is behind the waves?

    python3 more_four.py new known > more.txt
"""
import csv, gzip, sys
import numpy as np
import count_four as c


def taken_out(x, g, *others):
    """Ranks within a recorder, less what the ranks of the others explain"""
    y = c.within(x, g); A = np.column_stack([c.within(o, g) for o in others]) if others else None
    return y if A is None else y - A @ np.linalg.lstsq(A, y, rcond=None)[0]


def tied(x, y, g, others=(), lots=20000):
    """tie with the others taken out of both, and its chance: the days of y are shuffled within a recorder, with what the others explain"""
    a, b = taken_out(x, g, *others), taken_out(y, g, *others); r = a @ b / np.sqrt((a @ a) * (b @ b)); R = np.random.default_rng(2); K = [np.flatnonzero(g == q) for q in np.unique(g)]; n = 0
    for _ in range(lots):
        z = b.copy()
        for k in K: z[k] = R.permutation(b[k])
        n += a @ z / np.sqrt((a @ a) * (z @ z)) >= r - 1e-12
    return r, (1 + n) / (1 + lots)


def days(d):
    """-> recorder, tail, wind, height, period, noise of each day, as in the count. Noise: ../whale-minutes/recordings (T-2986)"""
    N = {}
    for q in {r["recorder"] for r in d.recordings}:
        for r in csv.DictReader(gzip.open(c.pathlib.Path(__file__).resolve().parent.parent / "whale-minutes" / "recordings" / f"{q}.csv.gz", "rt")): N[f"{q}_{r['recording']}"] = r["noise"]
    for k, w in d.weather.items(): w["noise"] = N[k]
    V = [c.sea(d, k) for k in ("wind", "height", "period", "noise")]; return np.array([v[0] for v in V[0]]), np.array([v[1] for v in V[0]]), *(np.array([q[2] for q in v]) for v in V)


def main(new, known):
    d, o = c.Tables(new), c.Tables(known); one = lambda r: 1; of = c.of
    print("ONE PLACE LEFT OUT (true lines and distance: Blake, Savannah, Wilmington only)")
    for p in ("BLE", "SAV", "WIL", "VAC", "HAT", "JAX", "CHB"):
        k = lambda R: [r for r in R if c.place(r) != p]; H = c.share(k(c.halves(d, "2")), of("turned"), of("lines")); T = c.share([r for r in k(c.true_lines(d)) if c.place(r) in c.ASKED], of("yes"), one); Q = k(d.cleaned); L = c.share(Q, of("lines_new"), of("lines")); S = c.share(Q, of("straight_new"), of("straight")); F = c.share(Q, of("faint_in_stay"), of("faint_in")); W = c.far([r for r in k(c.distances(d)) if c.place(r) in c.ASKED], 2000)
        print(f"without {p}: false {100 * H[0]:.1f} (to {100 * H[2]:.1f}); true {100 * T[0]:.1f} (from {100 * T[1]:.1f}); lines gone {100 * L[0]:.1f} (from {100 * L[1]:.1f}); straight lost {100 * S[0]:.2f} (to {100 * S[2]:.2f}); faint strangers {100 * F[0]:.1f}; distance {W[0]:+.2f} (from {W[1]:+.2f}), {W[3]:.2f}")
    print("\nECHOES OFF THE LIST, version 3, by how many whales the four microphones know at once (most of the recording's minutes)"); n = {}
    for r in d.minutes: n.setdefault(c.rec(r), []).append(int(r["whales"]))
    for lo, hi in ((1, 1), (2, 3), (4, 99)):
        V = [r for r in d.cleaned if c.rec(r) in n and lo <= round(float(np.median(n[c.rec(r)]))) <= hi]; print(f"{lo} to {hi} whales:", c.say(c.share(V, of("echoes_new"), of("echoes"))), "| on a line that was found:", c.say(c.share(V, of("echoes_on_new"), of("echoes_on"))))
    print("\nWHALE-MINUTES FOUND, by the delay of the echo and by how many clicks of the whale had an echo within 30 s on each side"); M = [r for r in d.minutes if float(r["ms"]) >= 26]
    for lo, hi in ((26, 50), (50, 100), (100, 200), (200, 900)): print(f"{lo} to {hi} ms:", c.say(c.share([r for r in M if lo <= float(r["ms"]) < hi], of("found_twice"), one)))
    for lo, hi in ((8, 15), (15, 30), (30, 60), (60, 999)): print(f"{lo} to {hi - 1} clicks:", c.say(c.share([r for r in M if lo <= int(r["pairs"]) < hi], of("found_twice"), one)))
    print("less than 26 ms, not counted:", len(d.minutes) - len(M), "minutes")
    print("\nWAVES")
    A = [days(x) for x in (d, o)]; A.append(tuple(np.concatenate(v) for v in zip(*A)))
    for name, (g, t, wind, height, period, noise) in zip(("new", "known", "both seasons"), A):
        print(f"{name}, {len(g)} days:"); say = lambda s, q: print(f"  {s}: {q[0]:+.2f}, chance {q[1]:.4f}")
        say("height", tied(t, height, g)); say("wind", tied(t, wind, g)); say("period of the waves", tied(t, period, g)); say("noise", tied(t, noise, g)); say("height, wind taken out", tied(t, height, g, [wind])); say("wind, height taken out", tied(t, wind, g, [height])); say("wind, noise taken out", tied(t, wind, g, [noise])); say("height, noise taken out", tied(t, height, g, [noise])); say("wind and height with each other", tied(wind, height, g)); print(f"  height in the middle {np.median(height):.1f} m, a tenth of the days under {np.quantile(height, .1):.1f}, over {np.quantile(height, .9):.1f}")
        for p in ("BLE", "SAV"): k = np.array([x.startswith(p) for x in g]); print(f"  {p}: {k.sum()} days, height {tied(t[k], height[k], g[k], lots=2000)[0]:+.2f}, wind {tied(t[k], wind[k], g[k], lots=2000)[0]:+.2f}")


if __name__ == "__main__": main(*sys.argv[1:])
