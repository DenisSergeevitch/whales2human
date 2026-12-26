#!/usr/bin/env python3
"""A second way to tell callers apart, and not by the voice: the place. The caller's echo off the surface comes after a delay that depends on its depth and its distance. If two calls have the same delay, one whale made both, or two side by side at one depth.

    python3 place.py echoes KEEP calls.csv echoes.csv         from the clicks that read.py kept: the echo of every newly read call, by the rules of ../deep-callers
    python3 place.py count calls.csv voices.csv looks.csv echoes.csv        without sound

Not planned. We made it after the count, to look at its weakest point: how fast a caller's voice changes. It has no vote. The echoes of the other calls stand in read-before.csv, those of the Gulf in gulf-echoes-1.csv and gulf-echoes-2.csv (work.py).
"""
import csv, pathlib, sys
import numpy as np
import next as nx
from score import delay, heard, load, key, readable

SAME, LATE = 2., 40.                                     # ms between the delays of two calls from one place; ms, from here on a delay tells whales apart
DEPTH = dict(cross_a=396, hawaii_k=716, kauai_a=717, phr_a=753, phr_b=1000, saipan_a=750)      # m, about. It sets only how late an echo may come
FIELDS = "deployment file start kind clicks clutter open ms rise db loud loud_ms".split()


def echoes(keep, calls, out):
    import whale as w
    o, left = [], 0
    for r in nx.tables(calls):
        p = pathlib.Path(keep) / r["deployment"] / f"{r['file']}_{int(float(r['start']) // 240):02d}.npz"
        if not p.exists(): left += 1; continue
        z = dict(np.load(p)); T = float(r["start"]) - float(z["t0"]) + np.r_[0, np.cumsum([float(g) for g in r["gaps"].split()])] / 1e3; s = float(r["level"]); own = np.array([np.abs(z["t"] - x).argmin() for x in T]); last = w.window(DEPTH[r["deployment"].rsplit("_", 1)[0]] - 10); e = w.echo(z, T, s, last) | w.loud(z, T, s, last, own)
        o.append({k: r[k] for k in FIELDS[:5]} | {k: "" if e[k] is None else e[k] for k in FIELDS[5:]})
    with open(out, "w", newline="") as f: W = csv.DictWriter(f, FIELDS, lineterminator="\n"); W.writeheader(); W.writerows(o)
    print(len(o), "calls read again from the kept clicks,", left, "others")


def table(names):
    """Delay of the echo of every call that has one that can be read."""
    E = {}
    for n in names.split(","):
        with open(n) as f: H = f.readline().strip().split(",")
        for r in csv.DictReader(open(n)):
            q = {k: float(r[k]) if r.get(k) not in (None, "", "None") else None for k in ("clicks", "clutter", "open", "ms", "rise", "db", "loud", "loud_ms")}
            if readable(q) and heard(q): E[r["deployment"], f"{r['file']}@{float(r['start']):.4f}"] = delay(q)
    return E


def tell(C, E):
    """For next calls after short and long pauses and for calls minutes apart: which pairs have two echoes, which of them the same delay, and in which the later echo comes after LATE ms or more."""
    e = np.array([E.get((r["d"], r["name"]), np.nan) for r in C.R]); a, b = e[C.i], e[C.j]; both = np.isfinite(a) & np.isfinite(b); return np.isfinite(e).sum(), [k & both for k in (C.next & C.near(nx.SHORT), C.next & C.near(nx.LONG), C.near(nx.LATER))], np.abs(a - b) <= SAME, np.fmax(a, b) >= LATE


def count(calls, voices, looks, new):
    S = {"Pacific": (nx.Calls(calls, voices, None, nx.no_vote(nx.tables(looks))), table("read-before.csv," + new)), "Gulf, known sound": (nx.Calls("gulf.csv", "gulf-voices-1.csv,gulf-voices-2.csv"), table("gulf-echoes-1.csv,gulf-echoes-2.csv"))}; T = {n: (C, *tell(C, E)) for n, (C, E) in S.items()}; print("Calls with an echo that can be read: " + ", ".join(f"{t[1]} of {len(t[0].R)} in the {n}" for n, t in T.items()))
    for head, late in ((f"The later of the two echoes comes after {LATE:.0f} ms or more. Sooner come those of whales near the surface, and there many whales share one delay", True), ("All pairs with two echoes", False)):
        print(f"\n{head}:\n   {'':20}{'after .6 to 2.5 s':>24}{'after 2.5 to 10 s':>24}{'1 to 5 minutes apart':>24}   encounters"); total = []
        for n, (C, _, K, same, far) in T.items():
            K = [k & far for k in K] if late else K; c = [(np.bincount(C.of[k & same], minlength=C.n), np.bincount(C.of[k], minlength=C.n)) for k in K]; total.append(np.array(c)); print(f"   {n:20}" + "".join(f"{f'{x.sum()} of {y.sum()}, {x.sum() / max(1, y.sum()):.0%}':>24}" for x, y in c) + f"   {((c[0][1] > 0) | (c[1][1] > 0)).sum()}"); f = lambda k: f"{C.like[k].sum() / max(C.top[k].sum(), 1e-9):.2f}" if k.any() else "-"; print(f"   {'   voices alike':20}" + "".join(f"{f'same {f(k & same)}, other {f(k & ~same)}':>24}" for k in K))
        X = np.concatenate(total, 2); X = X[:, :, X[:2, 1].sum(0) > 0]; g = np.random.default_rng(0); D = X[:, :, g.integers(0, X.shape[2], (10000, X.shape[2]))].sum(3); R = D[:, 0] / np.maximum(D[:, 1], 1); x = X.sum(2); q = lambda v: "{:.0f} to {:.0f}".format(*(100 * np.percentile(v, (2.5, 97.5)))); print(f"   Both seas: from one place after a short pause {x[0, 0]} of {x[0, 1]}, {x[0, 0] / x[0, 1]:.0%} ({q(R[0])}), after a long one {x[1, 0]} of {x[1, 1]}, {x[1, 0] / x[1, 1]:.0%} ({q(R[1])}), step {100 * (x[1, 0] / x[1, 1] - x[0, 0] / x[0, 1]):+.0f} points ({q(R[1] - R[0])}). Off Dominica the same role 31% and 67%, +36")
    # what a caller keeps of its voice, by the place, and the count of next.py with that
    L = nx.tables(looks); C, _, K, same, _ = T["Pacific"]; r = nx.step(C, nx.Alone("alone.csv", nx.voters(L)), 0); k = [C.like[q & same].sum() / C.top[q & same].sum() for q in K[:2]]; o = r["ratio"]["later"][0]; a, b = ((r["ratio"][n][0] - o) / (v - o) for n, v in zip(("short", "long"), k)); print(f"\nIf callers of the Pacific keep what pairs from one place show, {k[0]:.2f} over short pauses and {k[1]:.2f} over long ones, and not {r['own']['short'][0]:.2f} and {r['own']['long'][0]:.2f} as whales that click alone, the same whale calls next in {a:.0%} and {b:.0%}, step {100 * (b - a):+.0f} points")


if __name__ == "__main__": {"echoes": echoes, "count": count}[sys.argv[1]](*sys.argv[2:])
