"""Optimistic simultaneous coverage of T-2986 directions. Standard library only."""
import csv
import gzip
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from hashlib import sha256
from itertools import combinations
from math import acos, atan2, cos, degrees, hypot, radians, sin
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "whale-minutes"
STAGES = ("pair", "repeat", "pace", "screened")
EPS = 1e-8


def verify():
    sites = []
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if sha256((DATA / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Changed input {name}")
        if name.startswith("minutes/"):
            sites.append(Path(name).name.split(".")[0])
    return sites


def rows(table, site):
    with gzip.open(DATA / table / (site + ".csv.gz"), "rt") as source:
        yield from csv.DictReader(source)


def radius(angles):
    """Minimum enclosing half-angle with axis elevation fixed to 75 degrees."""
    tilt = radians(15)
    curves, candidates = [], []
    for bearing, height in angles:
        b, h = radians(bearing), radians(height)
        r = cos(h) * sin(tilt)
        curves.append((r * cos(b), r * sin(b), sin(h) * cos(tilt)))
        candidates.append(b)
    for first, second in combinations(curves, 2):
        a, b, c = (i - j for i, j in zip(first, second))
        norm = hypot(a, b)
        if norm and abs(c) <= norm + 1e-14:
            delta = acos(max(-1, min(1, -c / norm)))
            candidates.extend((atan2(b, a) - delta, atan2(b, a) + delta))
    best = max(min(a*cos(x) + b*sin(x) + c for a, b, c in curves) for x in candidates)
    return degrees(acos(max(-1, min(1, best))))


def screened(site, start, m, rec, tracks, kind):
    if (site in ("HAT2018-381", "VAC2019-510") or kind != "sperm"
            or float(rec["fit"] or 0) < 70 or int(rec["seconds"]) < 60*(m+1)):
        return False
    last = {"VAC2018-506": datetime(2018, 6, 26, 21, 30),
            "VAC2018-510": datetime(2019, 7, 11, 13, 47)}
    if site in last and start + timedelta(seconds=int(rec["seconds"])) > last[site]:
        return False
    for t in tracks:
        if int(t["steady"] or 0) < 60 or not 0.5 <= float(t["uneven"] or 0) < 10:
            return False
        if site == "VAC2018-510" and (not t["interval"] or not t["low"] or
                                      (float(t["interval"]) >= 1.4 and float(t["low"]) >= 0.9)):
            return False
    return True


def cases(site, days):
    recs = {r["recording"]: r for r in rows("recordings", site)}
    tracks = {(r["recording"], r["whale"]): r for r in rows("whales", site)}
    minutes = defaultdict(dict)
    for r in rows("minutes", site):
        if int(r["clicks"]) > 0:
            group = minutes[r["recording"], int(r["minute"])]
            assert r["whale"] not in group
            group[r["whale"]] = r
    for (stamp, m), group in minutes.items():
        prev = minutes.get((stamp, m-1), {})
        for a, b in combinations(sorted(group, key=int), 2):
            key = (site, stamp, m, a, b)
            now = [group[a], group[b]]
            yield "pair", key, now
            if a not in prev or b not in prev:
                continue
            history = [prev[a], prev[b], *now]
            yield "repeat", key, history
            if all(x["interval"] for x in history):
                yield "pace", key, history
                start = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")
                if screened(site, start, m, recs[stamp], [tracks[stamp, i] for i in (a, b)],
                            days.get((site, stamp[:8]))):
                    yield "screened", key, history


def timing(key):
    site, stamp, m, *_ = key
    if site == "JAX2020-495":
        return (0, 0, 0)
    burst = 0 if site in ("HAT2017-509", "JAX2017-504") else 47*60
    t = int(stamp[11:13])*60 + int(stamp[13:15]) + (m-1)*60
    return (1, (t-burst) % 3600 <= 600, (t-burst-1800) % 3600 <= 600)


def describe(label, entries):
    known = [(r, k, h) for k, (r, h) in entries.items() if r is not None]
    recordings = {(k[0], k[1]) for k in entries}
    dates = {s[:8] for _, s in recordings}
    fit = sum(r <= 6+EPS for r, _, _ in known)
    loose = sum(h >= 39 for _, _, h in known)
    best = f"{min(known)[0]:.4f}" if known else "-"
    high = max((h for _, _, h in known), default="-")
    print(label, len(entries), len(recordings), len(dates), len(entries)-len(known),
          fit, best, loose, high)
    if label.startswith("all") and known:
        print(" closest", *min(known)[1])
    if label.endswith("pace"):
        times = [timing(k) for k in entries]
        print(" scheduled / nominal / shifted", *(sum(x[i] for x in times) for i in range(3)))


def main():
    assert radius([(0, 75), (0, 75)]) < 1e-5
    assert abs(radius([(0, 75), (180, 75)]) - degrees(acos(cos(radians(15))**2))) < EPS
    assert 0 < radius([(179, 75), (-179, 75)]) < 1
    assert abs(radius([(0, 69), (0, 81)]) - 6) < EPS
    sites = verify()
    with (DATA / "days.csv").open() as source:
        days = {(r["recorder"], r["day"]): r["kind"] for r in csv.DictReader(source)}
    groups = {stage: {} for stage in STAGES}
    for site in sites:
        for stage, key, records in cases(site, days):
            result = None, None
            if all(r["height"] and r["bearing"] for r in records):
                angles = [(float(r["bearing"]), float(r["height"])) for r in records]
                result = radius(angles), min(abs(h) for _, h in angles)
            groups[stage][key] = result
    print("sample cases recordings dates unknown fit radius_deg relaxed max_min_abs_height")
    counts = Counter(k[1][:8] for k in groups["pace"])
    busy = min(counts, key=lambda d: (-counts[d], d))
    for stage, values in groups.items():
        describe("all-" + stage, values)
        describe("without-" + busy + "-" + stage, {k:v for k,v in values.items() if k[1][:8] != busy})
        for site in sites:
            describe(site + "-" + stage, {k:v for k,v in values.items() if k[0] == site})


if __name__ == "__main__":
    main()
