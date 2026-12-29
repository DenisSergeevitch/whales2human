"""Which published slow-click recordings have a simultaneous ship record?"""

import csv
import gzip
from bisect import bisect_left
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

E = Path(__file__).resolve().parents[1]
W = E / "whale-minutes"
G = W / "gulf/ours"
L = E / "slow-listeners"


def read(path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt") as f:
        return list(csv.DictReader(f))


def time(stamp):
    return int(
        datetime.strptime(stamp.split(".")[-1], "%Y%m%dT%H%M%SZ")
        .replace(tzinfo=UTC)
        .timestamp()
    )


def label(t):
    return datetime.fromtimestamp(t, UTC).strftime("%Y%m%dT%H%M%SZ")


def audit(year, pair):
    r = next(r for r in read(G / "recorders.csv") if r["recorder"] == year)
    assert r["place"] == "Northeast Channel" and int(r["samples_per_s"]) == 16000
    days = {
        time(year + "0601T000000Z") // 86400 + d
        for d in range(0, 122, 1 if year == "2022" else 3)
        if year != "2024" or d >= 30
    }
    print(year, r["amar"], "scheduled days with files", len(days))
    points, bearings = (
        [s for s in read(G / f"ships-{name}.csv.gz") if s["recorder"] == year]
        for name in ("passed", "heard")
    )
    ais, sound = ({time(s["recording"]) for s in rows} for rows in (points, bearings))
    joint = ais & sound
    dates = {t // 86400 for t in joint}
    seconds = sorted({time(s["recording"]) + int(s["second"]) for s in points})
    print(
        "AIS rows/files, directions/files, joint files/days, off schedule",
        len(points),
        len(ais),
        len(bearings),
        len(sound),
        len(joint),
        len(dates),
        len(dates - days),
    )
    lengths = {}
    groups = {}
    for tag, fmt, slow in [
        ("2038", str(L / (year + "-{}.csv")), "bouts"),
        ("2986", str(W / "{}" / (year + ".csv.gz")), "slow"),
    ]:
        for name in ("recordings", slow):
            rows = read(Path(fmt.format(name)))
            files = set()
            for row in rows:
                if tag == "2038":
                    assert row["recording"].startswith(r["amar"] + ".")
                t = time(row["recording"])
                files.add(t)
                if name == "recordings":
                    lengths[t] = max(lengths.get(t, 0), int(row["seconds"]))
            groups[tag + name] = files
            print(tag, name, "rows", len(rows))
        assert files <= groups[tag + "recordings"]
    listeners = defaultdict(set)
    for row in read(L / f"{year}-listeners.csv"):
        if row["who"] == "listener":
            listeners[time(row["recording"])].add(row["bearing"])
    groups["two+"] = {t for t, b in listeners.items() if len(b) >= 2} & groups[
        "2038bouts"
    ]
    groups["union"] = groups["2038bouts"] | groups["2986slow"]
    groups["pair"] = {time(pair)}
    assert groups["pair"] <= groups["union"]
    print("group files days nominal same_day exact miss minus1200 plus1200 padded")
    for key, group in groups.items():
        padded = set()
        for t in group:
            i = bisect_left(seconds, t - 182)
            if i < len(seconds) and seconds[i] < t + lengths[t] + 182:
                padded.add(t)
        print(
            key,
            len(group),
            len({t // 86400 for t in group}),
            *(sum(t // 86400 in d for t in group) for d in (days, dates)),
            len(group & joint),
            len(group - joint),
            *(sum(t + s in joint for t in group) for s in (-1200, 1200)),
            len(padded),
        )
        if key == "union":
            print(
                "exact",
                sorted(map(label, group & joint)),
                "padded",
                sorted(map(label, padded)),
            )
    t = time(pair)
    near = min(seconds, key=lambda x: abs(t - x))
    print(pair, "nearest report", label(near), "signed seconds from start", near - t)


if __name__ == "__main__":
    for stamp in ("20220526T142110Z", "20230817T172138Z", "20240622T004124Z"):
        audit(stamp[:4], stamp)
