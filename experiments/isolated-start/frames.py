"""Post-score correction to express both tables in the older published frame."""
from hashlib import sha256
from pathlib import Path
import csv
import io
import json
import runpy
import sys
import numpy as np

audit = runpy.run_path(str(Path(__file__).with_name("audit.py")))


def read(path, digest):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if sha256(data).hexdigest() != digest:
        raise ValueError(path.name)
    return data.decode()


def correction(path):
    rows = csv.DictReader(io.StringIO(read(path,
        "5c5d41b30872180a477bbbc8db9d0e9bf4c495c75f937faf2fc815b2bcb0b12e")))
    records = {r["recorder"]:r for r in rows if r["recorder"] in ("2022","2023","2024")}
    early = json.loads(read(Path("experiments/slow-listeners/array.json"),
        "4013ffa398d70a07ba42b07fdb3ceb2764e8d9285e17cd279e487bb7e8d50ab1"))
    # The nominal basis is defined in experiments/adeon/lander.py.
    basis = np.array([[1,1,1], [1,-1,-1], [-1,1,-1], [-1,-1,1]])*.589/(2*np.sqrt(2))

    def transform(year, vectors):
        row = records[str(year)]
        corner = int(row["corner"])-1
        ends = [h for h in (1, 2, 3) if h != corner]+[0]
        lengths = [float(row[key])/100 for key in ("x_cm", "y_cm", "up_cm")]
        source = (basis[ends]-basis[corner])/np.array(lengths)[:,None]
        target = np.array(early[str(year)]["T"])
        axis = np.array(early[str(year)]["up"])
        a = np.cross(axis, [1,0,0] if abs(axis[0]) < .9 else [0,1,0])
        a /= np.linalg.norm(a)
        b = np.cross(axis, a)
        v = (target @ np.linalg.inv(source)) @ vectors
        norm = np.linalg.norm(v, axis=0)
        unit = v/np.maximum(norm, 1e-10)
        bearing = np.degrees(np.arctan2(unit.T @ b, unit.T @ a))
        # Direct linear solve and explicit projection for a systematic subset.
        x = vectors[:, ::1000]
        raw = np.linalg.solve(source, x)
        np.testing.assert_allclose(source @ raw, x, atol=1e-10)
        alt = raw.T @ target.T
        np.testing.assert_allclose(np.sqrt((alt*alt).sum(1)), norm[::1000], atol=1e-10)
        z = (alt*a).sum(1) + 1j*(alt*b).sum(1)
        ok = abs(z) > 1e-8
        delta = np.angle(z[ok], deg=True)-bearing[::1000][ok]
        assert np.max(abs((delta+180)%360-180)) < 1e-7
        print(year, "linear solve and projection checks", sum(ok))
        return norm, bearing
    return transform


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("assertions required")
    audit["run"](Path(sys.argv[1]), correction(Path(sys.argv[2])))
