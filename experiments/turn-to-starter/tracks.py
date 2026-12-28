"""The clicks of a recording from the tables of T-2986: whales of the days and recordings that count"""
import csv, gzip, pathlib
import numpy as np, pyarrow.parquet as pq

E = pathlib.Path("experiments/whale-minutes"); START = {"BLE2019-705": "20191115"}
rows = lambda p: list(csv.DictReader(gzip.open(p, "rt") if str(p).endswith("gz") else open(p)))


def unit(b, h):
    b, h = np.radians(b), np.radians(h)
    return np.stack([np.cos(h) * np.cos(b), np.cos(h) * np.sin(b), np.sin(h)], -1)


def mean(u):
    m = u.sum(0); return m / np.linalg.norm(m)


def angle(a, b):
    return np.degrees(np.arccos(np.clip(a @ b, -1, 1)))


def recordings(clicks, name):
    fit = {r["recording"] for r in rows(E / f"recordings/{name}.csv.gz") if r["fit"] and float(r["fit"]) >= 70}
    kind = {r["day"]: r["kind"] for r in rows(E / "days.csv") if r["recorder"] == name}
    slow = {(r["recording"], r["whale"]) for r in rows(E / f"whales/{name}.csv.gz") if r["interval"] and float(r["interval"]) >= 1.4}
    codas = {r["recording"] for r in rows("experiments/silent-neighbour/left-out.csv") if r["recorder"] == name}
    f = pq.ParquetFile(clicks / f"{name}.parquet"); d = f.read(columns=["recording", "second", "whale", "echo", "bearing", "height", "loud"])
    c = d["recording"].combine_chunks(); c = c if not hasattr(c, "chunks") else c.chunk(0)
    r, names = c.indices.to_numpy(), c.dictionary.to_pylist(); d = {k: d[k].to_numpy() for k in ("second", "whale", "echo", "bearing", "height", "loud")}
    cut = np.r_[0, np.flatnonzero(np.diff(r)) + 1, len(r)]
    for a, z in zip(cut[:-1], cut[1:]):
        n = names[r[a]]
        if n not in fit or kind.get(n[:8]) == "other" or n in codas or n < START.get(name, "0"): continue
        k = ~d["echo"][a:z]; w = np.nan_to_num(d["whale"][a:z].astype(float), nan=-1).astype(int)[k]
        yield n, d["second"][a:z][k].astype(float), unit(d["bearing"][a:z][k].astype(float), d["height"][a:z][k].astype(float)), w, d["loud"][a:z][k].astype(float), {int(x) for m, x in slow if m == n}, kind.get(n[:8], "")
