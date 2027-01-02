#!/usr/bin/env python3
"""python3 recount.py   counts both rounds of the finder's test again from the single records, in the words of first.txt and second.txt, and says whether they are the same
pieces.csv: the stretches of sound. trials.csv: each hidden coda and each real call with its score by every method (empty: not found). finds.csv: the finds with the highest scores in hunting sound far from every known call.
For each method the limit is the score of the find number (finds an hour times hours) + 1 there. A trial counts as a hit if its score is above the limit. Hidden codas count from 22 dB.
The interval draws whole recordings again, 6,000 times.
Stretches of one round can overlap, so one real call can be in several of them. first.txt and second.txt count it each time (weighted by trials). The lines "call" count each call once in a round: if it is in k stretches, each of them counts 1/k. These lines are in once.txt."""
import collections, csv, pathlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; rows = lambda f: list(csv.DictReader(open(HERE / f)))
P = {p["piece"]: p for p in rows("pieces.csv")}; T = rows("trials.csv"); F = rows("finds.csv")
def boot(a, rec, w):
    u, i = np.unique(rec, return_inverse=True); s, c = np.bincount(i, a * w), np.bincount(i, w); g = np.random.default_rng(5).integers(0, len(u), (6000, len(u)))
    return "(%.1f to %.1f)" % tuple(np.percentile(100 * s[g].sum(1) / c[g].sum(1), [2.5, 97.5]))
ONCE = []
for rnd, names, file in (("1", ("first", "ground", "both"), "first.txt"), ("2", ("first", "ground", "both", "rows"), "second.txt")):
    O = []
    for sea in ("gulf", "pacific", "together"):
        ok = lambda p: P[p]["round"] == rnd and sea in (P[p]["sea"], "together"); hours = sum(float(p["seconds"]) for k, p in P.items() if ok(k) and p["hunting"] == "1") / 3600
        N = {n: sorted((float(f["score"]) for f in F if f["method"] == n and ok(f["piece"])), reverse=True) for n in names}
        for rate in (5, 10, 20, 40):
            for what in ("hidden", "real", "call"):
                X = [t for t in T if t["what"] == ("hidden" if what == "hidden" else "real") and ok(t["piece"]) and (what != "hidden" or float(t["level_db"]) >= 22)]; rec = np.array([P[t["piece"]]["recorder"] + "_" + P[t["piece"]]["recording"] for t in X])
                k = collections.Counter(t["call"] for t in X); w = np.array([1 / k[t["call"]] if what == "call" else 1. for t in X])
                A = {n: np.array([float(t[n] or -99) > N[n][int(rate * hours)] for t in X], float) for n in names}; d = lambda a, b: "%+.1f %s" % (100 * np.average(A[a] - A[b], weights=w), boot(A[a] - A[b], rec, w))
                line = (f" {rate:2d}/h {what:6s} n {len(k) if what == 'call' else len(X)} in {len(set(rec))} recordings: " + " ".join(f"{n} {100 * np.average(a, weights=w):.1f}" for n, a in A.items()) + f" | both less first {d('both', 'first')}, less ground {d('both', 'ground')}" + (f", rows less both {d('rows', 'both')}" if "rows" in names else ""))
                if what == "call": ONCE.append(f"round {rnd} {sea:8s}{line}")
                else: O.append(line)
    was = [l for l in (HERE / file).read_text().splitlines() if "/h hidden n" in l or "/h real" in l]; print("\n".join(O)); print(file, "the same in", sum(a == b for a, b in zip(O, was)), "of", len(was), "lines\n")
was = (HERE / "once.txt").read_text().splitlines() if (HERE / "once.txt").exists() else []; print("\n".join(ONCE)); print("once.txt the same in", sum(a == b for a, b in zip(ONCE, was)), "of", len(was), "lines\n")
E = [(p["round"], p["recorder"], p["recording"], float(p["from_s"]), float(p["from_s"]) + float(p["seconds"]) * (1.0125 if p["sea"] == "gulf" else 1), p["kind"]) for p in P.values()]   # 1.0125: the program's clock in the Gulf
for a, b in (("1", "1"), ("2", "2"), ("1", "2")):
    C = [x[5] for i, x in enumerate(E) for y in E[i + 1:] if x[0] == a and y[0] == b and x[1:3] == y[1:3] and min(x[4], y[4]) > max(x[3], y[3])]; R = [{x[1:3] for x in E if x[0] == q} for q in (a, b)]
    print(f"round {a} and {b}: {len(R[0] & R[1])} recordings in both, {len(C)} pairs of stretches overlap, {C.count('near')} near known calls and {C.count('far')} in hunting sound" if a != b else f"round {a}: {len(R[0])} recordings, {len(C)} pairs of stretches overlap, {C.count('near')} near known calls and {C.count('far')} in hunting sound")
