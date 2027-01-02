#!/usr/bin/env python3
"""Every sound of 8 dB or more in a recording, with its true time by the recorder's own clock: python3 trains.py LIST OUT [PROCESSES]

OUT/<deployment>_<stamp>.npz: t (unix seconds by the header of each 75 s), s (dB over the noise), low (dB, energy 3 to 16 kHz against 25 to 60 kHz; only for sounds of 18 dB or more, else nan), from, to (each stretch of sound without a rest).
Used by the judge (four.py) only, not by our echo tools.
"""
import csv, pathlib, sys, time
from multiprocessing import get_context
import numpy as np
import places_here
import read4 as r, finder4
from read_islands import runs, pieces
from look import burst
w, rh, rs = r.w, r.rh, r.rs


def one(j):
    q, out = j; name, size = q["file"], int(q["bytes"]); f = pathlib.Path(out) / f"{q['deployment']}_{w.stamp(name)}.npz"
    if f.exists(): return f.stem + " is there"
    data, got, sha = rh.fetch(name, size); view = memoryview(data); far = w.fetch; w.fetch = lambda n, a, b: bytes(view[a:b]); w.HEAD.clear(); T, S, K, A = [], [], [], []
    try:
        n = w.length(name); u0 = pieces(name)[0][1]
        for a, b, late in runs(name):
            A.append((a + late + u0, min(b, n) + late + u0))
            for s in np.arange(a, min(b, n) - 1, rs.PIECE):
                x, t0 = rh.cut(name, size, s, min(s + rs.PIECE, b, n)); z = w.clicks(x); p = 10 ** (z["k"] / 10); low = 10 * np.log10(p[:, :3].sum(1) / p[:, 4:].sum(1)); q8 = finder4.sounds(z, 8.); k = q8["s"] < 18
                t = np.r_[z["t"], q8["t"][k]] + t0; o = np.argsort(t); keep = o[~burst(t[o])]; T.append(t[keep] + late + u0); S.append(np.r_[z["s"], q8["s"][k]][keep]); K.append(np.r_[low, np.full(k.sum(), np.nan)][keep])
    finally: w.fetch = far; view.release()
    np.savez_compressed(f, t=np.concatenate(T), s=np.concatenate(S).astype("f4"), low=np.concatenate(K).astype("f4"), runs=np.array(A), sha256=sha, md5_right=got == q["md5"]); return f"{f.stem} {sum(map(len, T))} sounds, {len(A)} stretches, MD5 {'right' if got == q['md5'] else 'WRONG'}"


if __name__ == "__main__":
    pathlib.Path(sys.argv[2]).mkdir(parents=True, exist_ok=True); J = [(q, sys.argv[2]) for q in csv.DictReader(open(sys.argv[1]))]; t = time.time()
    with get_context("fork").Pool(int(sys.argv[3]) if sys.argv[3:] else 4) as p:
        for s in p.imap_unordered(one, J, 1): print(s, "|", round(time.time() - t), "s", flush=True)
