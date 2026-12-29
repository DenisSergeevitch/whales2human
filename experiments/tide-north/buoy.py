"""After the score, no vote: the test of tide_north.py with a tide that was measured, at buoy N01 in the Northeast Channel

    python3 buoy.py fit                                          fits the main lunar tide to the currents at each depth and writes buoy-depths.json. Fetches 60 MB from NERACOOS (numpy)
    python3 buoy.py 2022:NORTH:ERROR:SENSE 2023:... 2024:...     the same numbers as for the score. First the constants that the agent of @sergey-nechaev fitted at 98 and 102 m (../tide/tides-buoy-n01.json),
                                                                 for the two recorders of the test and for all three, then ours for each depth. True axes throughout"""

import contextlib
import csv
import io
import json
import pathlib
import sys
import urllib.request

import numpy as np
import tide_north as T

HERE = pathlib.Path(__file__).resolve().parent
DATA = "https://data.neracoos.org/erddap/tabledap/N01_doppler_currents.csvp?time,current_u,current_v,current_u_qc,current_v_qc&depth%3E={}&depth%3C={}"
DEPTHS = {"10 m": [10], "26 m": [26], "50 m": [50], "74 m": [74], "98 and 102 m": [98, 102]}
PERIODS = {"M2": T.M2, "S2": 12.0, "N2": 12.65834751, "K1": 23.93447213, "O1": 25.81933871}  # hours


def currents(depth):
    """Hours since 2020 began, and the flow towards true east and north in m/s, where the buoy's own check found no fault"""
    with urllib.request.urlopen(DATA.format(depth - 1, depth + 1), timeout=600) as r:
        rows = [q for q in csv.reader(io.TextIOWrapper(r)) if q[3:5] == ["0", "0"] and q[1] != "NaN"]
    hours = (np.array([q[0][:19] for q in rows], "datetime64[s]") - np.datetime64("2020-01-01T00:00:00")) / np.timedelta64(3600, "s")
    return hours, np.array([[float(q[1]), float(q[2])] for q in rows]) / 100


def fit():
    out = {}
    for name, depths in DEPTHS.items():
        h, flow = (np.concatenate(k) for k in zip(*map(currents, depths), strict=True))
        waves = [f(2 * np.pi * h / p) for p in PERIODS.values() for f in (np.cos, np.sin)]
        w = np.linalg.lstsq(np.stack([np.ones(len(h)), *waves], 1), flow, rcond=None)[0]
        out[name] = {"rows": len(h), **{k: {"M2": [round(float(v), 4) for v in w[1:3, i]]} for i, k in enumerate("uv")}}
        print(name, out[name])
    (HERE / "buoy-depths.json").write_text(json.dumps(out, indent=1) + "\n")


def say(name, tide, words):
    out = io.StringIO()
    T.model = lambda: tide
    with contextlib.redirect_stdout(out):
        T.score(words)
    lines = out.getvalue().split("\n")
    print(lines[0].replace("BY THE RULE", f"{name}, no vote"))
    return [q for q in lines if "interval of its own direction" in q]


if __name__ == "__main__":
    if sys.argv[1:] == ["fit"]:
        sys.exit(fit())
    two = [w for w in sys.argv[1:] if not w.startswith("2022")]
    theirs = json.loads((HERE.parent / "tide" / "tides-buoy-n01.json").read_text())
    say("buoy N01, the two recorders of the test", theirs, two)
    print("\n".join("   " + q for q in say("buoy N01, all three", theirs, sys.argv[1:])))
    for name, tide in json.loads((HERE / "buoy-depths.json").read_text()).items():
        print("\n".join("   " + q for q in say(f"buoy N01 at {name}, our fit, the two of the test", tide, two)))
