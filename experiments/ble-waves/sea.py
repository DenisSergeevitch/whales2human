"""Extract one ERA5 grid cell from the T-2891 store. No audio needed."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen
import sys, csv, hashlib, time
import numpy as np
from numcodecs import Blosc

store = "https://storage.googleapis.com/gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3/significant_height_of_combined_wind_waves_and_swell"


def hour(utc):
    return round(
        (datetime.fromisoformat(utc) - datetime(1900, 1, 1, tzinfo=timezone.utc)).total_seconds()
        / 3600
    )


def get(i):
    for k in range(4):
        try:
            with urlopen(f"{store}/{i}.0.0", timeout=55) as f:
                x = f.read()
            value = np.frombuffer(Blosc().decode(x), "<f4").reshape(721, 1440)[243, 1127]
            return i, float(value), hashlib.sha256(x).hexdigest()
        except Exception:
            if k == 3:
                raise
            time.sleep(2**k)


if __name__ == "__main__":
    with Path(sys.argv[1]).open() as f:
        hours = sorted(
            {
                hour(r["start_utc"]) + delta
                for r in csv.DictReader(f)
                if r["cand"] == "True"
                for delta in (-1, 0, 1)
            }
        )
    with ThreadPoolExecutor(6) as pool:
        print("hour_since_1900,height_m,chunk_sha256")
        for row in pool.map(get, hours):
            print(*row, sep=",", flush=True)
