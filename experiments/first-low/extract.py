"""Isolated first events. Input handling and B selection adapted from #5961."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from math import cos, sin, tau, log1p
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
EXTERNAL = tuple(k[:-8] for k in PINS if k.endswith(".parquet") and k[:-8] not in YEARS)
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
        "recording", "second", "bearing", "loud", "low", "alike", "x", "y", "up", "height", "khz"])
    rec = src.column(0).combine_chunks().dictionary_decode().to_numpy(zero_copy_only=False)
    t, az, level, low, alike, x, y, z, height, khz = [v.to_numpy().astype(float) for v in src.columns[1:]]
    az, level, low = az.round(1), level.round(1), low.round(2)
    error = abs(np.sqrt(x*x+y*y+z*z)-1)
    ok = (level > 11.8) & (alike.round(2) > .4) & (error < .12)
    lengths, slow = tables(year)
    cuts = np.r_[0, np.flatnonzero(rec[1:] != rec[:-1])+1, len(rec)]
    seen = set()
    for i, j in itertools.pairwise(cuts):
        name = rec[i]
        assert name in lengths and name not in seen
        seen.add(name)
        if year not in YEARS and name[:4] >= "2022":
            continue
        k = np.flatnonzero(ok[i:j])+i
        k = k[np.argsort(t[k], kind="stable")]
        yield name, lengths[name], slow[name], j-i, (t[k], az[k], level[k], low[k],
            khz[k].round(2), alike[k].round(2), height[k].round(1), error[k])


def angle(a, b):
    v = abs((a-b+180) % 360-180)
    return np.round(v, 1)


def events(t, az, low, i, future=False):
    u = t[i]
    left = t.searchsorted(u if future else u-31)
    right = t.searchsorted(u+23.1 if future else u+3.1, side="right")
    k = np.flatnonzero(angle(az[left:right], az[i]) < 6)+left
    pos = k.searchsorted(i)
    if pos and u-t[k[pos-1]] <= 2.5:
        return []
    local = t[k]
    cuts = np.r_[0, np.flatnonzero(np.diff(local) > .7)+1, len(k)]
    past = []
    for a, end in itertools.pairwise(cuts):
        v = local[a]
        if not future and (v < u-28 or v > u):
            continue
        b = end-1
        if (local[b]-v >= .6 or low[k[a]] <= .55 or
                (a and v-local[a-1] <= 2.5) or (end < len(k) and local[end]-local[b] <= 2.5)):
            continue
        past.append(v)
    return past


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


def features(data, i, clock, duration):
    t, az, loud, low = data[:4]
    u = t[i]
    day = tau*(3600*clock.hour+60*clock.minute+clock.second+u)/86400
    month = tau*clock.month/12
    x = [sin(day), cos(day), sin(month), cos(month), u/duration]
    for lo, hi in ((u-90, u-30), (u-30, u)):
        start, stop = t.searchsorted([lo, hi])
        inside = angle(az[start:stop], az[i]) < 6
        for mask in (inside, ~inside):
            k = start+np.flatnonzero(mask)
            if len(k):
                x.extend([log1p(len(k)), np.median(loud[k]), np.median(low[k]), hi-t[k[-1]]])
            else:
                x.extend([0, 0, 0, hi-lo])
    a = [v[i] if np.isfinite(v[i]) else 0 for v in data[2:]]
    return x+a+[v*v for v in a]


def eligible(data, duration):
    t, az, _, low = data[:4]
    for i in np.flatnonzero((low > .55) & (t >= 90) & (t+23.1 <= duration)):
        if events(t, az, low, i) == [t[i]]:
            yield i


def extract(root, year):
    counts = Counter()
    lengths, slow = tables(year)
    selected = {n for n in lengths if year in YEARS or n[:4] < "2022"}
    hits = set()
    with (root/("first-"+year+".csv")).open("w") as f:
        out = csv.writer(f)
        for name, duration, rows, raw, data in files(root, year):
            t, az, _, low = data[:4]
            clock = datetime.strptime(name, "%Y%m%dT%H%M%SZ")
            counts.update(files=1, raw=int(raw), admitted=len(t))
            counts["candidate"] += int(((low > .55) & (t >= 90) & (t+23.1 <= duration)).sum())
            for i in eligible(data, duration):
                u = t[i]
                b = choose(t, az, i)
                x = features(data, i, clock, duration)
                matches = [j for j, (v, bearing) in enumerate(rows)
                           if abs(u-v) <= .7 and angle(az[i], bearing) <= 10]
                future = events(t, az, low, i, True)
                later = any(4.3 < a-u < 8 and any(4.3 < v-a < 8 for v in future) for a in future)
                hits.update((name, j) for j in matches)
                counts.update(alert=1, B=int(b is not None), label=int(bool(matches)), later=int(later))
                out.writerow([name, clock.strftime("%G-W%V"), i, int(b is not None),
                              int(bool(matches)), int(later), "/".join(map(str, matches)), *x])
    starts = {(n, j) for n in selected for j, (v, _) in enumerate(slow[n]) if 90 <= v <= lengths[n]-23.1}
    print(year, "listed kept absent", len(lengths), len(selected), len(selected)-counts["files"],
          *sorted(counts.items()), "distinct in_margin denominator", len(hits), len(hits & starts),
          len(starts), flush=True)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    for key in {"train": YEARS, "test": EXTERNAL}[sys.argv[2]]:
        extract(root, key)
