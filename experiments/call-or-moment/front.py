#!/usr/bin/env python3
"""From the public recordings to what every count starts from. One output file for each hourly recording.

    python3 front.py LIST OUT [PROCESSES]     LIST: csv with a column "file" (name below the folder of the archive)

OUT/<name>.npz holds
  env    our own envelope: sound of 3 to 20 kHz, energy in steps of 12/49342 s (.2432 ms), dB over the noise of the last and next 2.5 s, in quarter dB, 0 to 255
  noise  that noise in dB, one value for 300 steps
  ct, cs times and levels of clicks, cg groups that may be a coda (time, clicks, level, colour, sum of the first four gaps, kind), by the finder of T-2871 with its sum mended (T-3248)
The envelope is ours and uses nothing of that finder. The coda groups are deliberately the same as in T-4386, so that "a coda" means the same for cases and controls.
"""
import csv, hashlib, io, json, pathlib, sys, time, urllib.request
from concurrent.futures import ProcessPoolExecutor, as_completed
import multiprocessing as mp
import numpy as np, soundfile as sf
from scipy.ndimage import median_filter
from scipy.signal import butter, firwin, sosfilt
REPO = pathlib.Path("/home/user/whales2human") if not (pathlib.Path(__file__).resolve().parents[1] / "gulf-mended").exists() else pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(REPO / "experiments/gulf-mended"), str(REPO / "experiments/gulf-fast-start")]
import mended, whale as w
w._energy = mended.right

FS, Q, STEP = 197368, 4, 12
F4 = FS // Q; RATE = F4 / STEP                                   # steps in a second, 4111.8
THIN = firwin(64, 21000, fs=FS).astype("f4"); BAND = butter(4, (3000, 20000), btype="band", fs=F4, output="sos").astype("f4")
CHUNK, EDGE = 300, 3                                             # s
HOP = 300


def envelope(x):
    """x at 197,368 Hz -> quarter dB over the noise, and the noise in dB."""
    y = w._thin(np.concatenate([np.zeros(30, "f4"), x, np.zeros(30, "f4")]), THIN, Q); y = sosfilt(BAND, y); n = len(y) // STEP * STEP
    e = 10 * np.log10(np.square(y[:n]).reshape(-1, STEP).mean(1) + 1e-16)
    m = len(e) // HOP; q = np.median(e[:m * HOP].reshape(m, HOP), 1); q = median_filter(q, 69, mode="nearest")
    b = np.interp(np.arange(len(e)), np.arange(m) * HOP + HOP / 2, q)
    return np.clip(np.round(4 * (e - b)), 0, 255).astype("u1"), q.astype("f4")


def get(name):
    for k in range(6):
        try:
            with urllib.request.urlopen(w.BUCKET + name, timeout=120) as r: n = int(r.headers["Content-Length"]); d = r.read()
            if len(d) == n: return d
        except Exception as e: err = e
        time.sleep(2 * k + 1)
    raise RuntimeError(f"{name}: not read")


def one(job):
    name, out = job; f = pathlib.Path(out) / (name.replace("/", "__") + ".npz")
    if f.exists(): return name, "there"
    d = get(name); md5 = hashlib.md5(d).hexdigest(); size = len(d); E, N, T, S, G = [], [], [], [], []; n = CHUNK * FS // (Q * STEP * HOP) * (Q * STEP * HOP); e = EDGE * FS // (Q * STEP * HOP) * (Q * STEP * HOP)
    with sf.SoundFile(io.BytesIO(d)) as s:
        assert s.samplerate == FS and s.channels == 1, (name, s.samplerate, s.channels)
        total = s.frames; at = 0
        while at < total - FS:
            a, b = max(0, at - e), min(total, at + n + e); s.seek(a); x = s.read(b - a, dtype="float32"); v, q = envelope(x); k = (at - a) // (Q * STEP); m = (min(total, at + n) - at) // (Q * STEP)
            E.append(v[k:k + m]); N.append(q[k // HOP:(k + m) // HOP]); z = w.clicks(x); lo, hi = at / FS, min(total, at + n) / FS; t = z["t"] + a / FS; j = (t >= lo) & (t < hi); T.append(t[j]); S.append(z["s"][j])
            for r in w.groups(z):
                u = r["T"][0] + a / FS
                if lo <= u < hi and w.hint(r): G.append([u, len(r["g"]) + 1, r["s"], r["colour"], r["g"][:4].sum(), {"": 0, "fast": 1, "slower": 2}[w.kind(r)], *np.r_[r["g"], np.zeros(20)][:12]])
            at += n
    h = f.with_name("half_" + f.name); np.savez_compressed(h, env=np.concatenate(E), noise=np.concatenate(N), ct=np.concatenate(T).astype("f8"), cs=np.concatenate(S).astype("f4"), cg=np.array(G, "f8").reshape(-1, 18), long=total / FS, meta=json.dumps(dict(md5=md5, size=size))); h.replace(f)
    return name, "done"


def main(path, out, procs=4):
    pathlib.Path(out).mkdir(parents=True, exist_ok=True); J = [(n, out) for n in dict.fromkeys(r["file"] for r in csv.DictReader(open(path)))]; bad = []; t = time.time()
    with ProcessPoolExecutor(int(procs), mp_context=mp.get_context("fork")) as p:
        F = {p.submit(one, j): j[0] for j in J}
        for n, f in enumerate(as_completed(F)):
            try: f.result()
            except Exception as e: bad.append((F[f], repr(e)[:200])); print("BAD", *bad[-1], flush=True)
            if n % 50 == 49: print(n + 1, "of", len(J), round(time.time() - t), "s", flush=True)
    print(len(J), "recordings,", len(bad), "failed", flush=True)


if __name__ == "__main__": main(*sys.argv[1:])
