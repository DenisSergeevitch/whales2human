#!/usr/bin/env python3
"""Why can the sign of so many copies not be read? Is one sound there, or more than one on top of each other?

    python3 one_or_two.py shape.pkl CLICKS ways.pkl [...]             Gulf only
    python3 one_or_two.py table second_pulse.csv steps.csv shape*.pkl > one_or_two.txt

A single copy has the shape of the click itself. So in every minute of every step the mean click around the return, .25 ms to each side, is compared with one copy of the click: the share of its energy that the best single copy explains.
The same is done for copies laid into the sound by hand, 14 to 19 ms after the clicks (laid_in.py), where only one sound is. They tell what noise does to this number.
"""
import csv, pathlib, pickle, sys
import numpy as np
from first_return import GOOD, STEPS, course, first, share, shifted, tone
from pairs import VS, axis
from signs import lay
from way import ZERO, smooth
from whales import F0, chains, minutes

HALF = .25


def one(c, u, v, p, rate):
    """Share of the energy within .25 ms of p that one copy of the click explains, any height, any turn, .06 ms earlier or later."""
    n = int(HALF * rate / 1e3); w = int(.45 * rate / 1e3); o = np.concatenate([np.conj(c[:, w:0:-1]), c[:, :w + 1]], 1).mean(0); j = int(round(p * rate / 1e3)); m = shifted(c, u, v, np.arange(j - n, j + n + 1), rate).mean(0); best = 0.
    for s in range(-int(.06 * rate / 1e3), int(.06 * rate / 1e3) + 1):
        k = o[w - n - s:w + n + 1 - s]; best = max(best, abs(np.vdot(k, m)) ** 2 / ((np.abs(k) ** 2).sum() * (np.abs(m) ** 2).sum()))
    return best


if __name__ == "__main__":
    if sys.argv[1] == "table":
        f = lambda v: float(v) if v not in ("", "nan") else np.nan; V = {(r["recording"], r["whale"], r["delay_ms"]): r["verdict"] for r in csv.DictReader(open(sys.argv[2]))}; S = {(r["recording"], int(r["whale"]), float(r["delay_ms"])): r for r in csv.DictReader(open(sys.argv[3]))}; A, B = [], []
        for x in sys.argv[4:]: a, b = pickle.load(open(x, "rb")); A += a; B += b
        G = {}
        for k, e in A:
            r = S[k]
            if f(r["turned"]) != f(r["turned"]) or not e: continue
            G.setdefault("may be the whale" if V[r["recording"], r["whale"], r["delay_ms"]] != "sea floor" else "too few minutes" if f(r["clear"]) < 3 else "sign sure" if abs(f(r["up"])) >= .6 else "sign in between", []).append((np.median(e), f(r["angle"])))
        print("share of the energy around the return that one copy of the click explains, median of the minutes\n\n                          samples   quarter   middle   quarter   under .8")
        for name, Q in [("laid in by hand, height " + str(h), [(b[1], 0) for b in B if b[0] == h]) for h in (.06, .12, .2)] + [(g, G[g]) for g in ("sign sure", "sign in between", "too few minutes", "may be the whale")]: q = np.array([x[0] for x in Q]); print(f"{name:26s}{len(q):6d}" + "".join(f"{v:10.2f}" for v in np.quantile(q, [.25, .5, .75])) + f"{(q < .8).mean():10.0%}")
        a, b = np.array([x[0] for x in G["sign sure"]]), np.array([x[0] for x in G["sign in between"]]); d = np.median(a) - np.median(b); z = np.concatenate([a, b]); g = np.random.default_rng(1); n = 0
        for _ in range(100000): g.shuffle(z); n += np.median(z[:len(a)]) - np.median(z[len(a):]) >= d
        print(f"\nsign sure less sign in between: {d:.2f}, p by lot {(n + 1) / 100001:.5f}"); sys.exit()
    folder = pathlib.Path(sys.argv[2]); W = [w for f in sys.argv[3:] for w in pickle.load(open(f, "rb")) if w["score"] >= GOOD and w["tries"] < 3]; A, B = [], []; rng = np.random.default_rng(1)
    for f in sorted({w["file"] for w in W}):
        M, rate = minutes(folder / (f + ".npz"))
        for w in W:
            if w["file"] != f: continue
            D = axis(w["rate"])[2]; w["still"] = np.maximum(np.quantile(np.array([smooth(m["E"][ZERO]) for m in w["M"]]), .4, 0), 0); seen = np.nonzero(w["each"] > 0)[0]
            for a, b in zip(STEPS[:-1], STEPS[1:]):
                k = [i for i in seen if a <= w["D"][i] < b]
                if len(k) < 3: continue
                s = first(*course(w, k, D)); at = w["D"][k] * np.exp(s); q = np.array([share(w, i, d, D) for i, d in zip(k, at)]); E = []
                if s < 0 and q[:, 0].mean() < 3 * np.sqrt((q[:, 1] ** 2).mean() / len(k)): at = w["D"][k]                    # as in first_return.py
                for i, d in zip(k, at):
                    m = M[w["M"][i]["index"]]; c = m["c"]; z, p, v = tone(c, m["u"], VS[w["v"][i]], d, rate); g = np.sqrt((np.abs(c[:, int((p - .3) * rate / 1e3):int((p + .3) * rate / 1e3)]) ** 2).mean() / len(c))
                    if abs(z) > 2.5 * g: E.append(one(c, m["u"], v, p, rate))
                A.append(((f, w["whale"], float(f"{np.median(at):.4g}")), E))
        C = [c for c in chains(M) if len(c) >= 3]; rng.shuffle(C)
        for c in C[:1]:
            for h in (.06, .12, .2):
                E = []; at = rng.uniform(15.2, 17.8); v = rng.uniform(.03, .3) * rng.choice([-1, 1])
                for j in c[:4]:
                    x = M[j]; y = lay(x, x["c"], rate, h, (at, v), 1, rng); z, p, q = tone(y, x["u"], VS[np.argmin(np.abs(VS - v))], at, rate); g = np.sqrt((np.abs(y[:, int((p - .3) * rate / 1e3):int((p + .3) * rate / 1e3)]) ** 2).mean() / len(y))
                    if abs(z) > 2.5 * g: E.append(one(y, x["u"], q, p, rate))
                if E: B.append((h, float(np.median(E))))
    pickle.dump((A, B), open(sys.argv[1], "wb"))
