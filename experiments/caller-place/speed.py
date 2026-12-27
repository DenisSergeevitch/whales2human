"""The mean speed of sound east of Blake Escarpment, from Argo floats: python3 speed.py. Writes speed.txt (depth m, m/s) and floats.csv, the profiles used.

Argo data are free. https://doi.org/10.17882/42182, taken from Argovis (https://argovis.colorado.edu) on 26 December 2026. Later corrections of the floats can move the last digit."""

import csv
import json
import pathlib
import urllib.request

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
AREA = [[-79.5, 28], [-76.5, 28], [-76.5, 30.5], [-79.5, 30.5], [-79.5, 28]]  # the recorders lie at 29.25 N, 78.35 W
URL = "https://argovis-api.colorado.edu/argo?startDate=2018-11-01T00:00:00Z&endDate=2020-12-31T00:00:00Z&data=pressure,temperature,salinity&polygon="
DEPTHS = np.array([5, 10, 20, 50, 100, 150, 200, 300, 400, 500, 600, 700, 800, 868.0])


def speed(t, s, z):
    """Mackenzie 1981, https://doi.org/10.1121/1.386920"""
    return (
        1448.96
        + 4.591 * t
        - 5.304e-2 * t**2
        + 2.374e-4 * t**3
        + 1.340 * (s - 35)
        + 1.630e-2 * z
        + 1.675e-7 * z**2
        - 1.025e-2 * t * (s - 35)
        - 7.139e-13 * t * z**3
    )


if __name__ == "__main__":
    with urllib.request.urlopen(URL + json.dumps(AREA).replace(" ", ""), timeout=120) as f:
        profiles = json.load(f)
    rows, speeds = [], []
    for p in sorted(profiles, key=lambda p: p["timestamp"]):
        d = {k: np.array([np.nan if v is None else v for v in x], float) for k, x in zip(p["data_info"][0], p["data"])}
        p_, t, s = d["pressure"], d["temperature"], d["salinity"]
        ok = np.isfinite(p_ + t + s)
        if ok.sum() < 20 or p_[ok].max() < 900:
            continue
        z = p_[ok] * 0.992  # dbar to m, near enough down to 900 m
        speeds.append(speed(np.interp(DEPTHS, z, t[ok]), np.interp(DEPTHS, z, s[ok]), DEPTHS))
        rows.append(
            (
                p["_id"],
                p["timestamp"][:10],
                f"{p['geolocation']['coordinates'][1]:.2f}",
                f"{p['geolocation']['coordinates'][0]:.2f}",
                f"{speeds[-1][0]:.1f}",
                f"{speeds[-1][-1]:.1f}",
            )
        )
    np.savetxt(HERE / "speed.txt", np.c_[DEPTHS, np.mean(speeds, 0)], fmt="%.1f")
    with open(HERE / "floats.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["profile", "date", "latitude", "longitude", "speed_5m", "speed_868m"])
        w.writerows(rows)
    print(len(rows), "profiles of", len({r[0].split("_")[0] for r in rows}), "floats")
