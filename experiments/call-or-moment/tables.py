#!/usr/bin/env python3
"""From the kept envelopes to one table of ridges for every case and every block of the pool.

    python3 tables.py case|pool DATA      DATA/ridges/case_<n>.npz or pool_<n>.npz, clock in s from the call (case) or from the start of the middle recording (pool)
"""
import csv, pathlib, sys
from multiprocessing import get_context
import numpy as np
import flow as L
from front import w
DEPTH = {"dep02_s1": 1413, "dep02_s3": 712, "dep02_s6": 685, "dep02_s7": 440, "dep02_s9_2": 1067, "dep03_s1": 2148, "dep03_s3": 1375, "dep03_s6": 685, "dep03_s7": 440, "dep03_s9": 1526, "dep04_s3": 1375, "dep04_s6": 685, "dep04_s7": 440, "dep04_s9": 1526, "dep01_s1": 1413, "dep01_s3": 712, "dep01_s7": 440, "dep01_s6": 685}
LEASTS = 5.5


def one(job):
    name, dep, zero, files, lo, hi, data = job; out = data / "ridges" / f"{name}.npz"
    if out.exists(): return 0
    paths = [data / "env" / (f.replace("/", "__") + ".npz") for f in files]
    if not all(p.exists() for p in paths): return 1
    n = int((hi - lo) * L.RATE) + 1; E = np.zeros(n, "u1"); have = np.zeros(n, bool); T, S, G, N = [], [], [], []
    for f, p in zip(files, paths):
        z = np.load(p); c = w.clock(f) - zero; i = int(round((c - lo) * L.RATE)); a, b = max(0, -i), min(len(z["env"]), n - i)
        if b > a: E[i + a:i + b] = z["env"][a:b]; have[i + a:i + b] = True
        T.append(z["ct"] + c); S.append(z["cs"]); g = z["cg"].copy(); g[:, 0] += c; G.append(g); k = np.arange(len(z["noise"])) * 300 / L.RATE + c; N.append(np.stack([k, z["noise"]], 1))
    last = w.window(DEPTH[dep]); r = L.lines(E, last, least=LEASTS); q = L.lines(E, last, True, least=LEASTS); r[:, 0] += lo; q[:, 0] += lo
    d = np.diff(np.r_[1, have.astype(np.int8), 1]); holes = np.stack([np.flatnonzero(d == -1), np.flatnonzero(d == 1)], 1) / L.RATE + lo; holes = holes[holes[:, 1] - holes[:, 0] > 5.]
    t, s = np.concatenate(T), np.concatenate(S); k = (t >= lo) & (t < hi); N = np.concatenate(N); h = np.arange(lo, hi + 1, 30.)
    b = np.digitize(N[:, 0], h) - 1; noise = np.array([np.median(N[b == i, 1]) if (b == i).any() else np.nan for i in range(len(h) - 1)])
    G = np.concatenate(G); np.savez_compressed(out, ridges=r, back=q, holes=holes, clicks=np.histogram(t[k], h)[0], loud=np.histogram(t[k & (s >= 26)], h)[0], noise=noise, half=h[:-1], codas=G[(G[:, 0] >= lo) & (G[:, 0] < hi)], dep=dep, zero=zero)
    return 0


def jobs(kind, data):
    if kind == "case":
        A = {}
        for r in csv.DictReader(open(data / "all.csv")): A.setdefault(r["deployment"], []).append((float(r["clock"]), r["file"]))
        for n, r in enumerate(csv.DictReader(open(data / "cases.csv"))): c = float(r["clock"]); yield f"case_{n}", r["deployment"], c, [f for t, f in A[r["deployment"]] if t < c + 74 * 60 and t + 3600 > c - 70 * 60], -4080., 4320., data
    else:
        for r in csv.DictReader(open(data / "pool.csv")): f = [r["before"], r["middle"], r["after"]]; z = w.clock(f[1]); yield f"pool_{r['block']}", r["deployment"], z, f, w.clock(f[0]) - z, w.clock(f[2]) - z + 3599., data


if __name__ == "__main__":
    data = pathlib.Path(sys.argv[2]); (data / "ridges").mkdir(exist_ok=True); J = list(jobs(sys.argv[1], data))
    with get_context("fork").Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 4) as p: m = p.map(one, J, chunksize=1)
    print(len(J), sys.argv[1], "missing sound:", sum(m))
