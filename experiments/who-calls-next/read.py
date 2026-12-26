#!/usr/bin/env python3
"""Reads the sound at full quality where a copy at 10 kHz had shown calls, and finds the calls by the rules of ../deep-callers.

    python3 read.py OUT PROCESSES [deployment ...]      in the folder of work.py. Without a name all of recorders.csv, in its order

Starts from the four-minute stretches of seeds.csv. While a stretch holds something like a call (a hint), the stretches on both sides are read too, also across files.
OUT/deployment.calls.csv   the calls          OUT/deployment.read.csv    every stretch that was read, with its number of hints
OUT/deployment.alone.csv   whales that click alone (rule D)          OUT/keep/deployment/   clicks up to 4 s from a call, no sound
"""
import csv, pathlib, sys, time
import numpy as np
from multiprocessing import Pool
import alone
import rests as q
import whale as w

STEP, BEFORE, AFTER, NEAR, RATE = 240., 2., 7., 4., 50000.          # s, s, s, s, thinned samples a second
HERE = pathlib.Path(__file__).resolve().parent
KEEP = None


def keep(path, z, t0, T):
    """The clicks up to 4 s from a call, as scan.py keeps all of them. The level curve is 0 elsewhere."""
    t = z["t"]; near = np.zeros(len(t), bool); L = np.zeros_like(z["L"]); [near.__setitem__((t > a[0] - NEAR) & (t < a[-1] + NEAR), True) for a in T]
    for a in T: i, j = max(0, int((a[0] - NEAR) * w.FB)), int((a[-1] + NEAR) * w.FB); L[i:j] = z["L"][i:j]
    path.parent.mkdir(parents=True, exist_ok=True); np.savez_compressed(path, t0=t0, L=L, **{k: v[near] for k, v in z.items() if k != "L"})


def part(z, k): return {n: z[n][k] for n in ("t", "s", "w")}


def read(a):
    dep, name, size, tile, out = a; b0 = tile * STEP
    try:
        total = w.length(name); b1 = min(total, b0 + STEP)
        if b1 - b0 < 1: return name, tile, 0, 0, [], []
        P = q.pieces(name); J = q.rests(P); x, t0 = w.sound(name, size, max(0., b0 - BEFORE), min(total, b1 + AFTER)); z = w.clicks(x); R = [r for r in w.groups(z) if b0 <= r["T"][0] + t0 < b1 and not q.across(J, r["T"][0] + t0, r["T"][-1] + t0)]; C = [(r, w.kind(r)) for r in R]; C = [(r, k) for r, k in C if k]
        if C: keep(pathlib.Path(out) / "keep" / dep / f"{w.stamp(name)}_{tile:02d}.npz", z, t0, [r["T"] for r, _ in C])
        return name, tile, round(b1 - b0, 1), sum(w.hint(r) for r in R), [dict(file=w.stamp(name), start=float(r["T"][0]) + t0, clock=q.when(P, float(r["T"][0]) + t0), kind=k, clicks=len(r["T"]), gaps=" ".join(f"{g:.1f}" for g in r["g"]), level=round(float(r["s"]), 1), colour=round(float(r["colour"]), 1)) for r, k in C], [a for i in range(len(J) + 1) for a in alone.alone(part(z, np.searchsorted(J - t0, z["t"], "right") == i), RATE)]
    except Exception as e: return name, tile, -1, 0, repr(e)[:200], []


def main(out, procs, deps):
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True); w.clicks(np.random.default_rng(0).normal(size=w.FS * 2).astype("f4") * 1e-3); S = {}
    for r in csv.DictReader(open(HERE / "seeds.csv")): S.setdefault(r["deployment"], []).append(float(r["clock"]))
    with Pool(int(procs)) as pool:
        for d in deps or [r["deployment"] for r in csv.DictReader(open(HERE / "recorders.csv"))]:
            if (out / f"{d}.read.csv").exists(): continue
            t = time.time(); F = w.recordings(d); c = np.array([w.clock(n) for n, _, _ in F]); at = {n: i for i, (n, _, _) in enumerate(F)}; seen, calls, own, lost, todo = {}, [], [], [], set()
            I = np.searchsorted(c, S[d], "right") - 1; N = sorted({int(i) for i in I if i >= 0}); Q = dict(zip(N, pool.imap(q.pieces, [F[i][0] for i in N], chunksize=2))); away = 0
            for u, i in zip(S[d], I):
                if i < 0: away += 1; continue
                P = Q[int(i)]; k = max(0, int(np.searchsorted(P[:-1, 1], u, "right")) - 1); s = P[k, 0] + u - P[k, 1]
                if s < P[k + 1, 0] + 1: todo.add((int(i), int(min(s, P[k + 1, 0] - .01) // STEP)))
                else: away += 1
            print(time.strftime("%H:%M:%S", time.gmtime()), d, len(F), "files,", len(S[d]), "seeds in", len(todo), "stretches,", away, "seeds without sound,", sum(len(q.rests(P)) > 0 for P in Q.values()), "of", len(Q), "files with rests", flush=True)
            while todo:
                more = set()
                for n, k, sec, h, C, A in pool.imap_unordered(read, [(d, F[i][0], F[i][1], k, str(out)) for i, k in sorted(todo)]):
                    i = at[n]; seen[i, k] = sec, h; own += [(w.stamp(n), k, *a) for a in A]
                    if isinstance(C, str): lost.append((n, k, C)); continue
                    calls += C
                    if h:
                        if k: more.add((i, k - 1))
                        elif i: more.add((i - 1, int(np.ceil(w.length(F[i - 1][0]) / STEP)) - 1))
                        more.add((i, k + 1) if (k + 1) * STEP < w.length(n) else (i + 1, 0))
                todo = {x for x in more if x not in seen and 0 <= x[0] < len(F)}
            def table(name, head, rows):
                with open(out / f"{d}.{name}.csv", "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(head); W.writerows(rows)
            table("calls", "deployment file start clock kind clicks gaps level colour".split(), [(d, r["file"], f"{r['start']:.4f}", f"{r['clock']:.3f}", r["kind"], r["clicks"], r["gaps"], r["level"], r["colour"]) for r in sorted(calls, key=lambda r: (r["file"], r["start"]))])
            table("alone", alone.HEAD, [(d, *a) for a in sorted(own)]); table("read", "deployment file stretch seconds hints".split(), [(d, F[i][0], k, *v) for (i, k), v in sorted(seen.items())])
            print(time.strftime("%H:%M:%S", time.gmtime()), d, len(seen), "stretches,", len(lost), "failed,", len(calls), "calls,", round(time.time() - t), "s", lost[:2], flush=True)


if __name__ == "__main__": main(sys.argv[1], sys.argv[2], sys.argv[3:])
