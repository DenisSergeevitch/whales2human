#!/usr/bin/env python3
"""Look once more for calls in the hours of the Gulf in which whales were heard, and gather what may be new calls for the reader. Prints counts only.

    FIRST=folder python3 look.py look OUT PROCESSES LEAST PLACES deployment ...      pieces of 5 MB (about 14 s) at PLACES (shares of the hour, 1/16,3/16,...) of every hour in which the first look heard LEAST clicks or more in one piece, in the hour itself or in the one before or after, but not of hours near known calls: OUT/deployment.json
    FIRST=folder python3 look.py join OUT LOOK [LOOK ...]                            all groups of these looks that may be calls and lie 6 h and more from every call known before: OUT/deployment.look.json, from which ../gulf-fast-start/scan.py goes on
    python3 look.py fresh all.csv calls.csv                                          from the table of ../gulf-fast-start/collect.py only the calls that lie 6 h and more from every call known before

FIRST: the folder in which ../gulf-fast-start/scan.py left its deployment.look.json, the first look of T-2871.
"""
import csv, fractions, json, os, pathlib, sys, time
from multiprocessing import Pool
import numpy as np

from sea import HERE, whale as w
from scan import PIECE
from score import APART

KNOWN = ("gulf-fast-start/calls.csv", "gulf-fast-start/whole.csv", "gulf-fast-start/practice-calls.csv", "gulf-mended/gulf-fast-start/calls.csv", "gulf-mended/gulf-fast-start/whole.csv")


def first(dep): return json.loads((pathlib.Path(os.environ["FIRST"]) / f"{dep}.look.json").read_text())


def hours(dep, least):
    """Name and size of the hours to look into. Hours that begin and end less than 6 h from a call known before are left out."""
    L, F, K = first(dep), w.recordings(dep), known().get(dep, np.zeros(0)); C = [w.clock(name) for name, _, _ in F]; n = [0 if isinstance(L.get(name, ""), str) else max([p[2] for p in L[name]] or [0]) for name, _, _ in F]
    return [F[i][:2] for i in range(len(F)) if any(0 <= j < len(F) and n[j] >= least and abs(C[j] - C[i]) < 5400 for j in (i - 1, i, i + 1)) and (far(C[i], K) or far(C[i] + 3600, K))]


def look(a):
    name, size, places = a; o = []
    try:
        for q in places:
            at = int(size * q)
            if size - at < PIECE / 4: continue
            x, t0 = w.decode(w.fetch(name, at, min(size, at + PIECE)), name, False)
            if len(x) < w.FS: continue
            z = w.clicks(x); o.append([round(t0, 2), round(len(x) / w.FS, 2), len(z["t"]), [[round(float(r["T"][0]) + t0, 3), len(r["T"]), round(r["s"], 1), round(r["colour"], 1), [round(float(g), 1) for g in r["g"]]] for r in w.groups(z) if w.hint(r)]])
    except Exception as e: return name, repr(e)[:200]
    return name, o


def main(out, procs, least, places, deps):
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True); places = [float(fractions.Fraction(x)) for x in places.split(",")]; w.clicks(np.random.default_rng(0).normal(size=w.FS * 2).astype("f4") * 1e-3)
    with Pool(int(procs)) as pool:
        for dep in deps:
            f = out / f"{dep}.json"
            if f.exists(): print(dep, "is there", flush=True); continue
            t = time.time(); H = hours(dep, int(least)); L = dict(pool.imap_unordered(look, [(n, s, places) for n, s in H], chunksize=2)); f.write_text(json.dumps(L)); good = [p for o in L.values() if not isinstance(o, str) for p in o]
            print(dep, len(H), "hours,", len(good), "pieces,", sum(isinstance(o, str) for o in L.values()), "hours failed,", sum(bool(p[3]) for p in good), "pieces with something like a call,", round(time.time() - t), "s", flush=True)


def known():
    K = {}
    for name in KNOWN:
        for r in csv.DictReader(open(HERE.parent / name)): K.setdefault(r["deployment"], []).append(float(r["clock"]))
    return {d: np.sort(v) for d, v in K.items()}


def far(t, K): return not len(K) or np.abs(K - t).min() >= APART


def join(out, looks):
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True); K = known(); every = [0, 0, 0]
    for dep in sorted({f.stem for q in looks for f in pathlib.Path(q).glob("*.json")}):
        L, T = {}, []; k = K.get(dep, np.zeros(0))
        for q in looks:
            f = pathlib.Path(q) / f"{dep}.json"
            for name, o in (json.loads(f.read_text()) if f.exists() else {}).items():
                for a, long, clicks, G in o if not isinstance(o, str) else []: G = [g for g in G if far(w.clock(name) + g[0], k)]; T += [w.clock(name) + g[0] for g in G]; L.setdefault(name, []).append([a, long, clicks, G])
        (out / f"{dep}.look.json").write_text(json.dumps(L)); T = np.sort(T); n = 1 + int((np.diff(T) >= APART).sum()) if len(T) else 0; every = [x + y for x, y in zip(every, (len(L), len(T), n))]; print(dep, len(L), "hours,", len(T), "groups far from every known call, on", n, "occasions")
    print("all:", every[0], "hours,", every[1], "groups,", every[2], "occasions")


def fresh(table, out):
    K = known(); rows = list(csv.reader(open(table))); d, c = (rows[0].index(x) for x in ("deployment", "clock")); keep = [r for r in rows[1:] if far(float(r[c]), K.get(r[d], np.zeros(0)))]
    with open(out, "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(rows[0]); W.writerows(keep)
    print(len(rows) - 1, "calls read,", len(keep), "of them 6 h and more from every known one")


if __name__ == "__main__":
    if sys.argv[1] == "look": main(*sys.argv[2:6], sys.argv[6:])
    elif sys.argv[1] == "join": join(sys.argv[2], sys.argv[3:])
    else: fresh(*sys.argv[2:4])
