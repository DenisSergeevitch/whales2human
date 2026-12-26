#!/usr/bin/env python3
"""One whale or two? Finds the calls that are the echo of the call before them.

    python3 who.py calls.csv [pairs.csv]

calls.csv: columns deployment, file, start (s of the first click), gaps (ms between the clicks, with blanks between them) and level (dB). Any list of calls from one microphone will do.
A call is the echo of an earlier one if its clicks stand at one lag behind the clicks of that call. No second whale can copy a call to a thousandth of a second.
"""
import collections, csv, sys
import numpy as np

SOON, SAME, LEAST, LATER = .5, .0015, 4, (1., 3.)     # s: starts closer than this make a pair; s: the lags of all clicks lie within this; clicks that must agree; s: pairs in which no echo can be, as control


def load(f):
    R = collections.defaultdict(list)
    for r in csv.DictReader(open(f)): g = np.array(r["gaps"].split(), float); R[r["deployment"], r["file"]].append(dict(t=float(r["start"]) + np.r_[0, np.cumsum(g)] / 1e3, g=g, s=float(r["level"])))
    for v in R.values(): v.sort(key=lambda c: c["t"][0])
    return R


def lag(a, b):
    """The lag at which most clicks of b stand behind clicks of a: how many, and the lag in s."""
    d = (b["t"][None] - a["t"][:, None]).ravel(); n = np.array([np.sum(np.abs(d - x) <= SAME / 2) for x in d]); k = int(np.argmax(n)); return int(n[k]), float(np.median(d[np.abs(d - d[k]) <= SAME / 2]))


def what(a, b):
    """copy: b is the echo of a. part: three clicks at one lag, not all. two: they overlap in two rhythms. row: b begins after a has ended."""
    n, x = lag(a, b); m = min(len(a["t"]), len(b["t"])); return ("copy" if n >= LEAST and n >= m - 1 else "row" if b["t"][0] >= a["t"][-1] else "part" if n >= 3 and n >= m - 2 else "two"), n, x


def pairs(R, near=0., far=SOON):
    for k, v in R.items():
        for i, a in enumerate(v):
            for b in v[i + 1:]:
                d = b["t"][0] - a["t"][0]
                if d >= far: break
                if d >= near: yield (k, a, b, d, *what(a, b))


def share(P, test, runs=10000):
    """Share of the pairs that pass, with its 95% interval by recordings."""
    k = sorted({p[0] for p in P}); at = {x: i for i, x in enumerate(k)}; n = np.zeros(len(k)); h = np.zeros(len(k))
    for p in P: n[at[p[0]]] += 1; h[at[p[0]]] += test(p)
    B = np.random.default_rng(0).integers(len(k), size=(runs, len(k))); b = h[B].sum(1) / np.maximum(n[B].sum(1), 1); return int(h.sum()), int(n.sum()), len(k), *np.quantile(b, (.025, .975))


if __name__ == "__main__":
    R = load(sys.argv[1]); P = list(pairs(R)); O = [p for p in P if p[4] != "row"]; C = list(pairs(R, *LATER)); say = lambda t, x: print(f"{t}: {x[0]} of {x[1]} = {x[0] / max(x[1], 1):.2f}, 95% interval by {x[2]} recordings {x[3]:.2f} to {x[4]:.2f}")
    print(sum(map(len, R.values())), "calls in", len(R), "recordings"); copy = lambda p: p[4] == "copy"
    say("pairs that overlap, starts less than .5 s apart, one call heard twice", share(O, copy)); say("all pairs that start less than .5 s apart, one call heard twice", share(P, copy)); say("control, starts 1 to 3 s apart, one call heard twice", share(C, copy)); print("kinds:", dict(collections.Counter(p[4] for p in P)))
    for name, Q in (("one call heard twice", [p for p in P if copy(p)]), ("other overlapping pairs", [p for p in O if not copy(p)])):
        s = np.array([(p[2]["s"] - p[1]["s"]) * (-1 if copy(p) and p[6] < 0 else 1) for p in Q]); print(f"{name}: the later one is the weaker in {(s < 0).sum()} of {len(s)}, by {-np.median(s) if len(s) else 0:.1f} dB in the middle")      # a lag below 0: the first click of the call itself was missed, so its echo begins first
    x = np.sort([1e3 * abs(p[6]) for p in P if copy(p)]); print("lags of the echoes, ms:", " ".join(f"{v:.1f}" for v in x))
    V = list(R.values()); rng = np.random.default_rng(1); hit = 0; N = 100000                       # calls of two recordings laid over each other: how often does chance make a copy?
    for _ in range(N):
        i, j = rng.choice(len(V), 2, replace=False); a = V[i][rng.integers(len(V[i]))]; b = V[j][rng.integers(len(V[j]))]; hit += what(a, dict(b, t=b["t"] - b["t"][0] + a["t"][0] + rng.uniform(0, SOON)))[0] == "copy"
    print(f"calls of two recordings laid over each other: {hit} of {N} pass for an echo")
    if sys.argv[2:]:
        with open(sys.argv[2], "w", newline="") as f:
            o = csv.writer(f); o.writerow("deployment file start apart_ms kind clicks_first clicks_second at_one_lag lag_ms first_db second_db gaps_first gaps_second".split()); g = lambda c: " ".join(f"{v:g}" for v in c["g"])
            for k, a, b, d, w, n, x in P: o.writerow([*k, f"{a['t'][0]:.4f}", f"{1e3 * d:.1f}", w, len(a["t"]), len(b["t"]), n, f"{1e3 * x:.1f}", a["s"], b["s"], g(a), g(b)])
