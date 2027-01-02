#!/usr/bin/env python3
"""Is a whale of three minutes as good a witness as one of five? Known sound only.

    python3 short_whales.py gulf SETS/*.pkl > short_gulf.txt                                  the whales of T-3821 (../two-numbers/read_hours.py)
    python3 short_whales.py islands SETS/*.pkl > short_islands.txt                            the known whales of the islands
    python3 short_whales.py places known_short.csv SETS/*.pkl > short_places.txt              whales that only a reader with three minutes finds, beside the longer ones of the same place

A minute here is a window of one minute, and the windows lie half over each other. Three of them are two minutes of sound, five are three minutes.
gulf, islands: every longer whale is cut into stretches of 3, 4 or 5 windows. Each stretch is followed anew, as if nothing else of the whale were known. If it passes, its two numbers stand beside those of the rest of the same whale, the windows that share no sound with it.
"""
import csv, pathlib, pickle, sys
from collections import Counter, defaultdict
from multiprocessing import get_context
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent; WHERE = "gulf" if sys.argv[1:2] == ["gulf"] else "islands"; sys.path.insert(1, str(HERE.parent / "two-numbers"))
__import__(WHERE)
import region
from pairs import axis
from two_numbers import numbers
from way import whale as follow

FOLDER = HERE.parent / "two-numbers" if WHERE == "gulf" else HERE; NOISE = -36. if WHERE == "gulf" else -30.; FIRST, APART = 6., .95          # ms; minutes
U = np.array([[float(r["delay_ms"]), float(r["energy_per_ms"])] for r in csv.DictReader(open(FOLDER / "leftover.csv"))]).T
passes = lambda w: w["score"] >= 2 and w["tries"] < 3
rank = lambda v: np.argsort(np.argsort(v)).astype(float)


def two(w):
    """The two numbers, if the whale would count by its noise and its first return."""
    r = numbers(w, U)
    return (r[0]["all_db"], r[0]["stretch"]) if r and r[0]["delay_ms"] >= FIRST and r[0]["noise_db"] <= NOISE else None


def stretches(f):
    n, T = Counter(), []
    for w in pickle.load(open(f, "rb")):
        M, D, whole = w["M"], axis(w["rate"])[2], passes(w); mid = np.array([m["mid"] for m in M])
        for L in (3, 4, 5):
            if len(M) < L + 3: continue
            for a in range(0, len(M) - L + 1, L):
                q = dict(w, M=M[a:a + L]); q.update(follow(q["M"], region.depth(w["file"] + ".npz"), region.mic(w["place"]), D)); n[L, whole, passes(q)] += 1
                if not (whole and passes(q)): continue
                rest = [i for i in range(len(M)) if np.abs(mid[i] - mid[a:a + L]).min() >= APART]; one = two(q); other = two(dict(w, M=[M[i] for i in rest], D=np.asarray(w["D"])[rest], v=np.asarray(w["v"])[rest], each=np.asarray(w["each"])[rest])) if len(rest) >= 3 else None
                if one and other: T.append((L, *one, *other))
    return n, T


def cut(files):
    n, T = Counter(), []
    with get_context("fork").Pool(3) as pool:
        for a, b in pool.imap(stretches, sorted(files), 4): n.update(a); T += b
    A = np.array(T); print("windows of a stretch; stretches of whales with a way, of them pass; stretches of whales without a way, of them pass")
    for L in (3, 4, 5): print(f"  {L}  {n[L, True, True] + n[L, True, False]:5d} {n[L, True, True]:5d}  {n[L, False, True] + n[L, False, False]:5d} {n[L, False, True]:5d}")
    print("the stretch less the rest of the same whale: how many, middle, quarters, middle size of it, size within the best nine of ten, rank correlation")
    for L in (3, 4, 5):
        for k, name in ((1, "what comes back, dB"), (2, "the stretch, share")): x, y = A[A[:, 0] == L][:, [k, k + 2]].T; d = x - y; print(f"  {L}  {name:20s} {len(d):4d}  {np.median(d):+.2f}  {np.quantile(d, .25):+.2f} to {np.quantile(d, .75):+.2f}  {np.median(abs(d)):.2f}  {np.quantile(abs(d), .9):.2f}  {np.corrcoef(rank(x), rank(y))[0, 1]:.2f}")


def places(table, files):
    size = {(w["file"], str(w["whale"])): len(w["M"]) for f in files for w in pickle.load(open(f, "rb"))}; R = [dict(r, size=size[r["recording"], r["whale"]]) for r in csv.DictReader(open(table))]; G = [r for r in R if not r["no"]]; long, short = [r for r in G if r["size"] >= 5], [r for r in G if r["size"] < 5]
    print(f"{len(size)} whales, {sum(v < 5 for v in size.values())} of them with three or four windows. Measured {len(R)}, {sum(r['size'] < 5 for r in R)} of them short. {len(G)} count, {len(short)} of them short, in {len({r['recording'] for r in short} - {r['recording'] for r in long})} recordings without a longer one")
    print("why short ones do not count:", dict(Counter(r["no"] for r in R if r["size"] < 5 and r["no"]))); print("why longer ones do not:", dict(Counter(r["no"] for r in R if r["size"] >= 5 and r["no"])))
    for k in ("all_db", "stretch"):
        P = defaultdict(list); [P[r["place"]].append((r["recording"], float(r[k]))) for r in long]
        far = lambda S: [float(r[k]) - np.median(o) for r in S if len(o := [v for q, v in P[r["place"]] if q != r["recording"]]) >= 3]; a, b = far(long), far(short)
        print(f"{k}, less the middle of the longer whales of other recordings at the place: longer {len(a)}, {np.median(a):+.2f}, middle size {np.median(np.abs(a)):.2f}; short {len(b)}, {np.median(b):+.2f}, middle size {np.median(np.abs(b)):.2f}")
        near = lambda S: [float(r[k]) - np.median(o) for r in S if (o := [float(q[k]) for q in long if q["recording"] == r["recording"] and q is not r])]; a, b = near(long), near(short)
        print(f"{k}, less the middle of the other longer whales of the same recording: longer {len(a)}, {np.median(a):+.2f}, middle size {np.median(np.abs(a)):.2f}; short {len(b)}, {np.median(b):+.2f}, middle size {np.median(np.abs(b)):.2f}")
    print("place, hydrophone, recording, windows, what comes back, the stretch, first return ms, the longer whales of the place"); [print(f"  {r['place']:12s} {r['hydrophone']:4s} {r['recording']:36s} {r['size']}  {float(r['all_db']):6.1f}  {float(r['stretch']):.2f}  {float(r['delay_ms']):5.1f}  ", " ".join(f"{float(q['all_db']):.0f}" for q in long if q["place"] == r["place"])) for r in short]


if __name__ == "__main__": places(sys.argv[2], sys.argv[3:]) if sys.argv[1] == "places" else cut(sys.argv[2:])
