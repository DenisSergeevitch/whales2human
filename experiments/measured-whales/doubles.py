#!/usr/bin/env python3
"""Written after the count. Two of the judge's seven whales are doubles of two others. What would the plan say without them?

    python3 doubles.py > doubles.txt

**A mirror image.** Three microphones on one line cannot tell on which side of the line a whale is. B, C and F lie on one line. So we lay the places of each whale over the mirror images of the others,
and count how many clicks two whales of the judge share: clicks that arrive at two or more other microphones in time for both.
**A piece.** The tracker takes the best track first and then closes 300 m around it. If a whale has lost its track for some minutes, the next track may be the lost piece, and the first one goes on beside it.
**The plan once more:** the mirror image is left out, the piece is put into its whale in place of the wrong places. Nothing else changes, count.py is run as it is.
The ear is not used to find the doubles.
"""
import itertools, pathlib, shutil, tempfile
import numpy as np
import count as c

HERE = c.HERE; J = c.Judge(HERE, c.TEST); B, C, F = (J.X[m][:2] for m in "BCF"); ALONG = (F - B) / np.linalg.norm(F - B); ACROSS = np.array([-ALONG[1], ALONG[0]])


def mirror(p): return p - 2 * ((p - B) @ ACROSS)[:, None] * ACROSS


def shared(a, b, m):
    """clicks at microphone m that belong to whale a, and those of them that belong to whale b, too, also with b's clicks awaited at wrong times"""
    t = J.A[m]; (na, oa), (nb, ob) = J.heard(a, m, t), J.heard(b, m, t); o = oa & ob & (na >= 2); return int(o.sum()), int((nb[o] >= 2).sum()), float(np.mean([(J.heard(b, m, t, w)[0][o] >= 2).sum() for w in c.WRONG])) if o.any() else 0.


def course(whales):
    """T-1254's score for one course of all whales, and how often random courses reach it"""
    v = np.array([[np.polyfit(w[:, 0], w[:, k], 1)[0] for k in (1, 2)] for w in whales]); q = np.arctan2(v[:, 1], v[:, 0]); P = list(itertools.combinations(range(len(whales)), 2)); same = np.mean([np.cos(q[a] - q[b]) for a, b in P])
    turn = np.random.default_rng(0).uniform(0, 2 * np.pi, (40000, len(whales))); return f"{same:+.3f}, p {(np.mean([np.cos(turn[:, a] - turn[:, b]) for a, b in P], 0) >= same).mean():.4f}"


if __name__ == "__main__":
    print(f"C lies {abs((C - B) @ ACROSS):.0f} m beside the line from B to F, which is {np.linalg.norm(F - B):.0f} m long\n\nWhale 2 of the judge and the mirror image of its whale 0 on this line:")
    p = J.P[2]; q, _ = J.at(0, p[:, 0]); print("   " + ", ".join(f"{t:.0f} s: {d:.0f} m apart" for t, d in zip(p[:, 0], np.linalg.norm(p[:, 1:3] - mirror(q[:, :2]), axis=1))))
    print("\nClicks that two whales of the judge share (first number: clicks of the first whale while both have places; in brackets: shared if the second one's clicks are awaited at 24 wrong times)")
    for a, b in itertools.permutations(J.P, 2):
        S = {m: shared(a, b, m) for m in c.TEST}
        if sum(s[0] for s in S.values()) >= 100: print(f"   whale {a} with whale {b}: " + ", ".join(f"{m} {s[1]} of {s[0]} ({s[2]:.0f})" for m, s in S.items() if s[0]))
    w = J.P[1]; a, b = (w[w[:, 0] == t][0] for t in (115., 735.)); way = lambda t: a[1:3] + (b - a)[1:3] * (t - a[0]) / (b - a)[0]; off = lambda r: np.linalg.norm(r[1:3] - way(r[0])); lost = (w[:, 0] > 300) & (w[:, 0] < 600)
    print("\nm beside the straight way of whale 1 from its place at 115 s to that at 735 s\n   whale 4: " + ", ".join(f"{r[0]:.0f} s: {off(r):.0f}" for r in J.P[4]) + "\n   whale 1 itself: " + ", ".join(f"{r[0]:.0f} s: {off(r):.0f}" for r in w[lost]))
    whole = np.concatenate([w[~lost], J.P[4]]); whole = whole[np.argsort(whole[:, 0])]
    print(f"\nThe shared course of T-1254, which rests on the whales 0, 1 and 3: {course([J.P[k] for k in (0, 1, 3)])}. With whale 4 in place of these places of whale 1: {course([J.P[0], whole, J.P[3]])}")
    print("\n\nTHE PLAN ONCE MORE, without whale 2 and with whale 4 put into whale 1. After the count, so no verdict\n")
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d); [shutil.copy(HERE / n, d / n) for n in ("whales.csv", "minutes.csv", "clicks.csv", "arrivals.csv")]; R = [r for r in c.table(HERE / "places.csv") if r["whale"] != "2" and not (r["whale"] == "1" and 300 < float(r["s"]) < 600)]
        R = [dict(r, whale="1" if r["whale"] == "4" else r["whale"]) for r in R]; c.write(d / "places.csv", sorted(R, key=lambda r: (int(r["whale"]), float(r["s"])))); c.count(d, c.TEST)
