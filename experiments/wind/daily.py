"""After review: wind at the position of every date, in place of the middle of the expedition.

Usage: python3 -I experiments/wind/daily.py S02.csv S782M.csv S01.csv WIND --fetch | --score
WIND is experiments/wind/wind-daily.csv.gz. --fetch writes it from ERA5 through Open-Meteo (about 290 requests).
Post hoc. The comparison turns the wind among the working days of each expedition, since other years
were fetched for the middle of the expedition only. Length is scored as planned and with the type held as well.
"""
import gzip
import importlib.util
import json
import pathlib
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

here = pathlib.Path(__file__).parent


def load(name):
    spec = importlib.util.spec_from_file_location(name, here / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


days = load("days")
r = days.read(sys.argv[1:4])
if "--fetch" in sys.argv:
    def get(q):
        url = f"https://archive-api.open-meteo.com/v1/archive?latitude={q.day_lat:.3f}&longitude={q.day_lon:.3f}&start_date={q.date.date()}&end_date={q.date.date()}&daily=wind_speed_10m_mean&wind_speed_unit=ms&timezone=auto&models=era5&cell_selection=sea"
        for wait in [0] + 20 * [20]:
            time.sleep(wait)
            try:
                return q.sea, q.block, q.date.date(), json.load(urllib.request.urlopen(url, timeout=60))["daily"]["wind_speed_10m_mean"][0]
            except OSError as problem:
                print(q.block, problem, file=sys.stderr, flush=True)
        raise SystemExit("no answer")

    with ThreadPoolExecutor(4) as pool:
        t = pd.DataFrame(list(pool.map(get, r.itertuples())), columns=["sea", "block", "date", "wind_ms"])
    pathlib.Path(sys.argv[4]).write_bytes(gzip.compress(t.to_csv(index=False).encode(), 9, mtime=0))
    print(len(t), "dates, missing", int(t.wind_ms.isna().sum()))
    sys.exit()

score = load("score")
rng = np.random.default_rng(1)
t = pd.read_csv(sys.argv[4], parse_dates=["date"])
r = r.merge(t, on=["sea", "block", "date"])
middle = pd.read_csv(here / "wind.csv.gz", parse_dates=["date"])
r = r.merge(middle[middle.year_shift == 0].rename(columns={"wind_ms": "middle_ms"})[["sea", "block", "date", "middle_ms"]], on=["sea", "block", "date"])
km = 111 * np.hypot(r.day_lat - r.lat, (r.day_lon - r.lon) * np.cos(np.radians(r.lat)))
p = r.sea == "Pacific"
print(f"Pacific dates more than 28 km from the middle {int((km[p] > 28).sum())} of {int(p.sum())}, more than 100 km {int((km[p] > 100).sum())}")
for seas in (["Pacific"], ["Mediterranean"], ["Dominica"], ["Pacific", "Mediterranean", "Dominica"]):
    for k in ("count", "tempo", "tempo_type", "repeats"):
        q = r[r.sea.isin(seas) & r[k].notna()]
        q = q[q.groupby(["sea", "block"]).date.transform("size") >= 3].sort_values(["sea", "block", "date"])
        if not len(q):
            continue
        code = pd.factorize(q.sea + q.block)[0]
        size = np.bincount(code)
        center = lambda v: v - (np.bincount(code, v) / size)[code]
        y, x = center(q[k].values), np.log(q.wind_ms.clip(lower=1).values)
        first = np.r_[0, np.cumsum(size)[:-1]][code]
        place = np.arange(len(q)) - first
        turned = np.array([x[first + (place + rng.integers(0, 10**6, len(size))[code]) % size[code]] for _ in range(10000)])
        both = np.array([center(v) for v in np.vstack([x, turned])])
        slopes = both @ y / (both ** 2).sum(1)
        real, null = slopes[0], slopes[1:]
        half = np.quantile(np.abs(null - null.mean()), .95)
        m = center(np.log(q.middle_ms.clip(lower=1).values))
        print(f"{' + '.join(seas):36} {k:10} dates {len(q):3}  3 to 10 m/s {score.say(k, real - null.mean())} ({score.say(k, real - null.mean() - half)} to {score.say(k, real - null.mean() + half)})  p {(1 + np.sum(np.abs(null - null.mean()) >= abs(real - null.mean()))) / 10001:.4f}  daily against middle wind r {np.corrcoef(m, both[0])[0, 1]:.2f}")
