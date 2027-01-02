"""The station file of GoMOFS gives currents along the axes of the model's grid, not towards east and north. ../tide/tides.json took them for east and north.

    python3 axes.py                    turns ../tide/tides.json by the angle in the station file (h5py, 8 MB over the web) and writes ../tide/tides-true.json,
                                       and ../tide/tides-fields.json from our second table
    python3 axes.py check              the same tide from our second table, currents.csv.gz, read from the fields files and turned there. No web"""
import csv
import gzip
import io
import json
import sys
import urllib.request
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tide"))
import water as W                                                                     # noqa: E402

NAME = "2025/01/01/gomofs.t00z.20250101.stations.nowcast.nc"


def ellipse(t):
    """long axis in degrees true, its size, short over long (minus: clockwise), hours after the crest of M2 in our count"""
    u, v = (complex(t[k]["M2"][0], -t[k]["M2"][1]) for k in "uv")
    p, m = (u + 1j * v) / 2, (np.conj(u) + 1j * np.conj(v)) / 2
    return f"long axis {(90 - np.degrees(np.angle(p) + np.angle(m)) / 2) % 180:.0f} degrees true, {abs(p) + abs(m):.2f} m/s, short over long {(abs(p) - abs(m)) / (abs(p) + abs(m)):+.2f}, strongest at {(np.angle(m) - np.angle(p)) / 2 % np.pi / 2 / np.pi * W.HOURS['M2']:.2f} h"


def second(kind="mean"):
    r = [x for x in csv.DictReader(gzip.open(HERE / "currents.csv.gz", "rt")) if x["place"] == "entrance"]
    t = np.array([(np.datetime64(x["time"]) - np.datetime64("2020-01-01")) / np.timedelta64(1, "h") for x in r])
    X = np.column_stack([np.ones(len(t))] + [g(2 * np.pi * t / p) for p in W.HOURS.values() for g in (np.cos, np.sin)])
    out = {}
    for u, n in (("u", "east"), ("v", "north")):
        b = np.linalg.lstsq(X, np.array([float(x[f"{kind}_{n}"]) for x in r]), rcond=None)[0]
        out[u] = {"steady": b[0], **{k: [b[1 + 2 * i], b[2 + 2 * i]] for i, k in enumerate(W.HOURS)}}
    return out


if __name__ == "__main__":
    old = json.load(open(HERE.parent / "tide" / "tides.json"))
    print("axes of the grid taken for east and north:", ellipse(old))
    if sys.argv[1:] != ["check"]:
        import h5py

        with h5py.File(io.BytesIO(urllib.request.urlopen(W.BASE + NAME, timeout=120).read())) as f:
            a, note = float(f["angle"][W.K]), f["angle"].attrs["long_name"]
        print(f"{note.decode() if isinstance(note, bytes) else note} at station {W.K}: {np.degrees(a):.2f} degrees")
        new = {"u": dict(old["u"]), "v": dict(old["v"])}
        for k in ("steady", *W.HOURS):
            u, v = np.array(old["u"][k]), np.array(old["v"][k])
            new["u"][k], new["v"][k] = (np.cos(a) * u - np.sin(a) * v).tolist(), (np.sin(a) * u + np.cos(a) * v).tolist()
        for k in "uv":
            new[k].pop("share", None)
        json.dump(new, open(HERE.parent / "tide" / "tides-true.json", "w"), indent=1)
        json.dump(second(), open(HERE.parent / "tide" / "tides-fields.json", "w"), indent=1)
    print("turned to true east and north:            ", ellipse(json.load(open(HERE.parent / "tide" / "tides-true.json"))))
    print("second table, mean of 100 to 200 m:       ", ellipse(second()))
    print("second table, strongest level:            ", ellipse(second("top")))
    for n in ("tides-necofs", "tides-necofs-bottom"):
        print(f"{n}:".ljust(42), ellipse(json.load(open(HERE.parent / "tide" / f"{n}.json"))))
