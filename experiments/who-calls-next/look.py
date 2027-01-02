#!/usr/bin/env python3
"""The blind look of plan.md: 60 short and 60 long pairs by lot, at most three of a kind from an encounter, and more calls by lot until 12 of every recorder are among them (or all that it has in pairs).
Each call alone on a card, in an order drawn by lot, without place, date, pause or partner. A recorder with more than a third of "not" has no vote.

    python3 look.py draw calls.csv voices.csv KEEP FOLDER [looks.csv]      cards and FOLDER/key.csv, which stays closed. KEEP: folders with clicks, commas between them.
                                                                           looks.csv: words of an earlier look. Recorders that lost their vote there are not shown
    python3 look.py join FOLDER words.txt looks.csv                        words.txt has lines like "17 call", "18 not". Prints how many were struck out, by kind of pair and by recorder
"""
import csv, hashlib, pathlib, sys
import numpy as np
import next as n

PAIRS, EACH, PLACE = 60, 3, 12


def lot(*names): return hashlib.sha256(" ".join(names).encode()).hexdigest()


def pairs(C):
    """[(kind, first call, second call)]"""
    o = []
    for kind, span in (("short", n.SHORT), ("long", n.LONG)):
        got = {}; k = [(lot(C.R[C.i[x]]["name"], C.R[C.j[x]]["name"]), x) for x in np.flatnonzero(C.next & C.near(span))]
        for _, x in sorted(k):
            if sum(got.values()) < PAIRS and got.get(C.of[x], 0) < EACH: got[C.of[x]] = got.get(C.of[x], 0) + 1; o.append((kind, int(C.i[x]), int(C.j[x])))
    return o


def draw(calls, voices, keep, folder, looks=None):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; import cards
    C = n.Calls(calls, voices, None, n.no_vote(n.tables(looks)) if looks else ()); P = pairs(C); R = {(r["deployment"], f"{r['file']}@{float(r['start']):.4f}"): r for r in n.tables(calls)}; folder = pathlib.Path(folder); folder.mkdir(parents=True, exist_ok=True)
    D = {x for _, i, j in P for x in (i, j)}; k = C.next & ((C.near(n.SHORT)) | C.near(n.LONG)); more = []
    for d in sorted(set(C.where)):                                    # every recorder with pairs gets twelve calls
        for x in sorted({int(x) for x in np.r_[C.i[k], C.j[k]] if C.where[x] == d}, key=lambda x: lot("recorder", C.R[x]["name"])):
            if sum(C.where[y] == d for y in D) >= PLACE: break
            if x not in D: D.add(x); more.append(x)
    D = sorted(D, key=lambda x: lot("card", C.R[x]["name"])); roots = [pathlib.Path(k) for k in keep.split(",")]
    for a in range(0, len(D), cards.CALLS):
        fig, ax = plt.subplots(8, 3, figsize=(21, 13), dpi=75); [q.set_visible(False) for q in ax.ravel()]
        for k, x in enumerate(D[a:a + cards.CALLS]):
            r = dict(R[C.R[x]["d"], C.R[x]["name"]]); r.update(start=float(r["start"]), level=float(r["level"]), clicks=int(r["clicks"])); q = ax[k % 8, k // 8]; q.set_visible(True); f = f"{r['file']}_{int(r['start'] // 240):02d}.npz"
            cards.call(q, r, next(p for p in roots if (p / r["deployment"] / f).exists()), a + k + 1)
        fig.tight_layout(pad=.3); fig.savefig(folder / f"cards{a // cards.CALLS + 1:02d}.png"); plt.close(fig)
    number = {x: k + 1 for k, x in enumerate(D)}
    with open(folder / "key.csv", "w", newline="") as f:
        W = csv.writer(f, lineterminator="\n"); W.writerow(["kind", "first", "second", "deployment", "call_1", "call_2"]); W.writerows([(k, number[i], number[j], C.R[i]["d"], C.R[i]["name"], C.R[j]["name"]) for k, i, j in P] + [("recorder", number[x], "", C.R[x]["d"], C.R[x]["name"], "") for x in more])
    print(len(P), "pairs and", len(more), "more calls,", len(D), "calls to look at")


def join(folder, words, out):
    W = dict(l.split() for l in open(words) if l.strip()); o, K = {}, list(csv.DictReader(open(pathlib.Path(folder) / "key.csv")))
    for r in K:
        for k, c in (("first", "call_1"), ("second", "call_2")):
            if r[k]: o[r["deployment"], r[c]] = W[r[k]]
    with open(out, "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["deployment", "call", "eye"]); w.writerows((*k, v) for k, v in sorted(o.items()))
    print(len(o), "calls,", sum(v == "not" for v in o.values()), "struck out")
    for kind in ("short", "long"): v = {(r["deployment"], r[c]) for r in K if r["kind"] == kind for c in ("call_1", "call_2")}; print(f"   of {kind} pairs: {sum(o[x] == 'not' for x in v)} of {len(v)}")
    for d in sorted({d for d, _ in o}): v = [o[k] for k in o if k[0] == d]; print(f"   {d}: {v.count('not')} of {len(v)}" + (", no vote" if v.count("not") > len(v) / 3 else ""))


if __name__ == "__main__": {"draw": draw, "join": join}[sys.argv[1]](*sys.argv[2:])
