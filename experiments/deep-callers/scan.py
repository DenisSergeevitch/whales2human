#!/usr/bin/env python3
"""../gulf-fast-start/scan.py for files of any length. Look into every file of a deployment, read on wherever something like a call turns up, and measure the calls. Prints counts only.

    python3 scan.py OUT PROCESSES deployment [deployment ...]        KEEP=folder also keeps levels and clicks of what was read

OUT/deployment.look.json   groups in four pieces of 2.5 MB (about 18 s) of each file of 37.5 minutes
OUT/deployment.calls.json  every stretch of four minutes that was read, and every call in it with its echo
"""
import csv, json, os, pathlib, sys, time
import numpy as np
from multiprocessing import Pool
import whale as w

PIECE, PLACES = 2_500_000, (0, .25, .5, .75)
STEP, BEFORE, AFTER = 240., 2., 7.
KEEP = os.environ.get("KEEP")
DEPTH = {r["deployment"]: float(r["depth_m"]) for r in csv.DictReader(open(pathlib.Path(__file__).with_name("deployments.csv")))}


def look(a):
    name, size = a; o = []
    try:
        if w.silent(name): return name, o
        for q in PLACES:
            at = int(size * q)
            if at and size - at < PIECE / 4: continue
            x, t0 = w.decode(w.fetch(name, at, min(size, at + PIECE)), name, at == 0)
            if len(x) < w.FS: continue
            z = w.clicks(x); o.append([round(t0, 2), round(len(x) / w.FS, 2), len(z["t"]), [[round(float(r["T"][0]) + t0, 3), len(r["T"]), round(r["s"], 1), round(r["colour"], 1), [round(float(g), 1) for g in r["g"]]] for r in w.groups(z) if w.hint(r)]])
    except Exception as e: return name, repr(e)[:200]
    return name, o


def read(a):
    """Four minutes, with what lies just before and after: number of hints, calls."""
    dep, name, size, tile = a; b0 = tile * STEP
    try:
        total = w.length(name); b1 = min(total, b0 + STEP)
        if b1 - b0 < 1: return name, tile, 0, 0, []
        x, t0 = w.sound(name, size, max(0., b0 - BEFORE), min(total, b1 + AFTER)); z = w.clicks(x); z["t"] = z["t"]; R = [r for r in w.groups(z) if b0 <= r["T"][0] + t0 < b1]; C = []; last = w.window(DEPTH[dep] - 10)
        for r in R:
            k = w.kind(r)
            if not k: continue
            T, s = r["T"], r["s"]; e = w.echo(z, T, s, last); near = lambda d: int(((((z["t"] > T[0] - d) & (z["t"] < T[0] - .02)) | ((z["t"] > T[-1] + .02) & (z["t"] < T[-1] + d))) & (z["s"] > s - 10)).sum())
            C.append(dict(file=name, start=round(float(T[0]) + t0, 4), kind=k, clicks=len(T), gaps=[round(float(g), 1) for g in r["g"]], first4=round(float(r["g"][:4].sum()), 1), level=round(s, 1), colour=round(r["colour"], 1), crowd=near(1.5), **e))
        if KEEP:
            p = pathlib.Path(KEEP) / dep; p.mkdir(parents=True, exist_ok=True); np.savez(p / f"{w.stamp(name)}_{tile:02d}.npz", t0=t0, **z)
        return name, tile, round(b1 - b0, 1), sum(w.hint(r) for r in R), C
    except Exception as e: return name, tile, -1, 0, repr(e)[:200]


def main(out, procs, deps):
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True); w.clicks(np.random.default_rng(0).normal(size=w.FS * 2).astype("f4") * 1e-3)
    with Pool(procs) as pool:
        for dep in deps:
            t = time.time(); F = w.recordings(dep); f = out / f"{dep}.look.json"
            if f.exists(): L = json.loads(f.read_text())
            else:
                half = out / f"{dep}.look.half.json"; L = json.loads(half.read_text()) if half.exists() else {}      # so that a stopped run can go on
                for n, o in pool.imap_unordered(look, [(n, s) for n, s, _ in F if n not in L], chunksize=2):
                    L[n] = o
                    if len(L) % 500 == 0: print(dep, len(L), "of", len(F), round(time.time() - t), "s", flush=True); half.write_text(json.dumps(L))
                f.write_text(json.dumps(L)); half.unlink(missing_ok=True)
            lost = [n for n, o in L.items() if isinstance(o, str)]; at = {n: i for i, (n, s, _) in enumerate(F)}; end = {}; todo = set(); seen = {}; hints = 0
            for n, o in L.items():
                for p in o if not isinstance(o, str) else []:
                    for g in p[3]: hints += 1; todo.add((at[n], int(g[0] // STEP)))
            print(dep, len(F), "hours looked into,", len(lost), "failed,", hints, "groups,", len(todo), "places,", round(time.time() - t), "s", flush=True); calls = []
            while todo:
                more = set()
                for n, tile, sec, h, C in pool.imap_unordered(read, [(dep, F[i][0], F[i][1], k) for i, k in sorted(todo)]):
                    seen[at[n], tile] = [sec, h]
                    if isinstance(C, str): lost.append([n, tile, C]); continue
                    calls += C
                    if h:
                        i = at[n]; end[i] = w.length(n)
                        if tile: more.add((i, tile - 1))
                        elif i: end[i - 1] = w.length(F[i - 1][0]); more.add((i - 1, int(np.ceil(end[i - 1] / STEP)) - 1))
                        more.add((i, tile + 1) if (tile + 1) * STEP < end[i] else (i + 1, 0))
                todo = {x for x in more if x not in seen and 0 <= x[0] < len(F)}
            (out / f"{dep}.calls.json").write_text(json.dumps(dict(deployment=dep, hours=len(F), lost=lost, read=[[F[i][0], k, *v] for (i, k), v in sorted(seen.items())], calls=sorted(calls, key=lambda c: (c["file"], c["start"])))))
            print(dep, len(seen), "stretches read,", sum(v[0] < 0 for v in seen.values()), "failed,", len(calls), "calls,", round(time.time() - t), "s", flush=True)


if __name__ == "__main__": main(sys.argv[1], int(sys.argv[2]), sys.argv[3:])
