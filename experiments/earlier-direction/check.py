"""Rebuild cases with T-3234's second reader. Check each published loss."""
from collections import defaultdict
import csv
from datetime import timedelta
import hashlib
from math import isclose, log
from pathlib import Path
import runpy
from statistics import mean

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT = HERE.with_name("recheck-adeon-new-track-directional-pace")


def usable(row):
    return (row and int(row["clicks"]) >= 20 and row["bearing"]
            and .35 <= float(row["interval"] or 0) <= 2)


def good(key, rec, tracks, name):
    stop = reader["moment"](key) + timedelta(seconds=int(rec["seconds"]))
    if name in ("VAC2018-510", "VAC2019-510"):
        lift = "20190711T134700Z" if name == "VAC2018-510" else "20200630T164700Z"
        if stop >= reader["moment"](lift):
            return False
        if any(float(t["interval"] or 0) >= 1.4 and float(t["low"] or 0) >= .9 for t in tracks):
            return False
    return all(int(t["steady"]) >= 60 and .5 <= float(t["uneven"] or 0) < 10 for t in tracks)


def controls(name, cases, inventory, sperm):
    records, tracks, minutes = (reader["table"](ROOT, kind, name)
                                for kind in ("recordings", "whales", "minutes"))
    dates = defaultdict(list)
    for stamp in records.keys() & inventory:
        dates[stamp[:8]].append(stamp)
    for r in cases:
        key, j = r["stamp"], r["a"]
        focal = [t for t in tracks[key] if int(t["whale"]) in (r["source"], r["recipient"])]
        r["clean"] = int((name, key[:8]) in sperm and good(key, records[key][0], focal, name))
        for m in minutes[key]:
            if int(m["whale"]) == r["source"] and int(m["minute"]) == j-1 and usable(m):
                r["first"] = log(float(m["interval"]))
        choices = []
        for stamp in dates[key[:8]]:
            rec, = records[stamp]
            seconds = int(rec["seconds"])
            age = (reader["moment"](key) - reader["moment"](stamp)).total_seconds()
            if not seconds <= age <= seconds + 10800 or seconds < (j + 1) * 60:
                continue
            if float(rec["fit"] or 0) < 70:
                continue
            for m in minutes.get(stamp, []):
                if int(m["minute"]) != j or not usable(m) or float(m["loud"] or 0) < 15:
                    continue
                t, = [t for t in tracks[stamp] if t["whale"] == m["whale"]]
                if good(stamp, rec, [t], name):
                    choices.append((age-seconds, age, -float(m["loud"]), int(m["whale"]),
                                    stamp, log(float(m["interval"]))))
        if choices:
            _, _, _, track, stamp, r["c"] = min(choices)
            r["donor"] = f"{stamp}/{track}"


def expected(family, r):
    columns = [r["recorder"], r["stamp"], r["source"], r["recipient"], r["a"],
               r["status"], r.get("donor", "-"), r["clean"]]
    if "c" not in r or r["y"] is None:
        return columns + ["-"] * 7
    a, b, c = r["cue"], r["x"], r["c"]
    trend = sorted([log(1.1), r["pre"] - r["pre_prev"], -log(1.1)])[1]
    residual = r["y"] - b - trend

    def error(z):
        return abs(residual - sorted([z - b, log(.8), log(1.25)])[1] / 4)

    opposite = (a < b < c or c < b < a)
    columns += [int(opposite), abs(r["y"] - b), abs(residual), error(a), error(c)]
    if family == "new" and "first" in r:
        z = r["first"]
        return columns + [error(z), int(z < b < a or a < b < z)]
    return columns + ["-", "-"]


def verify():
    panels, sessions = reader["rebuild"](ROOT)
    _, inventory, _ = reader["prepare"](ROOT)
    with (ROOT / "experiments/whale-minutes/days.csv").open() as f:
        sperm = {(r["recorder"], r["day"]) for r in csv.DictReader(f) if r["kind"] == "sperm"}
    lines = (HERE / "results.txt").read_text().splitlines()
    published = iter(line.split() for line in lines if len(line.split()) == 15
                     and line.split()[5] in {"measured", "target_pace_missing",
                                            "target_support_short", "target_bearing_change"})
    for family, rows in zip(("new", "continuing"), panels, strict=True):
        groups = defaultdict(list)
        opposing = set()
        bounds = defaultdict(list)
        first = defaultdict(list)
        later = defaultdict(list)
        switches = 0
        for name in sorted(set(r["recorder"] for r in rows)):
            controls(name, [r for r in rows if r["recorder"] == name], inventory[name], sperm)
        for r in rows:
            values = expected(family, r)
            for value, actual in zip(values, next(published), strict=True):
                if isinstance(value, float):
                    equal = isclose(value, float(actual), rel_tol=0, abs_tol=5.01e-10)
                else:
                    equal = str(value) == actual
                if not equal:
                    raise ValueError((family, r["stamp"], value, actual))
            if values[8] == "-":
                continue
            site = r["recorder"][:3]
            g = site, sessions[site, r["stamp"][:8]]
            groups[g].append(values[12] - values[11])
            if values[8]:
                opposing.add(g)
            if values[13] != "-":
                first[g].append(values[12] - values[13])
                later[g].append(values[12] - values[11])
                switches += values[14]
                bounds[g].append(values[12] - max(values[11], values[13]))
        print(family, "verified", len(rows), "paired", sum(map(len, groups.values())),
              "groups", len(groups), "opposing groups", len(opposing),
              "gain", round(mean(map(mean, groups.values())), 7))
        if bounds:
            print("two bins", sum(map(len, first.values())), "reversals", switches,
                  "first gain", round(mean(map(mean, first.values())), 7),
                  "later gain", round(mean(map(mean, later.values())), 7))
            print("worst timing gain", round(mean(map(mean, bounds.values())), 7))
    if next(published, None):
        raise ValueError("Extra published decisions")


if __name__ == "__main__":
    path = PARENT / "check.py"
    if hashlib.sha256(path.read_bytes()).hexdigest() != "74169d85b35a3febc0c8c5f37fdcc8c5fb0e6ddd129b748c881b0668786365d4":
        raise ValueError("Changed T-3234 reader")
    reader = runpy.run_path(str(path))
    verify()
