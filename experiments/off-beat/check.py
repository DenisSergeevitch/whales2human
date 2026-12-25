"""Second calculation for plan.md, sharing no code with score.py or wearer_join.py.

    python3 -I experiments/off-beat/check.py "$D"

Exact decimal times, events and covariates found by direct search, and the likelihood
maximised by scipy from its value and gradient. Prints counts, coefficients, jackknife
intervals for the primary quantities and the ten starts nearest to deciding each way.
"""
import csv
import hashlib
import math
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal as Dec, getcontext
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

getcontext().prec = 40
SHA = {"S19A/dswp-2014-2016-retagged-maor-2025.csv":
       "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
       "S01/DominicaCodas.csv":
       "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"}
MS2, HALF, ONE, TWO = Dec("0.002"), Dec("0.5"), Dec(1), Dec(2)


def read(root, name):
    raw = (Path(root) / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SHA[name], name
    return list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))


def main(root):
    s19, s01 = (read(root, n) for n in SHA)
    day = {r["codaNUM2018"]: "-".join(reversed(r["Date"].strip().replace("/", "-").split("-"))) for r in s01}
    calls = defaultdict(list)
    for i, r in enumerate(s19):
        n, t = int(r["nClicks"]), Dec(r["TsTo"])
        gaps = [Dec(r[f"ICI{j}"]) for j in range(1, min(n, 41))]
        good = 0
        while good < len(gaps) and gaps[good] > 0:
            good += 1
        last = t + sum(gaps[:good], Dec(0))
        calls[r["Tag"]].append(dict(i=i, t=t, n=n, gaps=gaps, last=last,
                                    whole=n <= 40 and good == n - 1,
                                    who={"1.0": "B", "0.0": "A"}.get(r["Focal"], "?"),
                                    role=r["Whale"], day=day.get(r["codaNUM2018"])))
    tagday = {t: Counter(c["day"] for c in v if c["day"]).most_common(1)[0][0]
              for t, v in calls.items() if any(c["day"] for c in v)}
    # A wearer coda with a copy on another tag of the day marks both.
    dup = set()
    shape = defaultdict(list)
    for t, v in calls.items():
        for c in v:
            shape[tagday.get(t), c["n"]].append((t, c))
    for (d, _), v in shape.items():
        for t, c in v:
            if d and c["who"] == "B":
                for u, k in v:
                    if u != t and all(abs(x - y) <= MS2 for x, y in zip(c["gaps"], k["gaps"])):
                        dup |= {c["i"], k["i"]}

    waits, T = [], {}
    for tag in sorted(calls):
        v = sorted(calls[tag], key=lambda c: (c["t"], c["i"]))
        group, top, reach = {}, None, {}
        g = -1
        for c in v:
            if top is None or c["t"] > top + 30:
                g, top = g + 1, c["last"]
            top = max(top, c["last"])
            group[c["i"]], reach[g] = g, top
        B = [c for c in v if c["who"] == "B"]
        A = [c for c in v if c["who"] == "A"]
        cut = [(c["last"], c["last"] + 7) for c in A if not c["whole"]]
        dups = [(c["t"], c["last"]) for c in v if c["i"] in dup]
        past = defaultdict(list)
        cue, beat = {"on": [], "off": [], "none": []}, []
        for c in A:
            h = past[c["role"]]
            kind = "none"
            if len(h) > 1:
                p, w = h[-1] - h[-2], c["t"] - h[-1]
                if Dec("1.5") <= p <= 8 and w <= 12:
                    kind = "on" if abs(w - p) <= HALF or abs(w - 2 * p) <= HALF else "off"
            cue[kind].append(c["t"])
            if h and Dec("1.5") <= c["t"] - h[-1] <= 8:
                p = c["t"] - h[-1]
                beat += [c["t"] + k * p for k in (1, 2) if k * p <= 12]
            h.append(c["t"])
        T[tag] = dict(cue=cue, beat=sorted(beat), on=[c["t"] for c in A],
                      end=sorted(c["last"] for c in A if c["whole"]),
                      own=sorted(c["last"] for c in B if c["whole"] and c["i"] not in dup))
        for j, c in enumerate(B):
            E = c["last"]
            nxt = B[j + 1] if j + 1 < len(B) else None
            if (not c["whole"] or c["i"] in dup
                    or any(a <= E and b >= E - 60 for a, b in dups)
                    or (nxt and nxt["t"] <= E) or any(a <= E < b for a, b in cut)):
                continue
            stop = min([E + 60, reach[group[c["i"]]]] + [a for a, _ in cut if a > E])
            bad = min([a for a, _ in dups if a > E], default=None)
            hit = bool(nxt and group[nxt["i"]] == group[c["i"]] and nxt["t"] <= stop
                       and (bad is None or nxt["t"] < bad))
            stop = nxt["t"] if hit else (stop if bad is None else min(stop, bad))
            if stop <= E:
                continue
            q = c["t"] - B[j - 1]["t"] if j and group[B[j - 1]["i"]] == group[c["i"]] else None
            due = c["t"] + q if q is not None and Dec("1.5") <= q <= 8 else None
            waits.append(dict(tag=tag, day=tagday[tag], E=E, len=stop - E, hit=hit, due=due,
                              row=c["i"] + 2, to=nxt["i"] + 2 if hit else None))

    def between(xs, lo, hi):                       # lo < x <= hi
        return bisect_right(xs, hi) - bisect_right(xs, lo)

    def row(w, t):
        m = T[w["tag"]]
        x = [float(between(m["cue"][k], t - ONE, t) > 0) for k in ("on", "off", "none")]
        x += [float(between(m["cue"][k], t, t + ONE) > 0) for k in ("on", "off", "none")]
        x += [float(between(m["end"], t - TWO, t) > 0),
              math.log1p(between(m["end"], t - 60, t - TWO)),
              math.log1p(between(m["on"], t - 60, t - ONE)),
              math.log1p(between(m["own"], t - 60, t)),
              float(w["due"] is not None and abs(t - w["due"]) <= HALF),
              float(w["due"] is None),
              float(bisect_right(m["beat"], t + HALF) - bisect_left(m["beat"], t - HALF) > 0)]
        return x

    sets = []
    for w in waits:
        if w["hit"]:
            risk = Counter(tuple(row(u, u["E"] + w["len"])) for u in waits
                           if u["tag"] == w["tag"] and u["len"] >= w["len"])
            K = np.array(list(risk))
            sets.append((w, np.array(row(w, w["E"] + w["len"])), K,
                         np.array([risk[tuple(k)] for k in K], float)))
    O = sum(s[1] for s in sets)
    E = sum((s[3] @ s[2]) / s[3].sum() for s in sets)
    print(f"flagged rows {len(dup)}, intervals {len(waits)}, starts {len(sets)}")
    names = ["heard on", "heard off", "heard none", "unheard on", "unheard off", "unheard none"]
    for k, n in enumerate(names):
        print(f"{n:14s} {O[k]:4.0f} against {E[k]:7.2f} expected")

    def fit(use, b0):
        def f(b):
            v, g = 0.5 * b @ b, b.copy()
            for _, x, K, m in use:
                z = K @ b
                a = z.max()
                p = m * np.exp(z - a)
                s = p.sum()
                v -= x @ b - a - math.log(s)
                g -= x - (p @ K) / s
            return v, g
        r = minimize(f, b0, jac=True, method="BFGS", options=dict(gtol=1e-7, maxiter=500))
        return r.x

    b = fit(sets, np.zeros(13))
    print("coefficients " + " ".join(f"{x:+.5f}" for x in b))
    days = sorted({s[0]["day"] for s in sets})
    J = np.array([fit([s for s in sets if s[0]["day"] != d], b) for d in days])
    for n, c in (("heard off", J[:, 1]), ("unheard off", J[:, 4]), ("R", J[:, 1] - J[:, 4]),
                 ("heard on / heard off", J[:, 0] - J[:, 1])):
        est = {"heard off": b[1], "unheard off": b[4], "R": b[1] - b[4]}.get(n, b[0] - b[1])
        s = math.sqrt((len(c) - 1) / len(c) * ((c - c.mean()) ** 2).sum())
        print(f"{n:22s} {math.exp(est):.4f} ({math.exp(est - 1.96 * s):.4f}-"
              f"{math.exp(est + 1.96 * s):.4f})")


if __name__ == "__main__":
    main(sys.argv[1])
