"""Generate private decisions from the published single-click tables."""
from collections import Counter, defaultdict
import csv
from datetime import date
import gzip
from hashlib import file_digest
import itertools
from pathlib import Path
import sys
import numpy as np
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
WM = HERE.parent/"whale-minutes"
PINS = {k: v for v, k in map(str.split, (HERE/"inputs.sha256").read_text().splitlines())}
YEARS = ("2022", "2023", "2024")
FLOAT = "--float" in sys.argv
GRID = np.arange(-180, 180)


def check(folder, name):
    path = folder/name
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != PINS[name]:
            raise ValueError(name)
    return path


def tables(year):
    def read(key):
        with gzip.open(check(WM, key+"/"+year+".csv.gz"), "rt") as f:
            yield from csv.DictReader(f)
    lengths = {r["recording"]: float(r["seconds"]) for r in read("recordings")}
    slow = defaultdict(list)
    for r in read("slow"):
        slow[r["recording"]].append((float(r["begin"]), float(r["bearing"])))
    return lengths, slow


def files(root, year):
    src = pq.read_table(check(root, year+".parquet"), columns=[
        "recording", "second", "bearing", "loud", "low", "alike", "x", "y", "up"])
    rec = src.column(0).combine_chunks().dictionary_decode().to_numpy(zero_copy_only=False)
    t, az, level, low, alike, x, y, z = [v.to_numpy().astype(float) for v in src.columns[1:]]
    az, level, low = az.round(1), level.round(1), low.round(2)
    ok = (level > 11.8) & (alike.round(2) > .4) & (abs(np.sqrt(x*x+y*y+z*z)-1) < .12)
    lengths, slow = tables(year)
    cuts = np.r_[0, np.flatnonzero(rec[1:] != rec[:-1])+1, len(rec)]
    seen = set()
    for i, j in itertools.pairwise(cuts):
        name = rec[i]
        assert name in lengths and name not in seen
        seen.add(name)
        k = np.flatnonzero(ok[i:j])+i
        k = k[np.argsort(t[k], kind="stable")]
        yield name, lengths[name], slow[name], j-i, (t[k], az[k], level[k], low[k])


def angle(a, b):
    v = abs((a-b+180) % 360-180)
    return v if FLOAT else np.round(v, 1)


def event(t, az, low, i):
    """Index of the first admitted mark, including for a single."""
    u = t[i]
    left = t.searchsorted(u-31)
    right = t.searchsorted(u+3.1, side="right")
    k = np.flatnonzero(angle(az[left:right], az[i]) < 6)+left
    pos = k.searchsorted(i)
    if pos and u-t[k[pos-1]] <= 2.5:
        return None
    local = t[k]
    cuts = np.r_[0, np.flatnonzero(np.diff(local) > .7)+1, len(k)]
    past = []
    for a, end in itertools.pairwise(cuts):
        v = local[a]
        if v < u-28 or v > u:
            continue
        b = end-1
        if (local[b]-v >= .6 or low[k[a]] <= .55 or
                (a and v-local[a-1] <= 2.5) or (end < len(k) and local[end]-local[b] <= 2.5)):
            continue
        if k[a] == i:
            if not past:
                return i
            if len(past) == 1 and 4.3 < u-t[past[0]] < 8:
                return past[0]
            return None
        past.append(k[a])
    return None


def choose(t, az, i):
    start, stop = t.searchsorted([t[i]-90, t[i]-30])
    b = az[start:stop]
    if len(b) < 30:
        return None
    # Integer tenths give strict, symmetric boundaries at 6 and 30 degrees.
    a = np.rint(b*10).astype(int)
    hist = np.bincount(a % 3600, minlength=3600)
    cs = np.cumsum(np.r_[0, hist[-59:], hist, hist[:59]])
    n = (cs[119:]-cs[:-119])[::10]
    n = np.roll(n, 180)
    n[angle(GRID, az[i]) < 30] = 0
    j = np.argmax(n)
    if n[j] < 30:
        return None
    center = GRID[j]
    stamps = t[start:stop][angle(b, center) < 6]
    assert len(stamps) == n[j]
    d = np.diff(stamps)
    return int(center) if ((d > .25) & (d < 1.6)).sum() >= 20 else None


def features(arrays, duration, i, b, u):
    t, az, loud, low = arrays
    own = angle(az, b) < 6
    outside = (~own) & (angle(az, az[i]) >= 6)
    edges = u+np.arange(-60, 1, 10)
    x = []
    for mask in (own, outside, own & (low <= .55), own & (loud >= 20)):
        x.extend(np.diff(t[mask].searchsorted(edges)).tolist())
    p = own & (t >= u-60) & (t < u)
    d = np.diff(t[p])
    good = d[(d > .25) & (d < 1.6)]
    x.extend([np.median(loud[p]) if p.any() else 0, np.median(low[p]) if p.any() else 0,
              u-t[p][-1] if p.any() else 60, np.median(good) if len(good) else 0,
              np.cos(np.radians(az[i]-b)), t[i]/duration, loud[i], low[i]])
    return x, int((own & (t >= u) & (t < u+20)).sum())


def decisions(arrays, duration, slow, counts):
    t, az, loud, low = arrays
    keys = np.flatnonzero((low > .55) & (t >= 90) & (t+23.1 <= duration))
    counts["candidates"] += len(keys)
    for i in keys:
        start = event(t, az, low, i)
        if start is None:
            continue
        v = t[start]
        pair = v < t[i]
        counts["pair" if pair else "single"] += 1
        b = choose(t, az, i)
        if b is None:
            continue
        counts["pair_B" if pair else "single_B"] += 1
        matched = any(abs(v-first) <= .7 and angle(az[start], bearing) <= 10 for first, bearing in slow)
        real, y = features(arrays, duration, i, b, t[i]+3.1)
        pre, z = features(arrays, duration, i, b, t[i]-30)
        yield [i, t[i], v, b, int(pair), int(matched), y, z, *real, *pre]


def build(root, year):
    flow = Counter()
    key = "float-" if FLOAT else "cases-"
    with (root/(key+year+".csv")).open("w") as f:
        out = csv.writer(f)
        for name, duration, slow, raw, arrays in files(root, year):
            flow.update(files=1, raw=raw, admitted=len(arrays[0]))
            week = date.fromisoformat(name[:8]).strftime("%G-W%V")
            for row in decisions(arrays, duration, slow, flow):
                out.writerow([name, week, *row])
    print(year, "listed", len(tables(year)[0]), *sorted(flow.items()), flush=True)


if __name__ == "__main__":
    for year in YEARS:
        build(Path(sys.argv[1]), year)
