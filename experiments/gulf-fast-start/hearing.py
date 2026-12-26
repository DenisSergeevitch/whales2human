#!/usr/bin/env python3
"""How well does the echo rule see? On whales that hunt, which are all deep, and on echoes added to real calls.

    python3 hearing.py KEEP calls.csv hearing.csv        KEEP: the folder that scan.py filled; - for calls.csv leaves out the added echoes
"""
import csv, pathlib, sys
import numpy as np
from multiprocessing import Pool
import whale as w
from score import load, readable, heard, fooled, strong, DEPTH


def tile(f): y = np.load(f); return {k: y[k] for k in y.files}


def hunting(a):
    """Clicks 3 to 7 of a steady train of eight or more, .35 to 1 s apart: is their echo heard?"""
    f, depth = a; last = w.window(depth - 10); z = tile(f); t, s, W = z["t"], z["s"], z["w"].astype("f4")
    if len(t) < 8: return []
    P = w._pulses(W); nxt, prv, dn = steady(t, s.astype("f8"), W, P); o = []; rng = np.random.default_rng(int(f.stem[4:8]) * 100 + int(f.stem[-2:]))
    for i in range(len(t)):
        if prv[i] >= 0 or nxt[i] < 0: continue
        c, d = [i], [0]
        while nxt[c[-1]] >= 0 and prv[nxt[c[-1]]] == c[-1] and len(c) < 14: d.append(d[-1] + dn[c[-1]]); c.append(nxt[c[-1]])
        if len(c) < 8: continue
        own = c; c = np.array(c[:8]); T = t[c] + np.array(d[:8]) / w.F4; g = np.diff(T); m = np.median(g); k = z["k"][c]
        if not .35 <= m <= 1. or np.abs(np.log(g / m)).max() > .2 or g.std() < .002 or np.median(np.maximum(k[:, 4], k[:, 5]) - np.maximum(k[:, 1], k[:, 2])) > w.COLOUR: continue
        o.append((c[2:7], T[2:7], own))
    r = []
    for q in rng.permutation(len(o))[:6]:
        c, T, own = o[q]; v = float(np.median(s[c]))
        if v >= 24: r.append([dict(w.echo(z, T, v, end), clicks=5, level=v, middle=float(T.mean()), **w.loud(z, T, v, end, own)) for end in (last, 900.)])
    return r


@w.njit(cache=True)
def steady(t, s, W, P):
    """Like whale._next, with up to 1.2 s between clicks."""
    n = len(t); nxt = np.full(n, -1); cn = np.zeros(n); dn = np.zeros(n, np.int64)
    for i in range(n):
        j = i + 1
        while j < n and t[j] - t[i] <= 1.2:
            if t[j] - t[i] > .3 and abs(s[j] - s[i]) <= 9.:
                c, d = w.like(W, P, i, j)
                if c >= .65: nxt[i] = j; cn[i] = c; dn[i] = d; break
            j += 1
    prv = np.full(n, -1)
    for i in range(n):
        j = nxt[i]
        if j >= 0 and (prv[j] < 0 or cn[prv[j]] < cn[i]): prv[j] = i
    return nxt, prv, dn


def planted(a):
    """An echo of a given strength, 3 ms long, at one delay in the window after every click of a real call that has none."""
    (f, depth), C = a; last = w.window(depth - 10); z = tile(f); o = []; rng = np.random.default_rng(int(f.stem[4:8]) * 100 + int(f.stem[-2:]))
    for r in C:
        T = r["start"] - float(z["t0"]) + np.r_[0, np.cumsum([float(g) for g in r["gaps"].split()])] / 1e3
        for db in (-14, -17, -20, -23):
            lag = rng.uniform(25, last - 5); L = 10 ** (z["L"].astype("f8") / 40); n = int(.012 * w.FB)
            for u in T: j = int((u + lag / 1e3 + rng.normal(0, .0004)) * w.FB); e = 10 ** ((r["level"] + db + rng.normal(0, 3)) / 10) * np.exp(-np.arange(n) / (.003 * w.FB)) * rng.exponential(1, n); L[j:j + n] += e[:max(len(L) - j, 0)]
            y = dict(z, L=np.clip(np.round(40 * np.log10(np.maximum(L, 1))), 0, 255).astype("u1")); e = dict(w.echo(y, T, r["level"], last), clicks=len(T), loud=0); o.append((db, heard(e) and abs(e["ms"] - lag) < 5))
    return o


def main(keep, table, out):
    """hearing.csv: for every deployment that was read, the hunting whales whose echo can be read and is heard."""
    places = {r["deployment"]: r["place"] for r in csv.DictReader(open(pathlib.Path(__file__).with_name("deployments.csv")))} | {"dep01_s6": "S6"}; rows = []
    with Pool(4) as p:
        for d in sorted(x for x in pathlib.Path(keep).iterdir() if x.is_dir()):
            F = sorted(d.glob("*.npz")); U = [e for o in p.imap_unordered(hunting, [(f, DEPTH[d.name]) for f in F], chunksize=4) for e in o]; a = [x for x, l in U if readable(x)]; b = [l for x, l in U if readable(l)]
            rows.append(dict(place=places[d.name], deployment=d.name, stretches=len(F), trains=len(U), window_readable=len(a), window_heard=sum(map(heard, a)), window_fooled=sum(map(fooled, a)), readable=len(b), heard=sum(map(heard, b)), fooled=sum(map(fooled, b)))); print(rows[-1], flush=True)
        if table != "-":
            by = {}
            for r in load(table):
                if readable(r) and not heard(r): by.setdefault((pathlib.Path(keep) / r["deployment"] / f"{r['file']}_{int(r['start'] // 240):02d}.npz", DEPTH[r["deployment"]]), []).append(r)
            P = [x for o in p.imap_unordered(planted, by.items()) for x in o]
            for db in (-14, -17, -20, -23): x = [h for d, h in P if d == db]; print(f"echo of {db} dB added to {len(x)} calls without one: heard in {np.mean(x):.0%}")
    with open(out, "w", newline="") as f: W = csv.DictWriter(f, list(rows[0]), lineterminator="\n"); W.writeheader(); W.writerows(rows)


if __name__ == "__main__": main(*sys.argv[1:4])
