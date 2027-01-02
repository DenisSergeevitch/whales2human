"""How windy was it, and are there fewer whales in the count because of the wind? No verdict

python3 weather.py FOLDER           for the recordings and the laid-in trains of plan.md
python3 weather.py FOLDER winter    for those of plan-winter.md

FOLDER holds the years of the buoy beside the hydrophone, about 1 km away: https://www.ndbc.noaa.gov/data/historical/stdmet/46098hYEAR.txt.gz for 2016, 2017, 2021, 2022 and 2023. NDBC 46098, OOI Waldport Offshore,
owned and maintained by the NSF Ocean Observatories Initiative. It has no wind before October 2016
"""

import gzip
import hashlib
import io
import pathlib
import sys

import numpy as np
import pandas as pd

import pilot
import tell

PINS = {
    2016: "7a136c189eeaa41f5321fd57c89a4af4e694d824cf7ff44ee186b98c7128959f",
    2017: "9986d9a51312463824b00541d0e4ed32af0859514ed3f468035a6531ebe22fa0",
    2021: "930e86a63eca5015545440ba4687fbdb380abba0be96e78d37a755457faa9528",
    2022: "8bd59d48c21e535abad73463d90a82ced966f21469e3fd7cf5e523912b872ae1",
    2023: "5aa520321f03704686569b0729ebf379c89ee2c12246094b05aa2c78cf282d42",
}
BANDS = ["5 m/s or less", "to 10 m/s", "over 10 m/s", "no wind known"]


def buoy(folder, pins=PINS, name=46098):
    """Mean wind of eight or ten minutes, m/s, by time in UTC"""
    out = []
    for year, pin in pins.items():
        raw = (folder / f"{name}h{year}.txt.gz").read_bytes()
        if hashlib.sha256(raw).hexdigest() != pin:
            raise SystemExit(f"{name}h{year}.txt.gz is not the file that we read")
        t = pd.read_csv(io.BytesIO(gzip.decompress(raw)), sep=r"\s+", skiprows=[1])
        t.index = pd.to_datetime(dict(year=t["#YY"], month=t.MM, day=t.DD, hour=t.hh, minute=t["mm"]))
        out.append(t.WSPD[t.WSPD < 99])
    w = pd.concat(out).sort_index()
    return w[~w.index.duplicated()]


def band(q, wind):
    """The wind nearest to the middle of each recording, at most an hour away"""
    middle = pd.to_datetime(q.date + " " + q.time) + pd.Timedelta(seconds=150)
    w = wind.reindex(middle, method="nearest", tolerance=pd.Timedelta("60min")).to_numpy()
    return pd.Categorical(np.select([w <= 5, w <= 10, w > 10], BANDS[:3], BANDS[3]), BANDS)


def main(folder, winter=""):
    if winter:
        import winter  # it puts its own lists into pilot and tell
    wind, q, v = buoy(folder), tell.heard()[1], pilot.laid_in()
    if winter:  # with the faulty files of early 2022 mended
        q, v = winter.mended(q, lambda *_: None)[0], pd.read_csv(tell.HERE / "winter-mended-plants.csv")
    told(q, v, wind)


def told(q, v, wind):
    q, v = q.assign(band=band(q, wind)), v.assign(band=band(v, wind))
    order = [s for pair in tell.PAIRS for s in pair]
    for name, k, value in (("recordings, and percent of them with a whale", q, "yes"), ("trains that were laid in, and percent of them found", v, "found")):
        g = k.groupby(["season", "band"], observed=False)[value].agg(["size", "mean"])
        text = g["size"].astype(str) + "  " + (100 * g["mean"]).map(lambda x: f"{x:.0f}%" if x == x else "")
        print(f"{name}\n{text.unstack().reindex(order).to_string()}\n")
    print(
        "how loud is the sea itself, and does the instrument hear better with its age? The floor at 3 to 8 kHz, dB of a count, median\n"
        + q.pivot_table(index="season", columns="band", values="floor_db", aggfunc="median", observed=False).reindex(order).round(1).to_string()
        + "\n"
    )
    known = q[q.band != BANDS[3]]
    print("in points, the recordings of both seasons weighted to the same winds (the winds of both together):")
    for a, b in tell.PAIRS:
        x, y = (known[known.season == s].groupby("band", observed=False).yes for s in (a, b))
        both = (x.size() > 0) & (y.size() > 0)
        n = (x.size() + y.size())[both]
        plain = 100 * (known.yes[known.season == b].mean() - known.yes[known.season == a].mean())
        print(f"{b} less {a}: {100 * ((y.mean() - x.mean())[both] * n).sum() / n.sum():+.1f}, not weighted {plain:+.1f}")


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]), *sys.argv[2:])
