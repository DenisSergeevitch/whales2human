"""Teaches the look backwards. python3 teach41.py lists LISTS atlantic|islands; python3 teach41.py teach LISTS

lists: reads the 205 recordings of ../echo-version-4/atlantic.csv, or 73 of islands.csv (all in which version 4 stopped itself, and 60 by lot of those under 300 MB), and keeps for each the times of its sounds (about 0.8 GB).
teach: the four microphones say which lines at the US Atlantic are true. Sounds shaken by up to 40 ms give false lines, in both regions. Two steps, as in version 4: the signs, then the scale of the score, taught on scores of recordings that the first step had not seen.
"""
import csv, glob, io, json, os, pickle, sys, traceback, zlib
from multiprocessing import get_context
import numpy as np
import mended4 as m4, finder4 as f
sys.path.insert(1, str(m4.HERE.parent / "echo-version-4")); os.chdir(m4.HERE.parent / "echo-version-4")
import read4 as r, count4 as c

NULL = 103


def atlantic(q):
    j, D = q; path = f"{D}/a_{j['recorder']}_{j['stamp']}.npz"
    if os.path.exists(path): return
    import soundfile as sf
    X, fs = sf.read(io.BytesIO(r.r4.fetch(j["file"])), dtype="float32", always_2d=True); X = X.T.copy(); h = r.J.hear(X, j["recorder"], j["stamp"]); z = r.w.clicks(r.r4.up(X[0])); first = np.array([u[:4] for u in r.rs.find(z)] if len(z["t"]) >= 8 else []).reshape(-1, 4); np.savez_compressed(path, L=z["L"], t=z["t"], s=z["s"], first=first, **{"h_" + a: np.asarray(b) for a, b in h.items()})


def island(q):
    j, D = q; name, size = j["file"], int(j["bytes"]); stem = f"p_{j['deployment']}_{r.w.stamp(name)}"
    if os.path.exists(f"{D}/i_{stem}_00.npz"): return
    data, got, sha = r.rh.fetch(name, size); view = memoryview(data); far = r.w.fetch; r.w.fetch = lambda n, a, b: bytes(view[a:b]); r.w.HEAD.clear(); i = 0
    try:
        n = r.w.length(name)
        for a, b, late in r.runs(name):
            for s in np.arange(a, min(b, n) - 20, r.rs.PIECE):
                x, t0 = r.rh.cut(name, size, s, min(s + r.rs.PIECE, b, n)); z = r.w.clicks(x); first = np.array([u[:4] for u in r.rs.find(z)] if len(z["t"]) >= 8 else []).reshape(-1, 4); np.savez_compressed(f"{D}/i_{stem}_{i:02d}.npz", L=z["L"], t=z["t"], s=z["s"], first=first); i += 1
    finally: r.w.fetch = far; view.release()


def which():
    J = list(csv.DictReader(open("islands.csv"))); R = {x["recording"]: x for x in c.table("new", "islands-recordings.csv.gz")}; g = np.random.default_rng(5); k = lambda j: f"p_{j['deployment']}_{r.w.stamp(j['file'])}"; bad = [j for j in J if R[k(j)]["doubted"] not in ("0", "")]; rest = [j for j in J if j not in bad and float(R[k(j)]["bytes"]) < 3e8]; return bad + [rest[i] for i in g.permutation(len(rest))[:60]]


def one(p):
    """signs of the lines of one list with their answers (1 true, 0 false, -1 nobody can say), and of the shaken ones"""
    a = np.load(p); z = dict(L=a["L"], t=a["t"], s=a["s"].astype("f8")); name = os.path.basename(p)[:-4]
    if len(z["t"]) < 8 or len(z["L"]) / f.l.FB < 65: return None
    how = f.W["looks"][0]; F, X = m4.look(z, [tuple(u) for u in a["first"]], how, -1); N = m4.look(z, [], how, -1, NULL); h = {x[2:]: a[x] for x in a.files if x.startswith("h_")}
    if h and not len(h["t"]): return None
    y = np.full(len(F), -1)
    if h: ask, side = r.J.asker(h), r.same_side(h); A = np.array([(ask(*u[:3])[0], side(*u[:3])) for u in F]).reshape(-1, 2); y = np.where((A == 1).any(1), 1, np.where((A >= 0).any(1), 0, -1))
    return name, F, X, y, *N


def fit(X, y):
    X = np.c_[np.ones(len(X)), X]; b = np.zeros(X.shape[1])
    for _ in range(30):
        q = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30))); s = np.linalg.solve((X.T * (q * (1 - q))) @ X + np.diag(np.r_[1e-6, np.ones(len(b) - 1)]), X.T @ (y - q) - np.r_[0, b[1:]]); b += s
        if abs(s).max() < 1e-6: break
    return b


def teach(X, y): m, s = X.mean(0), X.std(0) + 1e-9; return dict(mean=m.tolist(), spread=s.tolist(), weights=fit((X - m) / s, y).tolist())
def once(F, p): O = []; [O.append(i) for i in np.argsort(-p, kind="stable") if not any(F[j][0] == F[i][0] and abs(F[j][1] - F[i][1]) < 4 for j in O)]; return np.array(O, int)


def both(Q):
    S = f.W["looks"][0]["signs"]
    def first(Q): X, y = zip(*[(np.r_[q[2][q[3] >= 0], q[5]], np.r_[q[3][q[3] >= 0] == 1, np.zeros(len(q[5]))]) for q in Q]); return teach(np.concatenate(X)[:, S].astype(float), np.concatenate(y).astype(float))
    half = [zlib.crc32(("h" + q[0]).encode()) % 2 for q in Q]; Z, y = [], []
    for b in (0, 1):
        m = first([q for q, h in zip(Q, half) if h != b])
        for q, h in zip(Q, half):
            if h == b:
                for F, X, a in ((q[1], q[2], q[3]), (q[4], q[5], np.zeros(len(q[5])))):
                    if len(F): p = np.maximum(f.chance(X[:, S].astype(float), m), -6); i = once(F, p); i = i[a[i] >= 0]; Z.append(p[i]); y.append(a[i] == 1)
    return dict(first=first(Q), second=teach(np.concatenate(Z)[:, None], np.concatenate(y).astype(float)))


if __name__ == "__main__":
    D = os.path.abspath(sys.argv[2]) if os.path.isabs(sys.argv[2]) else sys.argv[2]
    with get_context("fork").Pool(4) as pool:
        if sys.argv[1] == "lists": J = list(csv.DictReader(open("atlantic.csv"))) if sys.argv[3] == "atlantic" else which(); list(pool.imap_unordered(atlantic if sys.argv[3] == "atlantic" else island, [(j, D) for j in J])); sys.exit()
        Q = [q for q in pool.imap(one, sorted(glob.glob(D + "/*.npz"))) if q]
    W = dict(note="Weights of the look backwards. Taught on 205 recordings of the US Atlantic and 73 of Pacific islands. folds: each without the recordings with this number (mended4.fold).", folds=[both([q for q in Q if m4.fold(q[0]) != v]) for v in range(5)], all=both(Q)); (m4.HERE / "back.json").write_text(json.dumps(W, indent=1) + "\n"); print(len(Q), "lists", sum(len(q[1]) for q in Q), "lines")
