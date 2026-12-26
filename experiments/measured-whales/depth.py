#!/usr/bin/env python3
"""Written after the count. One depth at two microphones, the errors of all whales, and what would have made the ear better.

    python3 depth.py > depth.txt          reads the tables of count.py and after.py (and those of the practice); writes depth.csv

**How deep is the whale?** Arrival times at microphones that all stand on the ground hardly tell it. The surface echo does, if the distance over the ground is known: with h this distance, u the depth of the microphone and z that
of the whale, the echo comes T = root(h^2 + (u + z)^2) / fast - root(h^2 + (u - z)^2) / 1495 later than the click. We solve this for z at each line of the ear. h comes from arrival times alone, by the ways of after.py (practice: by
the judge of the plan). Of several ways of one whale we take the one with most agreement that covers the moment, 45 s more on either side. *fast* is the mean speed of sound on the way over the surface, where the water is warm. It is the
one free number, the same for all whales and microphones. We take the one for which two microphones that hear the same whale within 20 s differ least in depth. The copy off the ground is not used.
**The ear with other numbers.** With s = c * copy / (2 * height), c = 1495 m/s, both() becomes: root of (r^2 + 4 u z) = fast * (T + r / c), z = u - r s. That is a square equation for r.
"""
import csv
import numpy as np
from scipy.optimize import brentq
import count as c

HERE, SLOW, TOGETHER, EDGE = c.HERE, c.SOUND, 20, 45.; mid = lambda v: float(np.median(v)); key = lambda r: (r["microphone"], r["whale"])


def deep(T, h, u, fast): f = lambda z: np.hypot(h, u + z) / fast - np.hypot(h, u - z) / SLOW - T / 1e3; return brentq(f, 0., u) if f(0.) < 0 < f(u) else np.nan


def ear(T, copy, u, fast=1500., height=4.5, slow=None):
    """distance and depth from the delays (ms) of both echoes; with fast = slow = 1500 it is both() of the plan"""
    slow = slow or (1500. if fast == 1500. else SLOW); s = np.clip(copy * slow / 2e3 / height, .02, 1.); k = fast / slow; a, b, e = k * k - 1, 2 * k * fast * T / 1e3 + 4 * u * s, (fast * T / 1e3) ** 2 - 4 * u * u
    r = -e / b if a < 1e-9 else (-b + np.sqrt(b * b - 4 * a * e)) / (2 * a); return r, u - r * s


def ways():
    W = []
    for a in c.table(HERE / "after.csv"):
        n = "" if a["way"] == "1" else "_2"; x, y, e, o = (float(a[k + n]) for k in ("x", "y", "east", "north")); W.append(dict(name=" ".join(key(a)), same=a["same"], lo=float(a["start"]) - EDGE, hi=float(a["end"]) + EDGE, good=float(a["agreement" + n]), at=float(a["at"]), x=x, y=y, east=e, north=o))
    return W


def place(w, s): return np.array([w["x"] + w["east"] * (s - w["at"]), w["y"] + w["north"] * (s - w["at"])])


def test():
    """every line of the ear on the test day with the distance over the ground by arrival times"""
    W, R = ways(), []; same = {w["name"]: w["same"] for w in W}
    for r in c.table(HERE / "minutes.csv"):
        s, m = float(r["s"]), r["microphone"]; k = same[" ".join(key(r))]; w = max((w for w in W if w["same"] == k and w["lo"] <= s <= w["hi"]), key=lambda w: w["good"]); R.append(dict(r, same=k, s=s, h=float(np.linalg.norm(place(w, s) - np.array(c.TEST[m][2:4]))), u=c.TEST[m][4]))
    return R


def practice():
    J = c.Judge(HERE / "practice", c.PRACTICE); R = []
    for r in c.table(HERE / "practice" / "minutes.csv"):
        g, ok = J.at(0, float(r["s"]))
        if ok[0]: R.append(dict(r, same="O", s=float(r["s"]), h=float(np.linalg.norm(g[0, :2] - J.X[r["microphone"]][:2])), u=c.PRACTICE[r["microphone"]][4]))
    return R


def pairs(R, same=True): return [(a, b) for a in R for b in R if a["microphone"] < b["microphone"] and (a["same"] == b["same"]) == same and abs(a["s"] - b["s"]) <= TOGETHER]
def apart(P, fast): return np.array([deep(float(a["echo"]), a["h"], a["u"], fast) - deep(float(b["echo"]), b["h"], b["u"], fast) for a, b in P])


def errors(name, R, lines, **k):
    """the ear with other numbers: error of the distance and of the depth, by whales of the ear and by pairs of a whale and a microphone"""
    L = {}; [L.setdefault(key(r), []).append(r) for r in lines]; E, D, S = {}, {}, {}
    for w in dict.fromkeys(key(r) for r in R):
        near = lambda r: min((q for q in R if key(q) == w), key=lambda q: abs(q["s"] - float(r["s"]))); v = [(r, near(r)) for r in L[w] if abs(near(r)["s"] - float(r["s"])) < 1]; o = [(*ear(float(r["echo"]), float(r["copy"]), q["u"], **k), q) for r, q in v]
        E[w], D[w], S[w] = [r / q["r"] - 1 for r, _, q in o], [z - q["z"] for _, z, q in o], v[0][1]["same"]
    P = {}; [P.setdefault((w[0], S[w]), []).extend(np.abs(E[w])) for w in E]; e, d = np.array([abs(mid(v)) for v in E.values()]), np.array([abs(mid(v)) for v in D.values()])
    print(f"   {name}: distance wrong by {100 * mid(e):.0f} in 100 in the middle of {len(e)} whales, within 20: {(e <= .2).sum()}, within 10: {(e <= .1).sum()}; depth wrong by {mid(d):.0f} m; {len(P)} pairs: {100 * mid([mid(v) for v in P.values()]):.0f} in 100\n      " + ", ".join(f"{m} {i} {100 * mid(E[m, i]):+.0f} ({mid(D[m, i]):+.0f} m)" for m, i in E))


if __name__ == "__main__":
    print("DO THE WAYS MEET? Clicks sorted at two microphones, one whale: m between the two ways of after.py in the middle of the time that both cover (45 s more on either side)"); D = []
    for i, a in enumerate(W := ways()):
        for b in W[i + 1:]:
            lo, hi = max(a["lo"], b["lo"]), min(a["hi"], b["hi"])
            if a["same"] == b["same"] and a["name"][0] != b["name"][0] and hi > lo: D.append((float(np.linalg.norm(place(a, (lo + hi) / 2) - place(b, (lo + hi) / 2))), f"{a['same']} {a['name']} and {b['name']} at {(lo + hi) / 2:.0f} s"))
    print("   " + ", ".join(f"{n}: {d:.0f}" for d, n in D) + f"\n   {len(D)} pairs, in the middle {mid([d for d, _ in D]):.0f} m\n")
    T, O = test(), practice(); PT, PO, WT = pairs(T), pairs(O), pairs(T, False); speeds = np.arange(1496, 1541); A = {f: (mid(np.abs(apart(PT, f))), mid(np.abs(apart(PO, f)))) for f in speeds}; fast = float(min(speeds, key=lambda f: sum(A[f])))
    print(f"ONE DEPTH AT TWO MICROPHONES\nm between the depths of one whale at two microphones within {TOGETHER} s, in the middle of {len(PT)} pairs of lines of the test and {len(PO)} of the practice, by the speed of sound on the way over the surface")
    print("   " + ", ".join(f"{f} m/s: {A[f][0]:.0f} and {A[f][1]:.0f}" for f in range(1496, 1541, 4)) + f"\n   best for the test {min(speeds, key=lambda f: A[f][0])}, for the practice {min(speeds, key=lambda f: A[f][1])}, for both together {fast:.0f} m/s: {A[int(fast)][0]:.0f} and {A[int(fast)][1]:.0f} m")
    print(f"   two different whales at two microphones within {TOGETHER} s, with {fast:.0f} m/s: {np.nanmedian(np.abs(apart(WT, fast))):.0f} m, {len(WT)} pairs of lines; within 30 m: {(np.abs(apart(WT, fast)) <= 30).mean() * 100:.0f} in 100, one whale: {(np.abs(apart(PT, fast)) <= 30).mean() * 100:.0f} in 100")
    for R in (T, O):
        for r in R: r["z"] = deep(float(r["echo"]), r["h"], r["u"], fast); r["r"] = float(np.hypot(r["h"], r["u"] - r["z"])); r["fits"] = float(r["copy"]) * SLOW / 2e3 * r["r"] / (r["u"] - r["z"])
    print("\n   the test: whale, microphone and whale of the ear, s, depth m | the other microphone"); [print(f"   {a['same']}: {a['microphone']} {a['whale']} {a['s']:.0f} s {a['z']:.0f} m | {b['microphone']} {b['whale']} {b['s']:.0f} s {b['z']:.0f} m") for a, b in sorted(PT, key=lambda p: (p[0]["same"], p[0]["s"]))]
    print("\nEVERY WHALE OF THE EAR, medians over its lines: whale | distance, depth | by the ear of the plan | wrong by | height of the microphone that would fit"); K = {}; [K.setdefault(key(r), []).append(r) for r in T + O]
    for (m, i), Q in K.items(): print(f"   {m} {i} {Q[0]['same']} | {mid([r['r'] for r in Q]):.0f} m, {mid([r['z'] for r in Q]):.0f} m | {mid([float(r['distance']) for r in Q]):.0f} m, {mid([float(r['depth']) for r in Q]):.0f} m | {100 * mid([float(r['distance']) / r['r'] - 1 for r in Q]):+.0f} in 100, {mid([float(r['depth']) - r['z'] for r in Q]):+.0f} m | {mid([r['fits'] for r in Q]):.1f} m")
    N = c.table(HERE / "mended.csv")
    for name, R, old, new in (("THE TEST", T, T, [r for r in N if r["day"] == "test"]), ("THE PRACTICE DAY", O, O, [r for r in N if r["day"] == "practice"])):
        print(f"\n{name}, the ear with other numbers"); errors("as planned", R, old); errors("a pulse of the head has to be seen after the surface echo, too (1.5)", R, new); errors(f"and {fast:.0f} m/s on the way over the surface", R, new, fast=fast)
        for h in (5., 5.5, 6.): errors(f"and {h} m over the ground", R, new, fast=fast, height=h)
    c.write(HERE / "depth.csv", [dict(day=d, whale=r["same"], microphone=r["microphone"], whale_of_the_ear=r["whale"], s=r["s"], echo=r["echo"], over_ground=round(r["h"]), distance=round(r["r"]), depth=round(r["z"]), ear_distance=r["distance"], ear_depth=r["depth"], height_that_fits=round(r["fits"], 1)) for d, R in (("test", T), ("practice", O)) for r in R])
