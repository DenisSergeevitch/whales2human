"""Reconstruct the T-686 source cache. The release manifest pins normalised responses."""

import csv
import hashlib
import json
import subprocess
import time
from calendar import monthrange
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
PSL = "https://psl.noaa.gov/thredds/dodsC/Datasets/"
CCI = "https://www.oceancolour.org/thredds/dodsC/CCI_ALL-v6.0-DAILY.ascii?"
ERA = [
    "temperature_2m_mean",
    "relative_humidity_2m_mean",
    "pressure_msl_mean",
    "wind_speed_10m_mean",
    "wind_speed_10m_max",
    "wind_direction_10m_dominant",
    "cloud_cover_mean",
    "precipitation_sum",
    "shortwave_radiation_sum",
]
GODAS = ("pottmp", "salt", "ucur", "vcur", "dbss_obml", "dbss_obil", "sshg")
DAYS = HERE.parent / "data" / "codas.csv"
EPOCH = date(1970, 1, 1)


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def read(path):
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def inputs(cache):
    for line in (HERE.parent / "inputs.sha256").read_text().splitlines():
        sha, name = line.split()
        if digest((cache / name).read_bytes()) != sha:
            raise ValueError(f"Bad GAL-SST source {name}")
    for line in (HERE.parent / "outputs.sha256").read_text().splitlines():
        sha, name = line.split()
        if digest((HERE.parent / name).read_bytes()) != sha:
            raise ValueError(f"Bad GAL-SST table {name}")
    keep = {r["date"]: r["clan"] for r in read(DAYS)}
    sites = defaultdict(set)
    for r in read(cache / "pacific_coda_data.csv"):
        key = r["date"]
        if (
            r["loc"] == "GAL"
            and key in keep
            and key[:4] == r["year"]
            and r["clan_name"] == keep[key]
        ):
            sites[date.fromisoformat(key)].add((float(r["latitude"]), float(r["longitude"])))
    if len(sites) != 103:
        raise ValueError("Check date selection")
    return dict(sorted(sites.items()))


def centre(points):
    return tuple(median(col) for col in zip(*points))


def weather(sites):
    batches = defaultdict(set)
    for d, points in sites.items():
        cell = tuple(round(x * 4) / 4 for x in centre(points))
        batches[d.replace(day=1)].add(cell)
    for start, cells in sorted(batches.items()):
        stop = start.replace(day=monthrange(start.year, start.month)[1])
        ordered = sorted(cells)
        for i in range(0, len(cells), 8):
            group = ordered[i : i + 8]
            lat, lon = [",".join(map(str, c)) for c in zip(*group)]
            url = (
                f"https://archive-api.open-meteo.com/v1/archive?latitude={lat}&longitude={lon}"
                f"&start_date={start - timedelta(days=3)}&end_date={stop}&daily={','.join(ERA)}"
                f"&models=era5&wind_speed_unit=ms&cell_selection=nearest&elevation={','.join(['nan'] * len(group))}"
            )
            yield f"era-{start:%Y%m}-{i}.json", url, group


def bathy(sites):
    # Request a coarse stencil instead of sending raw archive coordinates.
    pts = set()
    for points in sites.values():
        a, b = [round(x * 20) for x in centre(points)]
        pts.update((a + i, b + j) for i in (-1, 0, 1) for j in (-1, 0, 1))
    for k in range(0, len(pts), 64):
        batch = sorted(pts)[k : k + 64]
        coords = "%7C".join(f"{i / 20:.2f},{j / 20:.2f}" for i, j in batch)
        yield (
            f"etopo-{k:04}.json",
            f"https://api.opentopodata.org/v1/etopo1?locations={coords}&interpolation=bilinear",
            batch,
        )


def sources(sites):
    yield (
        "social.xlsx",
        "https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0353342.s001&type=supplementary",
    )
    yield "enso.txt", "https://www.cpc.ncep.noaa.gov/data/indices/ersst5.nino.mth.91-20.ascii"
    for year in sorted({(d + timedelta(days=k)).year for d in sites for k in (-10, 0, 10)}):
        yield f"moon-{year}.json", f"https://aa.usno.navy.mil/api/moon/phases/year?year={year}"
    for year in sorted({d.year for d in sites}):
        for v in GODAS:
            levels = "%5B0:1:31%5D" if v in GODAS[:4] else ""
            yield (
                f"{v}-{year}.txt",
                (
                    f"{PSL}godas/{v}.{year}.nc.ascii?{v}%5B0:1:5%5D{levels}"
                    "%5B214:1:228%5D%5B265:1:272%5D"
                ),
            )
    by_year = defaultdict(set)
    for day in sites:
        for i in range(-7, 1):
            t = day + timedelta(days=i)
            by_year[t.year].add(t.timetuple().tm_yday - 1)
    for y, days in sorted(by_year.items()):
        for v, key in [("sst", "mean"), ("err", "err")]:
            yield (
                f"{v}-{y}.txt",
                (
                    f"{PSL}noaa.oisst.v2.highres/sst.day.{key}.{y}.nc.ascii?"
                    f"{v}%5B{min(days)}:1:{max(days)}%5D%5B348:1:366%5D%5B1064:1:1088%5D"
                ),
            )
    for name, url, _ in weather(sites):
        yield name, url
    for name, url, _ in bathy(sites):
        yield name, url


def normalize(name, b):
    if name.endswith(".json"):
        j = json.loads(b)
        for row in j if isinstance(j, list) else [j]:
            if row.get("error"):
                raise ValueError("API error")
            row.pop("generationtime_ms", None)
        return json.dumps(j, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    if name == "enso.txt":
        return (
            b"\n".join(
                b" ".join(s.split())
                for s in b.splitlines()
                if s.split() and s.split()[0].isdigit() and 1984 <= int(s.split()[0]) <= 2014
            )
            + b"\n"
        )
    if name.endswith(".txt") and not b.startswith(b"Dataset {"):
        raise ValueError("Expected OPeNDAP")
    if name == "social.xlsx" and not b.startswith(b"PK"):
        raise ValueError("Expected workbook")
    return b


def load_one(cache, item, expected=None):
    name, url = item
    path = cache / name
    if not path.exists():
        for attempt in range(3):
            try:
                b = subprocess.check_output(
                    [
                        "curl",
                        "-fsSL",
                        "--globoff",
                        "--proto",
                        "=https",
                        "--max-time",
                        "90",
                        "--max-filesize",
                        "16000000",
                        url,
                    ]
                )
                b = normalize(name, b)
                if expected and digest(b) != expected[name]:
                    raise RuntimeError(f"Source drift: {name}")
                path.write_bytes(b)
                print("Fetched", name, flush=True)
                break
            except (subprocess.CalledProcessError, ValueError):
                if attempt == 2:
                    raise
                time.sleep(3 * (attempt + 1))
    if expected and digest(path.read_bytes()) != expected[name]:
        raise RuntimeError(f"Check cached file {name}")


OPTICS = ("kd_490", "aph_443", "adg_443", "bbp_443")


def colour(var="chlor_a"):
    # Version 6.0 DAILY, time indices from the project axis (verified again on read).
    prefix = "cci" if var == "chlor_a" else var
    for lo, hi in [
        (523, 540),
        (541, 557),
        (957, 964),
        (5606, 5621),
        (5663, 5673),
        (5947, 5955),
        (6009, 6026),
        (6057, 6074),
    ]:
        yield (
            f"{prefix}-{lo}.txt",
            CCI + f"{var}%5B{lo}:1:{hi}%5D%5B2112:1:2232%5D%5B2064:1:2208%5D",
        )


def prepare(root, fetch=False):
    """Check all cached objects, fetching missing items only by explicit request."""
    sites = inputs(root)
    cache = root / "context"
    jobs = list(sources(sites)) + [("cci-time.txt", CCI + "time%5B0:1:6600%5D")]
    for var in ("chlor_a", *OPTICS):
        jobs.extend(colour(var))
    manifest = (HERE / "inputs.sha256").read_text().splitlines()
    expected = {name: sha for sha, name in (line.split() for line in manifest)}
    if len(jobs) != len(expected) or set(expected) != {name for name, _ in jobs}:
        raise ValueError("Check source manifest")
    if fetch:
        cache.mkdir(exist_ok=True)
    missing = [item for item in jobs if not (cache / item[0]).exists()]
    if missing and not fetch:
        raise FileNotFoundError(f"{missing[0][0]} missing. Use --fetch to populate cache.")
    if missing:

        def collect(items, delay):
            for item in items:
                load_one(cache, item, expected)
                time.sleep(delay)

        # Keep each service's requests sequential. Respect the free ETOPO limit.
        groups = defaultdict(list)
        for item in missing:
            groups[item[1].split("/")[2]].append(item)
        with ThreadPoolExecutor(max_workers=5) as pool:
            jobs_by_host = [
                pool.submit(collect, group, 1.15 if "opentopodata" in host else 0.3)
                for host, group in groups.items()
            ]
            for job in jobs_by_host:
                job.result()
    for name, sha in expected.items():
        if digest((cache / name).read_bytes()) != sha:
            raise ValueError(f"Bad context input {name}")
    return sites, cache
