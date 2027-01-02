"""The days on which both places have sound, and the files to be read off Oregon. From lists of files only, no sound

python3 days.py files ARCHIVE.csv IN     ARCHIVE.csv: date, time, file, mb of every file of HYDBBA105 as OOI lists it. IN holds recording_time.mat of github.com/woestreich/cachalot_seasonal, commit 3b83f194c4

A day counts if OOI has 100 files or more of 30 MB or more that begin on a five-minute mark, two or more of them on the grid of every 520 minutes from the first midnight of its season (UTC),
and MBARI has 23 recorded hours or more (for 2023 by the size of its file, that is what could have been recorded). Writes slots.csv, the files on the grid, and pilot.csv, 24 other files of each season, each of another day and an hour or more beside the grid, 12 that begin from 03:00 to 12:59 UTC and 12 at other hours.

python3 days.py second ARCHIVE.csv       pilot2.csv: the order in which files are tried for the second pilot, an hour or more beside the grid and beside every file of pilot.csv
python3 days.py hours IN SCAN [LIST.csv] hours.csv: the hours that were recorded off Monterey on the days of slots.csv, or LIST-hours.csv for the days of another list. For 2023 from the noise that ../monterey-2016/scan.py keeps,
                                         because a gap can be filled with zeros. On days of other years in SCAN both ways are compared. A day that MBARI has no file of gets 0, and it stops if one is not scanned yet
"""

import pathlib
import re
import sys
import urllib.error
import urllib.request

import numpy as np
import pandas as pd
import scipy.io

from fetch import save

HERE = pathlib.Path(__file__).resolve().parent
STEP, FULL, SHARED = 520, 30, 23  # minutes, MB, hours
SEASONS = {
    "2016 autumn": ("2016-10-01", "2016-12-31"),
    "2017 spring": ("2017-04-01", "2017-06-30"),
    "2021 autumn": ("2021-10-01", "2021-12-31"),
    "2022 spring": ("2022-04-01", "2022-06-30"),
    "2022 autumn": ("2022-10-01", "2022-12-31"),
    "2023 spring": ("2023-04-01", "2023-06-30"),
}


def recorded(folder):
    """Recorded hours of each day off Monterey to the end of 2022, by the authors"""
    m = scipy.io.loadmat(folder / "recording_time.mat")["D"][0, 0]
    return pd.Series(m[1][43].sum(axis=1) / 720, pd.to_datetime(m[4].ravel() - 719529, unit="D").strftime("%Y-%m-%d"))


def monterey(folder):
    old, new = recorded(folder), {}
    for month in ("2023/04", "2023/05", "2023/06"):
        with urllib.request.urlopen(f"https://pacific-sound-16khz.s3.amazonaws.com/?list-type=2&prefix={month}/", timeout=60) as f:
            for day, size in re.findall(r"MARS-(\d{8})T000000Z-16kHz\.wav</Key>.*?<Size>(\d+)</Size>", f.read().decode()):
                new[f"{day[:4]}-{day[4:6]}-{day[6:]}"] = int(size) / (3 * 16000 * 3600)
    return pd.concat([old, pd.Series(new)])


def absent(day):
    """MBARI has no file of this day"""
    try:
        urllib.request.urlopen(urllib.request.Request(f"https://pacific-sound-16khz.s3.amazonaws.com/{day[:4]}/{day[5:7]}/MARS-{day.replace('-', '')}T000000Z-16kHz.wav", method="HEAD"), timeout=60)
        return False
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
        return True


def hours(folder, scan, name="slots.csv"):
    """A block of two seconds is recorded if its noise is above nothing"""
    old, days = recorded(folder), pd.unique(pd.read_csv(HERE / name).date)
    noise = {f.stem: 24 * float(np.mean(np.load(f)["OLD_noise"] > -29)) for f in sorted(scan.glob("*.npz"))}
    both = pd.Series({d: noise[d] - old[d] for d in noise if d in old.index}, dtype=float)
    if len(both):
        print(f"{len(both)} days with both: largest difference {both.abs().max():.2f} hours, mean {both.mean():+.4f}")
    noise |= {d: 0.0 for d in days if d not in old.index and d not in noise and absent(d)}
    late = [d for d in days if d not in old.index and d not in noise]
    if late:
        raise SystemExit(f"{len(late)} days are not scanned yet, the first is {late[0]}")
    save(pd.DataFrame({"date": days, "hours": [round(old.get(d, noise.get(d)), 2) for d in days]}), "hours.csv" if str(name) == "slots.csv" else f"{pathlib.Path(name).stem}-hours.csv")


def whole(archive):
    """The files of full size that begin on a five-minute mark, by their time"""
    f = pd.read_csv(archive, dtype={"time": str})
    f = f[(f.mb >= FULL) & f.file.str.startswith("OO-HYEA1--YDH") & f.time.fillna("").str.match(r"\d\d:\d[05]:00")]
    return f.assign(at=pd.to_datetime(f.date + " " + f.time)).drop_duplicates("at", keep="last").set_index("at").sort_index()


def order(f, stretches, seed):
    """The order in which files are tried for a pilot: for each season, and for the hours from 03:00 to 12:59 UTC and the others apart, one file of each day, an hour or more beside the grid, the days in random order.
    stretches: season, first and last day. The grid begins at the first midnight of a stretch"""
    parts = []
    for name, first, last in stretches:
        g = f[(f.date >= first) & (f.date <= last)]
        far = np.abs((((g.index - pd.Timestamp(first)).total_seconds() // 60).astype(int) + STEP // 2) % STEP - STEP // 2)
        parts.append(g[far >= 60].assign(season=name))
    free, r, some = pd.concat(parts), np.random.default_rng(seed), []
    free["hours"] = np.where((free.index.hour < 13) & (free.index.hour >= 3), "3 to 13", "others")
    for _, g in free.groupby(["season", "hours"]):
        one = g.sample(frac=1, random_state=int(r.integers(1 << 30))).drop_duplicates("date").sort_values("date")  # a file of each day
        some.append(one.sample(frac=1, random_state=int(r.integers(1 << 30))).assign(rank=range(len(one))))
    return pd.concat(some)[["season", "hours", "rank", "date", "time", "file"]]


def second(archive):
    f, old = whole(archive), pd.read_csv(HERE / "pilot.csv")
    f = f[f.date.isin(pd.read_csv(HERE / "slots.csv").date)]
    for t in pd.to_datetime(old.date + " " + old.time):
        f = f[np.abs((f.index - t).total_seconds()) >= 3600]
    save(order(f, [(k, *v) for k, v in SEASONS.items()], 522), "pilot2.csv")


def main(archive, folder):
    f = whole(archive)
    there, r, slots, pilot = monterey(folder), np.random.default_rng(520), [], []
    for name, (first, last) in SEASONS.items():
        start, days = pd.Timestamp(first), pd.date_range(first, last).strftime("%Y-%m-%d")
        q = f[(f.index >= start) & (f.index < pd.Timestamp(last) + pd.Timedelta(days=1))]
        minute = ((q.index - start).total_seconds() // 60).astype(int)
        grid = q[minute % STEP == 0]
        n, g = q.date.value_counts().reindex(days, fill_value=0), grid.date.value_counts().reindex(days, fill_value=0)
        sea = there.reindex(days).fillna(0)
        good = days[(n >= 100) & (g >= 2) & (sea >= SHARED)]
        slots.append(grid[grid.date.isin(good)].assign(season=name))
        free = q[q.date.isin(good) & (np.abs((minute + STEP // 2) % STEP - STEP // 2) >= 60)]
        early = (free.index.hour < 13) & (free.index.hour >= 3)  # UTC, so 7 or 8 in the evening to 5 or 6 in the morning there
        for band, some in (("3 to 13", free[early]), ("others", free[~early])):
            left = sorted(set(some.date) - {x.date for x in pilot if x.season == name})
            for d in r.choice(left, 12, replace=False):
                pilot.append(some[some.date == d].sample(1, random_state=int(r.integers(1 << 30))).assign(season=name, hours=band).iloc[0])
        full = pd.Series(good).str[:7].value_counts().sort_index().to_dict()
        print(f"{name}: OOI has 100 good files on {(n >= 100).sum()} of {len(days)} days, MBARI {SHARED} hours on {(sea >= SHARED).sum()}, both and the grid on {len(good)} {full}, {len(slots[-1])} files, {slots[-1].mb.sum() / 1000:.0f} GB")
    save(pd.concat(slots)[["season", "date", "time", "file"]], "slots.csv")
    save(pd.DataFrame(pilot).sort_index()[["season", "hours", "date", "time", "file"]], "pilot.csv")


if __name__ == "__main__":
    {"files": main, "second": second, "hours": hours}[sys.argv[1]](*map(pathlib.Path, sys.argv[2:]))
