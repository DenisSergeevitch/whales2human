"""A sensitivity analysis of pre-train detections on the released AEON panels."""
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256, file_digest
import io
from pathlib import Path
import sys

import numpy as np
import pyarrow.parquet as pq

ROOT = Path("experiments")
PINS = {
    2022: ("cab02a3e16ace51da1136aa44a4fcf706817b69b19d99ced10fcc62ff4cf74bc",
           "22ec33ad", "878f60ef", "10e63583", 3654, 439),
    2023: ("ecde97c8a50ea34f80381daecda504a5fa5629547019f38362ea9168b4eedb03",
           "fdcc87b1", "173ab141", "b502355a", 3030, 332),
    2024: ("24e7efad0cba8ced477026199dc4821cee2e712a94c23591e48960da368f3625",
           "62cef8f0", "65db8ffb", "c810d492", 2695, 298),
}
MODES = {"original": (0, False), "turn+": (90, False), "turn-": (-90, False), "echo": (0, True)}
SUBSETS = {"all": tuple(PINS), "no2023": (2022, 2024), **{str(y):(y,) for y in PINS}}


def read(year, suffix, pin, expected):
    sub = "slow-audience" if suffix == "around" else "slow-listeners"
    data = (ROOT/sub/f"{year}-{suffix}.csv").read_bytes().replace(b"\r\n", b"\n")
    if not sha256(data).hexdigest().startswith(pin):
        raise ValueError(f"check {year} {suffix}")
    rows = list(csv.DictReader(io.StringIO(data.decode())))
    assert len(rows) == expected
    return rows


def panel(folder, year, transform=None):
    pin, rec, bout, around, nr, nb = PINS[year]
    path = folder/f"{year}.parquet"
    with path.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != pin:
            raise ValueError(path.name)
    durations = {r["recording"]:int(r["seconds"]) for r in read(year, "recordings", rec, nr)}
    sectors = {r["recording"]:list(map(float, r["bearings"].split()))
               for r in read(year, "around", around, nr)}
    assert len(durations) == nr and set(sectors) == set(durations)
    bouts = defaultdict(list)
    for row in read(year, "bouts", bout, nb):
        assert int(row["clicks"]) >= 5 and row["recording"] in sectors
        bouts[row["recording"]].append(tuple(float(row[k]) for k in ("begin","end","bearing")))
    columns = "recording second loud low bearing echo alike x y up".split()
    data = pq.read_table(path, columns=columns)
    ids = data["recording"].combine_chunks().dictionary_encode()
    keys = ids.dictionary.to_pylist()
    group = ids.indices.to_numpy()
    def col(name, places):
        return np.round(data[name].to_numpy().astype(float), places)
    if transform is None:
        norm = np.sqrt(sum(col(name, 3)**2 for name in ("x", "y", "up")))
        azimuth = col("bearing", 1)-90
    else:
        norm, azimuth = transform(year, np.stack([col(name, 3) for name in ("x", "y", "up")]))
    valid = (abs(norm-1) < .12) & (col("alike", 2) > .4) & (col("loud", 1) > 11.8)
    hits = np.column_stack((data["second"].to_numpy(), azimuth,
                            col("low", 2), data["echo"].to_numpy()))
    order = np.flatnonzero(valid)[np.argsort(group[valid], kind="stable")]
    ends = np.r_[0, np.cumsum(np.bincount(group[valid], minlength=len(keys)))]
    lookup = {k:(a,b) for k,a,b in zip(keys, ends, ends[1:])}
    count = Counter()
    for name, values in sectors.items():
        key = name.split(".")[1]
        seconds = durations[name]
        if not values:
            count["empty"] += 1
        elif key not in lookup:
            count["missing"] += 1
        elif seconds <= 90:
            count["short"] += 1
        else:
            lo, hi = lookup[key]
            part = hits[order[lo:hi]]
            part = part[(part[:, 0] >= 0) & (part[:, 0] < seconds)]
            count["used"] += 1
            yield date.fromisoformat(key[:8]), seconds, values, bouts[name], part
    print(year, "recordings total no_sectors missing short kept", nr,
          *(count[k] for k in ("empty", "missing", "short", "used")))


def distance(a, b):
    return abs((a-b+180)%360-180)


def runs(t):
    d = np.diff(t)
    valid = (d > .25) & (d < 1.6)
    i, j = np.flatnonzero(np.diff(np.r_[False, valid, False])).reshape(-1,2).T
    return [(a, b) for a, b in zip(i, j) if b-a >= 4]


def isolated(k, series, t, low, angle, bouts, end):
    i, _ = series[k]
    start = t[i]
    if not 30 <= start < end or i == 0:
        return False
    if k and t[series[k-1][1]] >= start-30:
        return False
    mark = t[i-1]
    if mark < 30 or not 2.5 < start-mark < 15:
        return False
    if i >= 2 and (t[i-2] >= start-20 or mark-t[i-2] <= 2.5):
        return False
    if low[i-1] <= .55 or angle[i-1] >= 4:
        return False
    return not any(a-20 <= mark <= b+20 for a, b in bouts)


def marks(vals, original, shift, echo, bouts, region, seconds):
    target = original+shift
    same = [(a, b) for a,b,az in bouts if distance(az,target) < 6]
    stop = seconds-10
    nseries = sum(30 <= a < stop for a, b in same)
    angles = distance(vals[:, 1], target)
    chosen = (angles < 6) & (echo | (vals[:, 3] == 0))
    idx = np.flatnonzero(chosen)
    t, first = np.unique(vals[idx, 0], return_index=True)
    idx = idx[first]
    low, angle = vals[idx, 2], angles[idx]
    seq = runs(t)
    region["sectors"] += 1
    region["with_train"] += int(bool(seq))
    region["early"] += sum(t[i] < 30 for i,j in seq)
    region["exposed"] += sum(30 <= t[i] < stop for i,j in seq)
    nsolo = sum(isolated(k, seq, t, low, angle, same, stop) for k in range(len(seq)))
    if shift == 0 and not echo:
        for i, j in seq:
            if j-i >= 19 and 30 <= t[i+10] < stop:
                region["cuts"] += 1
                pos = i+10
                edited = runs(t[pos:])
                region["false_starts"] += int(bool(edited) and edited[0][0] == 0)
                region["false_solo"] += int(isolated(0, edited, t[pos:], low[pos:], angle[pos:], same, stop))
                break
    return nseries, nsolo


def aggregate(groups, years, mode):
    by_day = defaultdict(list)
    total = np.zeros((2, 3))
    n = 0
    for (year, day, long), cells in groups.items():
        if year not in years or min(cells[:, 0]) == 0:
            continue
        total += cells
        n += 1
        rates = 6000*cells[:, 1:]/cells[:, :1]
        without, with_near = rates
        basic, change = with_near-without
        by_day[year, day].append([*without, *with_near, basic, basic+change,
                                  change, basic-without[1], basic+with_near[1]])
    if len(by_day) < 2:
        print(mode, "insufficient dates", len(by_day))
        return len(by_day), np.nan
    days = sorted(by_day)
    vals = np.stack([np.mean(by_day[d], axis=0) for d in days])
    avg = vals.mean(axis=0)
    print(mode, "strata dates", n, len(days))
    for name, (sec, series, solo) in zip(("without", "with"), total):
        print(mode, name, "minutes series solo", f"{sec/60:.3f}", int(series), int(solo))
    print(mode, "rates series solo without then with", *(f"{v:.6f}" for v in avg[:4]))
    weeks = [(y, (d-date(1970,1,1)).days//7) for y,d in days]
    key = {v:k for k,v in enumerate(sorted(set(weeks)))}
    index = np.array([key[w] for w in weeks])
    mat = np.eye(len(key))[index].T
    sums = mat @ vals[:,4:]
    n_days = mat.sum(axis=1)
    rng = np.random.default_rng(13100)
    choices = rng.integers(0, len(key), (2000, len(key)))
    draw = sums[choices].sum(axis=1) / n_days[choices].sum(axis=1)[:,None]
    leave = (vals[:,4:].sum(axis=0)-vals[:,4:])/(len(days)-1)
    print(mode, "weeks", len(key), "value omit_low omit_high resample_low resample_high")
    for k, name in enumerate(("series", "combined", "change", "lower", "upper")):
        lines = [avg[k+4], leave[:,k].min(), leave[:,k].max(), *np.percentile(draw[:,k], [2.5,97.5])]
        print(mode, name, *(f"{v:+.6f}" for v in lines))
    return len(days), avg[-1]


def run(folder, transform=None):
    groups = {m:defaultdict(lambda:np.zeros((2, 3))) for m in MODES}
    diagnostics = defaultdict(Counter)
    for year in PINS:
        for day, seconds, directions, bouts, hits in panel(folder, year, transform):
            for i, az in enumerate(directions):
                near = int(any(distance(az, v) < 30 for j,v in enumerate(directions) if i != j))
                for m, (rotation, echo) in MODES.items():
                    a, b = marks(hits, az, rotation, echo, bouts, diagnostics[year,m], seconds)
                    groups[m][year,day,seconds>400][near] += [seconds-40, a, b]
    fields = "sectors with_train early exposed cuts false_starts false_solo"
    print("year mode", fields)
    for (y,m), c in diagnostics.items():
        print(y, m, *(c[k] for k in fields.split()))
    train = {m:sum(diagnostics[y,m]["with_train"] for y in PINS) for m in MODES}
    primary = {}
    for m in MODES:
        for label, subset in SUBSETS.items():
            result = aggregate(groups[m], subset, m+"/"+label)
            if m == "original":
                primary[label] = result
    ok = train["original"] > max(train["turn+"],train["turn-"])
    main = [primary["all"], primary["no2023"]]
    print("direction gate", ok)
    print("upper endpoint prediction", "insufficient" if min(n for n, _ in main) < 10
          else bool(ok and max(v for _,v in main) < 0))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("use assertions")
    run(Path(sys.argv[1]))
