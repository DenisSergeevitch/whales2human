"""Extract a batch of the exact archived S09 bottom files. No downloads."""

import csv, hashlib, sys, json, tempfile
from pathlib import Path
import numpy as np
import yaml

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import protocol as p

root = Path(sys.argv[1])
(root / "data").mkdir(parents=True, exist_ok=True)


def verify(path, digest):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"Unexpected checksum for {path.name}")


meta_path = Path(sys.argv[2])
verify(meta_path, "7bb04fd3759ca1def67baaa49d4bcc43a0a41756ec34e595145c6fff6bf43e4a")
meta = yaml.safe_load(meta_path.read_bytes())["hydrophones"]


def save_geometry(path, table, aligned):
    # Keep delay observations independently of acoustic descriptors for trajectory audits.
    geometry = root / "geometry"
    geometry.mkdir(exist_ok=True)
    records = []
    for row, g in zip(table, aligned, strict=True):
        if row[9] >= 0.3:
            continue
        a = min(g)
        x, b, c = [g[k][0] for k in range(a, a + 3)]
        records.append(
            [
                float(row[0]),
                row[1],
                float(row[6]),
                (x + p.when(path.name) - row[0]).round(6).tolist(),
                (1000 * np.column_stack((b - x, c - x))).round(4).tolist(),
            ]
        )
    with tempfile.NamedTemporaryFile(mode="w", dir=geometry, delete=False) as tmp:
        json.dump(records, tmp, allow_nan=False)
    Path(tmp.name).replace(geometry / (path.name + ".json"))


def bottom(path):
    p.STRONG = -np.inf
    d = p.clicks(path)
    assert d["seconds"] == 600
    cuts, aligned = [], []
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        np.savez(Path(tmp) / (path.name[:20] + ".npz"), **d)
        table = p.rows(path.name, tmp, meta, cuts, aligned)
    save_geometry(path, table, aligned)
    fixes = []
    for h in p.NAMES:
        m = meta[h]["time_mapping"]
        u, s = (
            np.array([p.stamp(x) for x in m[k]])
            for k in ("measurement_utc_times", "measurement_sampling_times")
        )
        zero = p.stamp(m["reference_time"])
        fixes.append(
            np.interp(
                p.when(path.name) + 300,
                u,
                u - zero - np.polyval(m["polynomial_coefficients"], s - zero),
            )
        )
    for row, w, g in zip(table, cuts, aligned, strict=True):
        x = dict(zip(p.HEAD, row))
        if x["share"] >= 0.3:
            continue
        views = {}
        for h, (t, idx) in g.items():
            raw = d[f"t{h}"] + fixes[h]
            ix = np.searchsorted(raw, t[idx])
            assert np.all(raw[ix] == t[idx])
            if len(ix) != len(w[h]) or np.any(np.diff(ix) <= 0):
                continue
            views[h] = (w[h], d[f"a{h}"][ix, :2], idx, len(t))
        yield x["time"], x["site"], x["way"], views


def extract(path):
    target = root / "data" / (path.name + ".npz")
    rows = []
    arrays = {}
    total = weak = 0
    for epoch, site, way, views in bottom(path):
        meta = {}
        for h, (w, level, ix, n) in views.items():
            if len(w) < 6:
                continue
            strong = level[:, 0] - level[:, 1] >= 18
            ref, q = p.spacing(w[strong])
            spec = np.log(
                abs(np.fft.rfft(w.astype("f") * p.TAPER, 4096, axis=1)[:, p.BAND]) ** 2
                + 1e-9
            )
            # Lag spacing 0.06 ms, retain complex values for coherent pooling.
            z = (spec - spec.mean(1, keepdims=True)) @ p.WAVE[:, 50:376:3]
            z /= np.sqrt(np.mean(abs(z) ** 2, axis=1, keepdims=True)) + 1e-9
            z *= np.minimum(1, 2 / np.maximum(abs(z), 1e-9))
            key = f"r{len(rows)}_{h}"
            arrays[key] = np.column_stack([level, ix >= n // 2, z.real, z.imag]).astype(
                "f2"
            )
            meta[str(h)] = [key, float(ref) if np.isfinite(ref) else None, float(q)]
            total += len(w)
            weak += int((~strong).sum())
        if meta:
            rows.append(
                [float(epoch), site, float(way) if way is not None else None, meta]
            )
    with tempfile.NamedTemporaryFile(dir=root, delete=False) as t:
        np.savez_compressed(t, rows=json.dumps(rows, allow_nan=False), **arrays)
    Path(t.name).replace(target)
    print(path.name, len(rows), total, weak, flush=True)


with (here / "files.csv").open() as stream:
    digests = {r["file"]: r["sha256"] for r in csv.DictReader(stream)}
if not sys.argv[3:]:
    raise ValueError("Pass raw FLAC files after the cache directory and YAML")
for name in sys.argv[3:]:
    path = Path(name)
    verify(path, digests[path.name])
    extract(path)
