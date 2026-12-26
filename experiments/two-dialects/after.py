"""Checks chosen AFTER the score of apart.py. None can change the frozen verdict.

python3 -I after.py DATA 300            (add the word swapped for the last nine rows only)
"""
import importlib.util, sys, zlib
from pathlib import Path
import numpy as np

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("apart", Path(__file__).with_name("apart.py"))
ap = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ap)
SITES, NH = ap.SITES, ap.NH


def clean(w, minmin=0):
    """Near ratio over B visits with no A in B's own hours or beside them.

    A reference shift counts only if A is absent from those hours there too, so both sides
    of the comparison pass the same screen."""
    rows = []
    for s in SITES:
        rec, a, b = w[s]
        pos = np.flatnonzero(b > 0)
        for v in ap.visits(b):
            if b[v].sum() < minmin:
                continue
            near, ins = ap.windows(v, pos)
            near, ins = (x[(x >= 0) & (x < NH)] for x in (near, ins))
            near, ins = near[rec[near]], ins[rec[ins]]
            if len(near) < ap.MINHOURS or (a[ins] > 0).any():
                continue
            side = []
            for sign in (-1, 1):
                got = []
                for d in ap.REF:
                    u, i = near + sign * 24 * d, ins + sign * 24 * d
                    if min(u[0], i[0]) >= 0 and max(u[-1], i[-1]) < NH and rec[u].all() and rec[i].all() \
                            and not (a[i] > 0).any():
                        got.append((a[u] > 0).any())
                side.append(got)
            if min(map(len, side)) < ap.MINSIDE:
                continue
            rows.append((SITES.index(s), v[0] // ap.BLOCK, float((a[near] > 0).any()),
                         (np.mean(side[0]) + np.mean(side[1])) / 2))
    return np.array(rows).reshape(-1, 4)


def simple(rows):
    return rows[:, 2].sum() / max(rows[:, 3].sum(), 1e-9)


def looks(w):
    return [simple(ap.table(w)[0]), simple(ap.table(w, "inside")[0]),
            simple(ap.table(w, minmin=10)[0]), simple(clean(w))]


def mixed(real):
    print("HOURS WITH BOTH TYPES")
    for s in SITES:
        rec, a, b = real[s]
        both = np.flatnonzero((a > 0) & (b > 0))
        print(f"  {s}: {len(both)} of {(b > 0).sum()} B hours; minutes A, B:",
              " ".join(f"{a[h]:.0f}/{b[h]:.0f}" for h in both))
    # B minutes in B hours that touch A (same hour or beside) and in the others
    t, f = [], []
    for s in SITES:
        rec, a, b = real[s]
        touch = np.convolve(a > 0, np.ones(3), "same") > .5
        t += list(b[(b > 0) & touch]); f += list(b[(b > 0) & ~touch])
    print(f"  B minutes per hour: {len(t)} hours touching A, median {np.median(t):.0f}, 5 or fewer in "
          f"{np.mean(np.array(t) <= 5):.0%}; {len(f)} other hours, median {np.median(f):.0f}, {np.mean(np.array(f) <= 5):.0%}")


def main():
    real, n = ap.load(sys.argv[1]), int(sys.argv[2])
    mixed(real)
    rng = np.random.default_rng(1)
    for name, m in (("all B visits without A in their own hours", 0), ("the same, B visits of 10 minutes or more", 10)):
        r = clean(real, m)
        q = ap.ratio(r, rng)
        print(f"{name}: visits {len(r)}, heard {r[:, 2].sum():.0f}, expected {r[:, 3].sum():.1f}, "
              f"ratio {q[0]:.2f} ({q[1]:.2f} to {q[2]:.2f})")
    obs = looks(real)
    print("\nWHAT CAN HIDE BEHIND STRAY LABELS? B visits kept at their real number")
    print("observed: near %.2f, inside %.2f, long B visits %.2f, screened %.2f" % tuple(obs))
    base = ap.calibrate(real, 1.0, "real")
    bdays = {s: len(set(np.flatnonzero(real[s][2]) // 24)) for s in SITES}
    only = sys.argv[3:] == ["swapped"]
    grid = [(0, x, y) for x in (0, .005, .01, .02, .03) for y in (0, .5, .65)]
    grid += [(1, x, y) for x in (.01, .02, .03) for y in (0, .5, .65)]
    for swap, stray, apart in [g for g in grid if g[0] or not only]:
        rng = np.random.default_rng(zlib.crc32(f"{stray}{apart}{'swap' * swap}".encode()))
        got = []
        for _ in range(n):
            b2 = {}
            for s in SITES:
                la, lb, ca, cb = base[s]
                wrong = stray * (real[s][1] > 0).sum()
                b2[s] = (la, lb, ca, cb * max(0.05, 1 - wrong / bdays[s]))
            w = ap.world(real, b2, rng, "apart", apart, "real", 1.0)
            for s in SITES:
                rec, a, b = w[s]
                h = np.flatnonzero(a > 0)
                h = h[rng.random(len(h)) < stray]
                b[h] = a[h] if swap else 1
                if swap:                    # the hour is written as B instead of A
                    a[h] = 0
            got.append(looks(w))
        g = np.array(got)
        m = np.median(g, 0)
        print(f"{'swapped' if swap else 'stray'} {stray:.1%}, A cancelled near B {apart:.0%}: median near {m[0]:.2f}, inside {m[1]:.2f}, long {m[2]:.2f}, "
              f"screened {m[3]:.2f} | at least the observed: near {np.mean(g[:, 0] >= obs[0]):.0%}, inside "
              f"{np.mean(g[:, 1] >= obs[1]):.0%}, long {np.mean(g[:, 2] >= obs[2]):.0%}, screened {np.mean(g[:, 3] >= obs[3]):.1%}", flush=True)


main()
