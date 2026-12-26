#!/usr/bin/env python3
"""Wind and waves over the recorders at the hours of the encounters, from ERA5.

    python3 weather.py waves.csv weather.csv      needs numcodecs; reads one hour of the whole world at a time, about 2.5 MB, and keeps one point
    python3 weather.py waves.csv lags.csv lags    the same for hours and days before and after, about 13 GB (afterwards, not in the plan)

ERA5: Hersbach et al. 2020, doi:10.1002/qj.3803, as served by Google (https://github.com/google-research/arco-era5). Mean of the hour of the call, the one before and the one after.
"""
import csv
import datetime as dt
import hashlib
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from numcodecs import Blosc

STORE = "https://storage.googleapis.com/gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3"
SEEN = {}                                       # check sum of every file read
LAGS = [-240, -192, -144, -96, -72, -48, -36, -24, -18, -12, -9, -6, -3, 0, 3, 6, 9, 12, 18, 24, 36, 48, 72, 96, 144, 192, 240]        # hours
NAMES = {"u": "10m_u_component_of_wind", "v": "10m_v_component_of_wind",
         "height": "significant_height_of_combined_wind_waves_and_swell", "period": "mean_wave_period"}


def world(name, hour):
    """One hour of one quantity, 721 by 1,440 points, from the north pole and from Greenwich."""
    for again in range(6):
        try:
            with urllib.request.urlopen(f"{STORE}/{NAMES[name]}/{hour}.0.0", timeout=90) as f:
                b = f.read()
            SEEN[f"{NAMES[name]}/{hour}.0.0"] = hashlib.sha256(b).hexdigest()
            return np.frombuffer(Blosc().decode(b), "<f4").reshape(721, 1440)
        except Exception as error:
            if again == 5 or getattr(error, "code", 0) == 404:
                raise


def point(a, lat, lon):
    """The nearest point, or the mean of the nearest ones at sea if that one is on land."""
    i, j = int(round((90 - lat) * 4)), int(round((lon % 360) * 4)) % 1440
    if np.isfinite(a[i, j]):
        return float(a[i, j])
    near = a[i - 2:i + 3, j - 2:j + 3]
    return float(np.nanmean(near)) if np.isfinite(near).any() else float("nan")


def hour(row):
    return int(round((dt.datetime.fromisoformat(row["time"]) - dt.datetime(1900, 1, 1)).total_seconds() / 3600))


def one(row):
    middle = hour(row)
    H = [{n: point(world(n, h), float(row["lat"]), float(row["lon"])) for n in NAMES} for h in (middle - 1, middle, middle + 1)]
    return dict(call=row["call"], time=row["time"], wind=round(float(np.mean([np.hypot(h["u"], h["v"]) for h in H])), 2),
                height=round(float(np.mean([h["height"] for h in H])), 2), period=round(float(np.mean([h["period"] for h in H])), 2))


def wrong(job):
    row, lag = job
    u, v, s = (point(world(n, hour(row) + lag), float(row["lat"]), float(row["lon"])) for n in ("u", "v", "height"))
    return dict(call=row["call"], hours=lag, wind=round(float(np.hypot(u, v)), 2), height=round(s, 2))


if __name__ == "__main__":
    rows = list(csv.DictReader(open(sys.argv[1])))
    with ThreadPoolExecutor(24 if sys.argv[3:] else 8) as pool:
        out = list(pool.map(wrong, [(r, lag) for r in rows for lag in LAGS]) if sys.argv[3:] else pool.map(one, rows))
    with open(sys.argv[2], "w", newline="") as f:
        w = csv.DictWriter(f, list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    if not sys.argv[3:]:
        with open(sys.argv[2].replace(".csv", ".sha256"), "w") as f:
            f.writelines(f"{v}  {k}\n" for k, v in sorted(SEEN.items()))
    print(len(out), "rows")
