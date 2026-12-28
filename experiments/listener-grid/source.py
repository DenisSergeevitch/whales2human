"""T-3831. Read the two source versions and keep the published caller clock."""
from collections import defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime
import hashlib
from pathlib import Path

import duckdb
import numpy as np

HERE = Path(__file__).resolve().parent
CSV = HERE.parent / "slow-listeners"
# Rounded projections from the review of #3151, also used in marks.py.
AXES = {
    2022: ([.877, .433, -.208], [-.410, .900, .145]),
    2024: ([-.573, -.754, .320], [-.721, .650, .240]),
}


def verify(folder):
    for entry in (HERE / "inputs.sha256").read_text(encoding="ascii").splitlines():
        sha, name = entry.split()
        path = (folder if name.endswith(".parquet") else CSV) / name
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != sha:
                raise ValueError(f"Wrong checksum for {name}")


def table(year, kind):
    with (CSV / f"{year}-{kind}.csv").open(encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


@dataclass
class File:
    year: int
    stamp: str
    week: int
    starts: np.ndarray       # five-second split indices
    callers: np.ndarray      # all bout bearings in the recording
    original: np.ndarray     # integer indices, centre 0 represents -180 degrees
    printed: np.ndarray      # original active bin totals by listener and start

    @property
    def day(self):
        return self.stamp[:8]


def calendar(year):
    lengths = {r["recording"]: int(r["seconds"]) for r in table(year, "recordings")}
    bouts, listeners = defaultdict(list), defaultdict(list)
    for r in table(year, "bouts"):
        bouts[r["recording"]].append((float(r["begin"]), float(r["bearing"])))
    for r in table(year, "listeners"):
        if r["who"] == "listener":
            angle = float(r["bearing"]) + 180
            assert angle.is_integer() and 0 <= angle < 360
            listeners[r["recording"]].append((int(angle), r["clicks_in_5s"]))
    out = []
    for name, series in sorted(bouts.items()):
        previous, starts = -np.inf, []
        for t, _ in sorted(series):
            if t - previous > 90 and 60 <= t <= lengths[name] - 60:
                starts.append(round(t / 5))
            previous = t
        if not starts:
            continue
        stamp = name.split(".")[1]
        dt = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")
        week = (dt - datetime(1970, 1, 1)).days // 7
        indices = np.array(starts, dtype=int)
        old = np.array([i for i, _ in listeners[name]], dtype=int)
        if len(old):
            assert np.diff(np.r_[np.sort(old), old.min() + 360]).min() >= 13
        printed = np.zeros((len(old), len(starts), 2), dtype=int)
        for j, (_, counts) in enumerate(listeners[name]):
            printed[j] = activity(np.array([int(v, 36) for v in counts]), indices)
        out.append(File(year, stamp, week, indices, np.array([b for _, b in series]),
                        old, printed))
    assert len({f.stamp for f in out}) == len(out)
    return out


def activity(counts, starts):
    """Before and after totals at every split for the same detected sector."""
    prefix = np.r_[0, np.cumsum(counts >= 2)]
    return np.column_stack((prefix[starts] - prefix[starts - 12],
                            prefix[starts + 12] - prefix[starts]))


def vectors(files, folder):
    year = files[0].year
    # Work only with files that have a qualifying start, even if no listener
    # was printed. Do not condition on a published whale or echo label.
    path = str(folder / f"{year}.parquet")
    data = duckdb.execute("""
        SELECT recording, second, x, y, up,
               abs(sqrt(x*x + y*y + up*up) - 1) < 0.12 AS fits
        FROM read_parquet(?)
        WHERE recording IN (SELECT unnest(?)) AND loud > 11.8 AND alike > 0.4
        ORDER BY recording, second
    """, [path, [f.stamp for f in files]]).fetchnumpy()
    stamps, start, size = np.unique(data["recording"], return_index=True,
                                    return_counts=True)
    slices = {s: slice(i, i+n) for s, i, n in zip(stamps, start, size)}
    for file in files:
        part = slices.get(file.stamp, slice(0, 0))
        t = data["second"][part].astype(float)
        v = np.column_stack([data[k][part] for k in ("x", "y", "up")]).astype(float)
        yield file, t, v, data["fits"][part]


def readings(files, folder):
    a, b = AXES[files[0].year]
    for file, t, v, fits in vectors(files, folder):
        t, v = t[fits], v[fits]
        az = np.rad2deg(np.arctan2(v @ b, v @ a))
        assert np.all(np.isfinite(az)) and np.all(t >= 0)
        keep = np.ones(len(t), dtype=bool)
        for bearing in file.callers:
            keep &= abs((az - bearing + 180) % 360 - 180) > 15
        yield file, t[keep], az[keep]
