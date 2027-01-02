#!/usr/bin/env python3
"""What will the test say if a share of the slow ends are full stops, or if the whale only waits longer after them? Worked out before the test, from practice rows and from the numbers of rows in the table of T-3250.

    python3 chance.py practice-rows.csv practice-pairs.csv CALLS.csv

A made-up test has the encounters of the Gulf, each with its number of slow ends and of other ends. Its rows are practice rows of one of the two practice recorders, taken four minutes at a time, and lots decide which of them
is said to have a slow end. So nothing differs at first. Then something is done to the slow ends. Full stops: every row of the same voice in the next 20 s is taken away. A longer pause: every such row comes 5 s later.
We do not know for sure which rows are the same voice's. So each is touched with the chance that fits its likeness."""
import collections, csv, sys
import numpy as np
import score as S

BINS = np.array([-9, .1, .2, .3, .4, .5, .6, .7, .8, 9])
FADE = .85                                                           # one voice seconds later against the two halves of one row (T-3086 has .84 after a second and .75 after eight)
TESTS, KEPT = 100, (.9, .63 * .8)                                    # made-up tests for each line; the part of the slow ends that are sure, and of the rows about which W01 says nothing that end at full pace and surely
WORLDS = [(f"full stops, {q}% of the slow ends", q / 100, 0.) for q in (0, 25, 50, 75, 100)] + [("a pause 5 s longer after every slow end", 0., 1.)]


def main(rows, pairs, calls):
    P, g = collections.defaultdict(list), np.random.default_rng(1); hist = lambda x: (np.histogram(x, BINS)[0] + .5) / (len(x) + .5 * (len(BINS) - 1)); C = collections.defaultdict(lambda: [0, 0])
    for r in S.load(rows)[0]:
        if r["kind"] in ("slow", "pace") and r["ended"] and r["room"] >= S.LATE: P[r["sea"], r["file"], int(float(r["start"]) // 240)].append(r)
    for r in csv.DictReader(open(calls)):
        if r["sea"] == "gulf" and r["place"] in ("right", "no forecast"): C[r["deployment"], r["encounter"]][r["place"] != "right"] += 1
    size = [(int(round(a * KEPT[0])), int(round(b * KEPT[1]))) for a, b in C.values()]; W = np.array([a * b / (a + b) for a, b in size if a and b])
    print(f"made-up tests with {sum(a for a, _ in size)} slow ends and {sum(b for _, b in size)} ends at full pace in {len(size)} encounters, {len(W)} of them with both, worth {W.sum() ** 2 / (W ** 2).sum():.1f} equal ones")
    for sea in [s for s in ("gulf", "pacific") if any(k[0] == s for k in P)]:
        M = S.marks(pairs, sea); low, other, high = (M[k][0] for k in ("minutes", "together", "halves")); T = [r for r in csv.DictReader(open(pairs)) if r["sea"] == sea]; ratio = lambda k: np.array([float(r["alike"]) / np.sqrt(max(.05, float(r["clear_1"]) * float(r["clear_2"]))) for r in T if r["what"] == k]); one, two = hist(ratio("halves") * FADE), hist(ratio("minutes"))
        pieces = [v for k, v in sorted(P.items()) if k[0] == sea]; near = lambda r: r["after"][r["after"][:, 0] <= S.NEAR]; A = np.concatenate([near(r) for v in pieces for r in v]); root = np.concatenate([[r["clear"]] * len(near(r)) for v in pieces for r in v]); f = (A[:, 1].sum() / np.sqrt(A[:, 2] * root).sum() - low) / (FADE * high - low); own = f * one / (f * one + (1 - f) * two)
        print(f"practice rows of the {sea}: {len(A)} rows within 10 s after {sum(map(len, pieces))}, {100 * f:.0f}% of them of the same voice; chance by likeness: " + " ".join(f"{100 * x:.0f}%" for x in own))
        for name, stop, wait in WORLDS:
            O, words = [], collections.Counter()
            for _ in range(TESTS):
                slow, pace = [], []
                for e, (a, b) in enumerate(size):
                    V = []
                    while len(V) < a + b: V += pieces[g.integers(len(pieces))]
                    V = [dict(r, place=e) for r in V[:a + b]]; lot = g.permutation(a + b)
                    for i in lot[:a]:
                        r = V[i]; n = r["after"]; mine = g.random(len(n)) < own[np.clip(np.searchsorted(BINS, n[:, 1] / np.sqrt(np.maximum(.05, r["clear"] * n[:, 2])), "right") - 1, 0, len(own) - 1)]
                        if g.random() < stop: r["after"] = n[~mine]
                        elif g.random() < wait: r["after"] = n + mine[:, None] * [5., 0, 0]
                        slow.append(r)
                    pace += [V[i] for i in lot[a:]]
                v = [S.two(slow, pace, m, g, 1000) for m in (low, other)]; O.append(v[0][0][:3]); w = {S.word(a[1:3], b[1:3]).split(":")[0].split(",")[0] for a, b in v}; words[w.pop() if len(w) == 1 else "OPEN, it hangs on the low mark"] += 1
            O = np.array(O); O = O[np.isfinite(O).all(1)]; print(f"  {name:42s} left {np.median(O[:, 0]):.2f}, range {np.median(O[:, 1]):.2f} to {np.median(O[:, 2]):.2f} | of 100 tests: " + ", ".join(f"{100 * n / TESTS:.0f} {k}" for k, n in words.most_common()))


if __name__ == "__main__": main(*sys.argv[1:4])
