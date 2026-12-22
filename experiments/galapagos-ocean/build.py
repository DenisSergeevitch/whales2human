"""Rebuild aggregate data only. Standard library, Python 3.11+. No hypothesis scoring."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
from hashlib import sha256
from itertools import combinations
from math import asin, cos, floor, radians, sin, sqrt
from pathlib import Path
import re
from statistics import median, mean
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
PAC = "pacific_coda_data.csv"
HASH = {f: h for h, f in (line.split() for line in (HERE/"inputs.sha256").read_text().splitlines())}
LAGS = (-7, -3, -2, -1, 0, 1, 7)
BINS = [str(x) for x in range(2, 10)] + ["10plus"]


def require(cond, msg):
    if not cond:
        raise ValueError(msg)


def cached(root, name, url, fetch):
    path = root/name
    if not path.exists() and fetch:
        data = subprocess.check_output(["curl", "-fsSL", "--proto", "=https",
                                        "--retry", "3", "--max-time", "180", url])
        require(sha256(data).hexdigest() == HASH[name], f"Source changed: {name}")
        path.write_bytes(data)
    if not path.exists():
        raise FileNotFoundError(f"{name} missing. Use --fetch or supply checked originals.")
    require(sha256(path.read_bytes()).hexdigest() == HASH[name], f"Bad checksum: {name}")
    return path


def read_days(path):
    days = defaultdict(list)
    counts = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for r in csv.DictReader(stream):
            counts["pacific"] += 1
            if r["loc"] != "GAL":
                continue
            counts["gal"] += 1
            d = date.fromisoformat(r["date"])
            if d.year != int(r["year"]):
                counts["year_conflict"] += 1
            elif d.year < 1982:
                counts["early"] += 1
            else:
                # The NOAA query footprint includes dates without a clan label.
                days[d].append(r)
    print(dict(counts))
    require(counts == dict(pacific=24237, gal=10959, year_conflict=1, early=54), "Cohort drift")
    return days


def ocean(root, days, fetch):
    years = defaultdict(set)
    for d in days:
        for lag in LAGS:
            t = d + timedelta(days=lag)
            years[t.year].add(t.timetuple().tm_yday - 1)
    grid = {}
    for year, indices in sorted(years.items()):
        lo, hi = min(indices), max(indices)
        url = (f"https://psl.noaa.gov/thredds/dodsC/Datasets/noaa.oisst.v2.highres/"
               f"sst.day.anom.{year}.nc.ascii?anom%5B{lo}:1:{hi}%5D%5B348:1:366%5D%5B1064:1:1088%5D")
        text = cached(root, f"{year}.txt", url, fetch).read_text(encoding="ascii")
        axes = {}
        for key in ["lat", "lon", "time"]:
            raw = re.search(r"anom\." + key + r"\[\d+\]\n([^\n]+)", text)
            require(raw, f"Bad {key} axis in {year}")
            axes[key] = list(map(float, raw[1].split(",")))
        require(axes["lat"] == [-2.875+i/4 for i in range(19)], "Latitude axis")
        require(axes["lon"] == [266.125+i/4 for i in range(25)], "Longitude axis")
        dates = [date(year, 1, 1)+timedelta(days=i) for i in range(lo, hi+1)]
        require(axes["time"] == [(d-date(1800, 1, 1)).days for d in dates], "Time axis")
        for i, j, vals in re.findall(r"^\[(\d+)\]\[(\d+)\], (.+)$", text, re.M):
            row = list(map(float, vals.split(",")))
            key = dates[int(i)], int(j)
            require(len(row) == 25 and key not in grid and int(j) < 19, "Invalid grid row")
            grid[key] = row
        require(all((d, j) in grid for d in dates for j in range(19)), "Grid incomplete")
    return grid


def cell(lat, lon):
    # Cell containing the observation. Boundaries go north/east.
    return floor((lat+3)*4), floor((lon+94)*4)


def local(grid, d, cells):
    estimates = []
    for j, k in cells:
        require(1 <= j < 18 and 1 <= k < 24, "Off grid")
        vals = [grid[d, a][b] for a in range(j-1, j+2) for b in range(k-1, k+2)]
        wet = [v for v in vals if -25 <= v <= 25]
        if len(wet) < 3:
            return None
        estimates.append(mean(wet))
    return mean(estimates)


def histogram(vectors):
    h = Counter(min(10, len(v)+1) for v in vectors)
    return [h[i] for i in range(2, 11)]


def distance(a, b):
    x, y = map(radians, a)
    u, v = map(radians, b)
    h = sin((x-u)/2)**2 + cos(x)*cos(u)*sin((y-v)/2)**2
    return 12742*asin(sqrt(h))


def write(folder, name, header, rows):
    with (folder/name).open("w", encoding="utf-8", newline="") as stream:
        out = csv.writer(stream, lineterminator="\n")
        out.writerow(header)
        out.writerows(rows)


def build(root, dest, fetch=False):
    days = read_days(cached(root, PAC, "https://osf.io/download/9hwmj/?version=2", fetch))
    grid = ocean(root, days, fetch)
    hist, env, pairs, sites = [], [], [], {}
    groups = defaultdict(list)
    unknown = 0
    for d, rows in sorted(days.items()):
        known = [r for r in rows if r["clan_name"] != "#N/A"]
        unknown += len(rows) - len(known)
        if not known:
            continue
        require(len({(r["grpvar"], r["clan_name"]) for r in known}) == 1, "Mixed date")
        clan = known[0]["clan_name"]
        coords = {(float(r["latitude"]), float(r["longitude"])) for r in known}
        cells = sorted({cell(*p) for p in coords})
        sites[d] = tuple(median(v) for v in zip(*sorted(coords)))
        vals = {lag: local(grid, d+timedelta(days=lag), cells) for lag in LAGS}
        require(None not in vals.values(), f"Insufficient wet cells at {d}. Review eligibility.")
        pre = mean(vals[i] for i in (-3, -2, -1))
        env.append([d, len(cells), round(pre, 5)] + [round(vals[t], 5) for t in LAGS])
        vectors = []
        for r in known:
            v = tuple(float(r[f"ICI{i}"]) for i in range(1, int(r["nclicks"])))
            require(v and min(v) > 0, "Invalid intervals")
            vectors.append(v)
        hist.append([d, clan, len(known), *histogram(vectors), *histogram(set(vectors))])
        if len(known) >= 20:
            groups[clan, d.year].append(d)
    selected = set()
    for (clan, year), dates in sorted(groups.items()):
        if len(dates) < 5:
            continue
        selected.update(dates)
        for a, b in combinations(dates, 2):
            x, y = sites[a], sites[b]
            pairs.append([year, clan, a, b, (b-a).days, round(distance(x, y), 3),
                          round(abs(x[0]-y[0]), 5), round(abs(x[1]-y[1]), 5)])
    total = sum(row[2] for row in hist if row[0] in selected)
    print(f"Unassigned: {unknown}. Linked: {len(hist)} days / {sum(r[2] for r in hist)} codas.")
    print(f"Primary: {len(selected)} days / {total} codas / {len(pairs)} dependent pairs.")
    require((unknown,len(hist),len(selected),total,len(pairs)) == (306,103,75,7927,338), "Audit failed")
    dest.mkdir(parents=True, exist_ok=True)
    write(dest, "codas.csv", ["date","clan","n"] + ["n"+i for i in BINS] +
          ["unique"+i for i in BINS], hist)
    write(dest, "ocean.csv", ["date","cells","prior3_c","minus7","minus3","minus2",
          "minus1","same_day","plus1","plus7"], env)
    write(dest, "pairs.csv", ["year","clan","date_a","date_b","days","km","dlat","dlon"], pairs)


if __name__ == "__main__":
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("cache", type=Path)
    arg.add_argument("--fetch", action="store_true", help="Download missing originals with curl")
    arg.add_argument("--check", action="store_true", help="Compare rebuild to committed CSVs")
    args = arg.parse_args()
    root = args.cache.expanduser().resolve()
    require(not root.is_relative_to(HERE.parents[1]), "Use an input folder outside the repo")
    root.mkdir(exist_ok=True, parents=True)
    if args.check:
        with tempfile.TemporaryDirectory() as tmp:
            build(root, Path(tmp), args.fetch)
            for name in ("codas.csv", "ocean.csv", "pairs.csv"):
                require((Path(tmp)/name).read_bytes() == (HERE/"data"/name).read_bytes(), name)
            print("All three CSVs match.")
    else:
        build(root, HERE/"data", args.fetch)
