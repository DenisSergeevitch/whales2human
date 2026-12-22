"""Recreate public, version-pinned input subsets outside the repository."""

import re
import subprocess
import sys
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from math import floor
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
sys.path.insert(0, str(PARENT / "context"))
import acquire as base  # noqa: E402

DAY = timedelta(days=1)
COLOUR = ("chlor_a", *base.OPTICS)
RAW = "https://raw.githubusercontent.com/Project-CETI/"
DIALOGUE = RAW + "sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/"
INITIAL = {
    "dialogues.csv": DIALOGUE + "sperm-whale-dialogues.csv",
    "dominica.csv": DIALOGUE + "DominicaCodas.csv",
    "retag.csv": "https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv",
    "ship.xlsx": RAW
    + "Database-for-ship-noise/3c0fe9dc49c08c315995ae92e4de9045e07f2b82/Results.xlsx",
    "lat.txt": base.PSL + "godas/pottmp.1999.nc.ascii?lat,lon",
    "uv.txt": base.PSL + "godas/ucur.1999.nc.ascii?lat,lon",
    "time.txt": base.CCI + "time%5B0:1:7600%5D",
    "enso.txt": "https://www.cpc.ncep.noaa.gov/data/indices/ersst5.nino.mth.91-20.ascii",
    "social.xlsx": "https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0353342.s001&type=supplementary",
    "pacific_coda_data.csv": "https://osf.io/download/9hwmj/?version=2",
}


def require(ok, why):
    if not ok:
        raise ValueError(why)


def archive(root):
    groups = defaultdict(list)
    missing = defaultdict(int)
    for r in base.read(root / "pacific_coda_data.csv"):
        if len(r["date"]) != 10:
            missing["no_day"] += 1
            continue
        d = date.fromisoformat(r["date"])
        if d.year != int(r["year"]):
            missing["year_conflict"] += 1
            continue
        groups[r["loc"], d].append(r)
    require(missing == {"no_day": 36, "year_conflict": 1}, "S02 exclusions changed")
    return dict(sorted(groups.items()))


def positions(rs):
    return {
        (float(r["latitude"]), float(r["longitude"]))
        for r in rs
        if r["latitude"] not in ("NA", "#N/A", "Unk", "")
        and r["longitude"] not in ("NA", "#N/A", "Unk", "")
    }


def locations(root):
    known = {date.fromisoformat(r["date"]) for r in base.read(PARENT / "context" / "daily.csv")}
    data = defaultdict(dict)
    for (loc, d), rs in archive(root).items():
        if loc == "GAL" and d in known:
            continue
        pts = positions(rs)
        require(pts and all(abs(a) < 90 and abs(b) < 180 for a, b in pts), "Bad survey locations")
        data[loc][d] = pts
    return data


def axis(root, file, key):
    text = (root / file).read_text()
    return list(map(float, re.search(rf"^{key}\[\d+\]\n(.+)", text, re.MULTILINE)[1].split(",")))


def cells(points):
    return {(floor((a + 90) * 4), floor((b % 360) * 4)) for a, b in points}


def span(ix, pad=0):
    return f"%5B{min(ix) - pad}:1:{max(ix) + pad}%5D"


def sst_requests(loc, sites):
    # Bound each query in time and space. Never substitute a different wet cell.
    chunks = []
    for d, points in sites.items():
        if d.year < 1982:
            continue
        if not chunks or d.year != chunks[-1][0].year or (d - chunks[-1][0]).days > 44:
            chunks.append([])
        chunks[-1].append(d)
    for i, chunk in enumerate(chunks):
        # Split a window spanning New Year across the two annual files.
        need = {d + j * DAY for d in chunk for j in range(-7, 8)}
        for yy in sorted({t.year for t in need}):
            indices = [(t - date(yy, 1, 1)).days for t in need if t.year == yy]
            ys, xs = zip(*(pt for d in chunk for pt in cells(sites[d])))
            suffix = span(indices) + span(ys, 1) + span(xs, 1)
            for v, k in [("anom", "anom"), ("sst", "mean"), ("err", "err")]:
                yield (
                    f"{loc}/oi-{i}-{yy}-{v}.txt",
                    base.PSL + f"noaa.oisst.v2.highres/sst.day.{k}.{yy}.nc.ascii?{v}" + suffix,
                    chunk,
                    v,
                )


def profiles(root, loc, sites):
    byyear = defaultdict(list)
    for d in sites:
        if d.year >= 1980:
            byyear[d.year].append(d)
    for year, dates in byyear.items():
        for v in base.GODAS:
            file = "uv.txt" if v in ("ucur", "vcur") else "lat.txt"
            lat, lon = axis(root, file, "lat"), axis(root, file, "lon")

            def near(seq, val):
                return min(range(len(seq)), key=lambda k: abs(seq[k] - val))

            pixels = {}
            for d in dates:
                a, b = base.centre(sites[d])
                pixels[d] = near(lat, a), near(lon, b % 360)
            ys, xs = zip(*pixels.values())
            levels = "%5B0:1:31%5D" if v in base.GODAS[:4] else ""
            suffix = span([d.month - 1 for d in dates]) + levels + span(ys) + span(xs)
            yield (
                f"{loc}/mo-{year}-{v}.txt",
                base.PSL + f"godas/{v}.{year}.nc.ascii?{v}" + suffix,
                pixels,
                v,
            )


def colour_requests(root, loc, sites):
    # Use native calendar rather than assuming a day per record.
    times = axis(root, "time.txt", "time")
    index = {base.EPOCH + int(t) * DAY: i for i, t in enumerate(times)}
    for d, pts in sites.items():
        if d < min(index):
            continue
        a, b = base.centre(pts)
        y, x = floor((90 - a) * 24), floor((180 + b) * 24)
        ti = [index[d - j * DAY] for j in range(8)]
        suffix = span(ti) + span([y], 8) + span([x], 10)
        yield f"{loc}/colour-{d}.txt", base.CCI + ",".join(k + suffix for k in COLOUR), d


def requests(root):
    places = locations(root)
    years = {(d + j * DAY).year for s in places.values() for d in s for j in (-10, 0, 10)}
    for year in sorted(years):
        yield f"moon-{year}.json", f"https://aa.usno.navy.mil/api/moon/phases/year?year={year}"
    for loc, sites in places.items():
        for fn in (base.weather, base.bathy):
            for name, url, _ in fn(sites):
                yield f"{loc}/{name}", url
        for name, url, _ in colour_requests(root, loc, sites):
            yield name, url
        for name, url, *_ in sst_requests(loc, sites):
            yield name, url
        for name, url, *_ in profiles(root, loc, sites):
            yield name, url


def normalize(name, b):
    if name == "enso.txt":
        return (
            b"\n".join(
                b" ".join(s.split())
                for s in b.splitlines()
                if s.split() and s.split()[0].isdigit() and 1977 <= int(s.split()[0]) <= 2017
            )
            + b"\n"
        )
    return base.normalize(name, b)


def download(root, item, manifest=None):
    name, url = item
    path = root / name
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        for attempt in range(3):
            try:
                data = subprocess.check_output(
                    [
                        "curl",
                        "-fsSL",
                        "--globoff",
                        "--proto",
                        "=https",
                        "--max-filesize",
                        "21000000",
                        "--max-time",
                        "120",
                        url,
                    ]
                )
                data = normalize(name, data)
                require(
                    manifest is None or base.digest(data) == manifest[name],
                    f"Source changed: {name}",
                )
                path.write_bytes(data)
                print("Fetched", name, flush=True)
                break
            except subprocess.CalledProcessError:
                if attempt == 2:
                    raise
                time.sleep(2 ** (attempt + 1))
    if manifest is not None:
        require(base.digest(path.read_bytes()) == manifest[name], f"Bad cached input: {name}")


DOM = {"retag.csv", "ship.xlsx", "dialogues.csv", "dominica.csv"}


def prepare(root, domain, fetch):
    """Refuse altered inputs before parsing archives or generating more requests."""
    table = (HERE / "inputs.sha256").read_text().splitlines()
    manifest = {name: sha for sha, name in (r.split() for r in table)}
    expected = {k: v for k, v in manifest.items() if (k in DOM) == (domain == "dominica")}

    def get(job):
        path = root / job[0]
        if not path.exists() and not fetch:
            raise FileNotFoundError(f"{path.name} missing. Run with --fetch")
        download(root, job, expected)

    first = [job for job in INITIAL.items() if job[0] in expected]
    for job in first:
        get(job)
    more = list(requests(root)) if domain == "pacific" else []
    require(
        len(expected) == len(first) + len(more) and set(expected) == set(dict(first + more)),
        "Input manifest mismatch",
    )
    jobs = defaultdict(list)
    for job in more:
        jobs[job[1].split("/")[2]].append(job)

    def run(items, pace):
        for item in items:
            missing = not (root / item[0]).exists()
            get(item)
            if missing:
                time.sleep(pace)

    with ThreadPoolExecutor(8) as pool:
        pending = []
        for host, items in jobs.items():
            count = 3 if host == "psl.noaa.gov" else 2 if host == "www.oceancolour.org" else 1
            for i in range(count):
                pending.append(
                    pool.submit(run, items[i::count], 1.2 if "topodata" in host else 0.45)
                )
        for f in pending:
            f.result()
