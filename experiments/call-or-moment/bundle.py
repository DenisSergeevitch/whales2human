#!/usr/bin/env python3
"""Everything the counts start from, small enough for the branch.

    python3 bundle.py pack DATA      DATA/ridges -> tables/*.csv.gz
    python3 bundle.py unpack DATA    the way back into a folder outside the repository; then score.py, fresh.py, attack.py and extra.py run as from the sound

ridges: unit, back (1: time turned round), step (15 s), bin of delay (.973 ms), way in tenths of ms/s, score in tenths; only scores of 7 and more, as every count uses them. Steps and bins are written as the difference to the row before.
halves: clicks, loud clicks and noise (dB) in every half minute. marks: groups of clicks marked as a call (s, kind 0 to 2). units: start, clock, recorder and gaps.
"""
import csv, gzip, io, json, pathlib, sys
import numpy as np
import flow as L
HERE = pathlib.Path(__file__).parent; T = HERE / "tables"; PARTS = 4


def save(name, head, rows):
    b = io.BytesIO()
    with gzip.GzipFile(fileobj=b, mode="wb", mtime=0, compresslevel=9) as g: g.write(("\n".join([",".join(head)] + [",".join(map(str, r)) for r in rows]) + "\n").encode())
    (T / name).write_bytes(b.getvalue()); print(name, len(rows), "rows", len(b.getvalue()), "bytes")


def load(name):
    with gzip.open(T / name, "rt") as f: return list(csv.reader(f))[1:]


def turn(r, lo):
    """ridges as whole numbers"""
    r = r[r[:, 3] >= 7.]; return np.stack([np.round(((r[:, 0] - lo) / L.COLUMN - L.ARM - .5) / L.EVERY), np.round(r[:, 1] / L.BIN - .5), np.round(r[:, 2] * 10), np.round(r[:, 3] * 10)], 1).astype(int)


def names(): return [f"case_{i}" for i in range(160)] + [f"pool_{r['block']}" for r in csv.DictReader(open(HERE / "pool.csv"))]


def pack(data):
    T.mkdir(exist_ok=True); U, H, M, R = [], [], [], []
    for n in names():
        z = np.load(data / "ridges" / f"{n}.npz"); lo = float(z["half"][0]); U.append([n, str(z["dep"]), float(z["zero"]), lo, len(z["half"]), json.dumps(z["holes"].tolist()).replace(",", ";")]); H += [[n if i == 0 else "", int(a), int(b), "" if np.isnan(c) else round(float(c), 4)] for i, (a, b, c) in enumerate(zip(z["clicks"], z["loud"], z["noise"]))]; M += [[n, repr(float(c[0])), int(c[5])] for c in z["codas"]]
        for back, r in ((0, z["ridges"]), (1, z["back"])):
            q = turn(r, lo); t = np.diff(q[:, 0], prepend=0); j = np.where(t == 0, np.diff(q[:, 1], prepend=0), q[:, 1]); R += [[n if i == 0 else "", back if i == 0 else "", *v] for i, v in enumerate(zip(t, j, q[:, 2], q[:, 3]))]
    save("units.csv.gz", "unit recorder clock start halves gaps".split(), U); [save(f"halves-{p}.csv.gz", "unit clicks loud noise".split(), H[p * 100000:(p + 1) * 100000]) for p in (0, 1)]; save("marks.csv.gz", "unit at kind".split(), M); k = -(-len(R) // PARTS)
    for p in range(PARTS): save(f"ridges-{p}.csv.gz", "unit back step bin way score".split(), R[p * k:(p + 1) * k])


def unpack(data):
    (data / "ridges").mkdir(parents=True, exist_ok=True); H, R = {}, {}; M = {}
    for u, *v in load("halves-0.csv.gz") + load("halves-1.csv.gz"): n = u or n; H.setdefault(n, []).append([float(x) if x else np.nan for x in v])
    for u, at, k in load("marks.csv.gz"): M.setdefault(u, []).append([float(at), 0, 0, 0, 0, int(k)])
    for p in range(PARTS):
        for u, b, *v in load(f"ridges-{p}.csv.gz"):
            if u: key = (u, b)
            R.setdefault(key, []).append(v)
    for n, dep, clock, lo, m, gaps in load("units.csv.gz"):
        h = np.array(H[n]); lo = float(lo); o = []; assert len(h) == int(m)
        for b in "01":
            q = np.array(R.get((n, b), []), int).reshape(-1, 4); t = np.cumsum(q[:, 0]); s = np.r_[True, q[1:, 0] != 0] if len(q) else np.zeros(0, bool); c = np.cumsum(q[:, 1]); k = np.maximum.accumulate(np.where(s, np.arange(len(q)), 0)); j = c - c[k] + q[k, 1]; o.append(np.stack([L.centre(t) + lo, (j + .5) * L.BIN, (q[:, 2] / 10).astype("f4"), q[:, 3] / 10], 1))
        np.savez_compressed(data / "ridges" / f"{n}.npz", ridges=o[0], back=o[1], holes=np.array(json.loads(gaps.replace(";", ","))).reshape(-1, 2), clicks=h[:, 0].astype(int), loud=h[:, 1].astype(int), noise=h[:, 2], half=lo + 30. * np.arange(len(h)), codas=np.array(M.get(n, [])).reshape(-1, 6), dep=dep, zero=float(clock))
    with open(data / "cases.csv", "w") as f:
        W = csv.writer(f); W.writerow("set encounter deployment kind clock".split())
        for s in ("known", "new"): W.writerows([s, r["encounter"], r["deployment"], r["kind"], float(r["clock"])] for r in csv.DictReader(open(HERE.parent / "group-turns" / s / "encounters.csv")))
    (data / "cards-key.csv").write_bytes((HERE / "cards-key.csv").read_bytes()); print(len(names()), "units unpacked")


if __name__ == "__main__": {"pack": pack, "unpack": unpack}[sys.argv[1]](pathlib.Path(sys.argv[2]))
