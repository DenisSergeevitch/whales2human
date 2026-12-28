"""Reconstruct the frozen T-2937 opener cases from the pinned source CSV."""
import csv
import hashlib
import math
import re
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

SOURCE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
KINDS = (
    "1+1+3", "5R1", "4R2", "10i", "5R2", "6i", "5R3", "8R", "3D", "9i",
    "7D2", "7i", "10R", "2+3", "6R", "9R", "4R1", "7D1", "8D", "7C", "1+31",
    "3R", "4D",
)
EXPECTED_DATES = {
    "2014-04-16": 2, "2014-04-29": 5, "2015-03-02": 14, "2015-03-19": 3,
    "2015-03-26": 6, "2015-03-31": 4, "2015-04-01": 1, "2015-04-10": 1,
    "2016-04-12": 4, "2016-04-24": 2, "2016-05-12": 3,
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encounter(row):
    tag_day = re.fullmatch(r"sw(\d{3})[a-z]", row["Tag"])
    require(tag_day is not None, "Unrecognized tag")
    day = date(int(row["Date"][-4:]), 1, 1) + timedelta(days=int(tag_day[1]) - 1)
    if re.fullmatch(r"\d\d-\d\d-\d{4}", row["Date"]):
        require(day == datetime.strptime(row["Date"], "%d-%m-%Y").date(), "Date mismatch")
    return day.isoformat()


def source_mark(row, index, start):
    try:
        clicks = int(row["nClicks"])
        focal = int(float(row["Focal"]))
        role = int(row["Whale"])
        kind = row["guy_coda_type"]
        if not 2 <= clicks <= 41 or focal not in (0, 1) or (role == 1) != (focal == 1):
            return None
        if kind not in KINDS:
            return None
        intervals = [float(row[f"ICI{i}"]) for i in range(1, clicks)]
        duration = sum(intervals)
        stated = float(row["Duration"])
        if not all(math.isfinite(i) and i > 0 for i in intervals):
            return None
        if not math.isfinite(stated) or stated <= 0 or abs(stated - duration) > .01:
            return None
        return dict(
            id=index, start=start, end=start + duration, duration=duration, clicks=clicks,
            first=intervals[0], spread=math.log(max(intervals) / min(intervals)),
            focal=focal, role=role, kind=kind,
        )
    except (ValueError, OverflowError):
        return None


def groups(path):
    path = Path(path)
    require(hashlib.sha256(path.read_bytes()).hexdigest() == SOURCE, "S19A checksum mismatch")
    with path.open(newline="", encoding="utf-8-sig") as f:
        rows = [(i, encounter(row), row) for i, row in enumerate(csv.DictReader(f))]
    counts = defaultdict(Counter)
    for _, day, row in rows:
        if row["Tag"] not in {"sw106a", "sw133b"}:
            counts[day][row["Tag"]] += 1
    selected = {
        day: min(tags, key=lambda tag: (-tags[tag], tag)) for day, tags in counts.items()
    }
    raw_groups = defaultdict(list)
    for i, day, row in rows:
        key = (day, row["Tag"], row["REC"], row["Bout"])
        if all(key) and key[1] == selected.get(day):
            raw_groups[key].append((i, row))
    for key, group in sorted(raw_groups.items()):
        try:
            starts = [(float(row["TsTo"]), i, row) for i, row in group]
        except ValueError:
            continue
        if not all(math.isfinite(t) for t, _, _ in starts):
            continue
        order = sorted(starts)
        yield key, [(t, source_mark(row, i, t)) for t, i, row in order]


def clean_runs(rows):
    collisions = set()
    for i, (_, mark) in enumerate(rows):
        if mark is None:
            continue
        for j in range(i + 1, len(rows)):
            t, later = rows[j]
            if t - mark["end"] >= .05:
                break
            if later is not None:
                collisions.update((i, j))
    runs, current = [], []
    for i, (_, mark) in enumerate(rows):
        barrier = mark is None or i in collisions
        if current and (barrier or mark["start"] - current[-1]["end"] > 60):
            runs.append(current)
            current = []
        if not barrier:
            current.append(mark)
    if current:
        runs.append(current)
    return runs


def log_time(value):
    return math.log1p(max(0, value))


def shape(mark):
    if mark is None:
        return [0.] * (5 + len(KINDS))
    return [
        1., float(mark["clicks"]), math.log(mark["duration"]), math.log(mark["first"]),
        mark["spread"], *(float(mark["kind"] == kind) for kind in KINDS),
    ]


def features(anchor, history):
    start = anchor["start"]
    focal = next((r for r in reversed(history) if r["focal"]), None)
    nonfocal = next((r for r in reversed(history) if not r["focal"]), None)
    own = next((r for r in reversed(history) if not r["focal"] and r["role"] == anchor["role"]), None)
    recent = [r for r in history if start - r["end"] <= 10]
    last = history[-5:]
    switches = sum(a["focal"] != b["focal"] for a, b in zip(last, last[1:]))
    x = [
        0., log_time(len(history)), log_time(start - history[-1]["end"]),
        *(log_time(start - r["end"] if r else 60) for r in (focal, nonfocal, own)),
        log_time(sum(r["focal"] for r in recent)),
        log_time(sum(not r["focal"] for r in recent)),
        switches / max(1, len(last) - 1),
        *shape(focal), *shape(own), *shape(nonfocal),
    ]
    z = shape(anchor) + [
        float(own is not None),
        float(own is not None and own["kind"] != anchor["kind"]),
        anchor["clicks"] - own["clicks"] if own else 0.,
        math.log(anchor["duration"] / own["duration"]) if own else 0.,
    ]
    return x, z


def history_at(anchor, earlier_runs, current_prior):
    return [
        mark for run in earlier_runs for mark in run if mark["end"] <= anchor["start"] - .05
    ] + current_prior


def full_cases(rows, screening):
    retained = {}
    runs = screening(rows)
    for j, run in enumerate(runs):
        for i in range(1, len(run) - 1):
            anchor, target = run[i:i + 2]
            if anchor["focal"] or anchor["start"] - run[i - 1]["end"] < 5:
                continue
            history = history_at(anchor, runs[:j], run[:i])
            if any(r["focal"] for r in history):
                retained[anchor["id"]] = (target["id"], features(anchor, history))
    return retained


def collect(path, screening=clean_runs):
    cases = []
    for key, rows in groups(path):
        full = full_cases(rows, screening)
        matched = set()
        for i, (_, anchor) in enumerate(rows):
            if anchor is None or anchor["focal"]:
                continue
            end = anchor["end"]
            later = rows[i + 1] if i + 1 < len(rows) else None
            if later is not None and later[0] <= end:
                continue
            runs = screening(rows[:i + 1])
            if not runs or runs[-1][-1]["id"] != anchor["id"] or len(runs[-1]) < 2:
                continue
            if anchor["start"] - runs[-1][-2]["end"] < 5:
                continue
            history = history_at(anchor, runs[:-1], runs[-1][:-1])
            if not any(r["focal"] for r in history):
                continue
            x, z = features(anchor, history)
            target_id = label = None
            status = "no_future_row"
            if later is not None:
                start, target = later
                status = "late_future_row" if target is not None else "invalid_future_row"
                if target is not None and 0 < start - end <= 60:
                    label = int(target["focal"] and start - end <= 5)
                    target_id = target["id"]
                    status = "excluded_recorded"
            i0 = anchor["id"]
            if i0 in full:
                require(full[i0] == (target_id, (x, z)), "Prefix/full feature or target mismatch")
                status = "retained"
                matched.add(i0)
            cases.append(dict(
                anchor=i0, date=key[0], target=target_id, y=label, status=status, base=x, extra=z,
            ))
        require(set(full) == matched, "Missing retained anchor in prefix")
    cases.sort(key=lambda row: row["anchor"])
    require(Counter(r["date"] for r in cases) == EXPECTED_DATES, "Date geometry mismatch")
    require(Counter(r["status"] for r in cases) == {
        "retained": 32, "excluded_recorded": 8, "no_future_row": 5,
    }, "Case status geometry mismatch")
    return cases
