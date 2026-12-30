"""T-5034. From T-2986 clicks to matched bearings and a daily summary."""

import csv
import gzip
import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
TABLES = HERE.parent / "whale-minutes"
SITES = ("SAV2018-509", "BLE2019-705")


def verify(folder):
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        path = folder / name if name.endswith(".parquet") else Path(name)
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Wrong version of {name}")


def rows(site, kind):
    with gzip.open(TABLES / kind / f"{site}.csv.gz", "rt") as f:
        yield from csv.DictReader(f)


def selected(site, loud, count):
    with (TABLES / "days.csv").open() as f:
        days = {
            r["day"]
            for r in csv.DictReader(f)
            if r["recorder"] == site and r["kind"] == "sperm"
        }
    slow = {r["recording"] for r in rows(site, "slow")}
    tracks = defaultdict(set)
    for r in rows(site, "whales"):
        if (
            int(r["steady"] or 0) >= 60
            and 0.5 <= float(r["uneven"] or 0) < 10
            and (not loud or float(r["loud"] or 0) >= 20)
        ):
            tracks[r["recording"]].add(int(r["whale"]))
    keep = {}
    for r in rows(site, "recordings"):
        rec = r["recording"]
        day = rec[:8]
        t = datetime.strptime(rec, "%Y%m%dT%H%M%SZ")
        if site == SITES[1] and (
            day < "20191114" or day in {"20200126", "20200322", "20200706"}
        ):
            count["date"] += 1
        elif t.hour * 3600 + t.minute * 60 + t.second + float(r["seconds"]) >= 86400:
            count["midnight"] += 1
        elif day not in days:
            count["kind"] += 1
        elif float(r["fit"] or 0) < 70:
            count["fit"] += 1
        elif rec in slow:
            count["slow"] += 1
        elif len(tracks[rec]) < 2:
            count["tracks"] += 1
        else:
            keep[rec] = tracks[rec]
            count["files"] += 1
            count["roles"] += len(tracks[rec])
    return keep


def read_clicks(folder, site, keep):
    groups = defaultdict(list)
    columns = ["recording", "second", "whale", "bearing", "loud"]
    table = pq.read_table(
        folder / f"{site}.parquet",
        columns=columns,
        filters=[("echo", "=", False), ("whale", ">=", 0)],
    )
    for rec, t, w, angle, level in zip(*(c.to_pylist() for c in table.columns)):
        if rec in keep and w in keep[rec]:
            groups[rec].append(
                (round(t * 16000), w, round(angle * 10), round(level * 10))
            )
    return groups


def wrap(x):
    return (x + 1800) % 3600 - 1800


def pairs(clicks, roles, count):
    by_role = defaultdict(list)
    for mark in sorted(clicks):
        if mark[1] in roles:
            by_role[mark[1]].append(mark)
    count["marks"] += sum(map(len, by_role.values()))
    for b, own in by_role.items():
        other = sorted(m for w in by_role if w != b for m in by_role[w])
        controls, cases = [], []
        for left, mid, right in zip(own, own[1:], own[2:]):
            t, _, bearing, level = mid
            count["triples"] += 1
            if not (5600 <= t - left[0] <= 16000 and 5600 <= right[0] - t <= 16000):
                count["gaps"] += 1
                continue
            arc = wrap(right[2] - left[2])
            if abs(arc) > 50:
                count["flanks"] += 1
                continue
            ref = left[2] + arc / 2
            # Integer twentieths of a degree, including half-step midpoints.
            error = int(2 * abs(wrap(bearing - ref)))
            start = bisect_left(other, (t - 1600,))
            end = bisect_left(other, (t + 1601,))
            if start == end:
                controls.append((t, level, error))
                count["controls"] += 1
                continue
            a = min(other[start:end], key=lambda m: (abs(t - m[0]), m[0], m[1]))
            if not 128 <= abs(t - a[0]) <= 400:
                count["lag"] += 1
            elif abs(wrap(a[2] - ref)) < 200:
                count["angle"] += 1
            else:
                cases.append((t, level, error, a))
        times = [c[0] for c in controls]
        for t, level, error, a in cases:
            lo, hi = bisect_left(times, t - 160000), bisect_right(times, t + 160000)
            match = min(
                (c for c in controls[lo:hi] if abs(level - c[1]) <= 30),
                key=lambda c: (abs(t - c[0]), c[0]),
                default=None,
            )
            order = "after" if t > a[0] else "before"
            count[order if match else "unmatched_" + order] += 1
            yield (
                order,
                b,
                t,
                a[1],
                a[0],
                error,
                match[0] if match else "",
                match[2] if match else "",
            )


def run(folder):
    verify(folder)
    with (folder / "cases.csv").open("w") as f, (folder / "daily.csv").open("w") as g:
        cases = csv.writer(f, lineterminator="\n")
        daily = csv.writer(g, lineterminator="\n")
        cases.writerow(
            [
                "site",
                "screen",
                "recording",
                "order",
                "B",
                "t",
                "A",
                "u",
                "deviation",
                "control",
                "baseline",
            ]
        )
        daily.writerow(["site", "screen", "day", "order", "n", "deviation", "baseline"])
        for site in SITES:
            for screen in ("all", "loud"):
                count = Counter()
                keep = selected(site, screen == "loud", count)
                if screen == "all":
                    groups = read_clicks(folder, site, keep)
                totals = defaultdict(Counter)
                for rec, roles in sorted(keep.items()):
                    for row in pairs(groups[rec], roles, count):
                        cases.writerow((site, screen, rec, *row))
                        if row[-1] != "":
                            totals[rec[:8], row[0]].update(
                                n=1, deviation=row[5], baseline=row[-1]
                            )
                for (day, order), c in sorted(totals.items()):
                    daily.writerow(
                        (
                            site,
                            screen,
                            day,
                            order,
                            c["n"],
                            c["deviation"],
                            c["baseline"],
                        )
                    )
                print(site, screen, dict(count))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
