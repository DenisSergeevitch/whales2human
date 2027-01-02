"""Replay T-2892 and compare identical attached focal-tag sets around the index."""

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, field
from datetime import date, timedelta
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile


def seconds(clock):
    h, m, s = map(int, clock.split(":"))
    return h * 3600 + m * 60 + s


ZERO = {
    "106a": seconds("10:50:17"), "106b": seconds("14:25:14"),
    "114a": seconds("12:00:31"), "114b": seconds("13:11:59"),
    "119a": seconds("10:09:06"), "119b": seconds("10:40:15"),
    "061b": seconds("11:19:46"),
    "078a": seconds("08:47:19"), "078b": seconds("08:47:19") + 1224.22,
    "078c": seconds("08:47:19") + 2466.84, "085a": seconds("08:52:24"),
    "090a": seconds("08:54:07"), "090b": seconds("09:18:17"),
    "091a": seconds("09:33:56"), "091b": seconds("10:07:26"),
    "097a": seconds("11:56:33"), "100a": seconds("08:08:32"),
    "100b": seconds("08:54:24"), "133a": seconds("09:46:51"),
    "133b": seconds("09:46:51") + 109.3, "134a": seconds("12:00:44"),
}
EXTRA = {
    "061a": (seconds("09:56:43") - 3, "5719"),
    "061c": (seconds("11:19:46") + 3833.84, "5712"),
    "090c": (seconds("10:14:00") - 3, "6058"),
}
GAP = {"2015-03-02": 149, "2015-03-19": 155, "2015-03-26": 155}
YEARS = {"106": 2014, "114": 2014, "119": 2014, "133": 2016, "134": 2016}
DAYS = {
    "2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19",
    "2015-03-26", "2015-03-31", "2015-04-01", "2015-04-07", "2015-04-10",
    "2016-05-12", "2016-05-13",
}
ADULT = {"A", "AA", "AC", "CA"}
ALONE = {
    "F", "FF", "FFF", "EF", "RDF", "LDF", "DORSAL F", "DORSAL FLUKE",
    "F - DORSAL SIDE", "F- LOB", "F - LOB", "F - NOPIC",
}
TAIL = re.compile(r"NNF|ESCF|ESF|NN\dF|SLOWF")
WIN, BLOCK, JOINT, RECENT, STEP, MIN_GRID = 300, 7200, 120, 600, 5, 12
DIGESTS = (
    "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f",
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "eb0b932b0789b93059a1333d1bc01ea326f82810",
    "ae798904cb481f66eba65af4ebf4f6c482e9cdde",
)


def day_of(tag):
    return (date(YEARS.get(tag[:3], 2015), 1, 1) + timedelta(days=int(tag[:3]) - 1)).isoformat()


def verify(paths):
    for index, (path, expected) in enumerate(zip(paths, DIGESTS, strict=True)):
        data = Path(path).read_bytes()
        if index < 2:
            actual = hashlib.sha256(data).hexdigest()
        else:
            header = f"blob {len(data)}\0".encode("ascii")
            actual = hashlib.sha1(header + data).hexdigest()
        if actual != expected:
            raise ValueError(f"Input {index + 1}: {actual} != {expected}")


def rows(path):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        yield from csv.DictReader(handle)


def photo_rows(path):
    with ZipFile(path) as book:
        strings = [
            "".join(node.text or "" for node in item.iterfind(".//{*}t"))
            for item in ET.fromstring(book.read("xl/sharedStrings.xml"))
        ]
        sheet = ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
    header = None
    for row in sheet.iterfind(".//{*}row"):
        cells = {}
        for cell in row.iterfind("{*}c"):
            value = cell.findtext("{*}v")
            if value is not None:
                column = cell.attrib["r"].rstrip("0123456789")
                cells[column] = strings[int(value)] if cell.get("t") == "s" else value
        if header is None:
            header = cells
        else:
            yield {header[key]: value for key, value in cells.items() if key in header}


@dataclass
class Day:
    calls: list = field(default_factory=list)
    by_tag: dict = field(default_factory=lambda: defaultdict(list))
    attached: dict = field(default_factory=dict)
    dives: list = field(default_factory=list)
    extra: list = field(default_factory=list)
    photos: list = field(default_factory=list)
    wearers: set = field(default_factory=set)

    def away_from_dive(self, when):
        return all(abs(when - start) > JOINT for start, _ in self.dives)

    def prior(self, when):
        return any(start + WIN <= when <= end for start, end in self.attached.values())

    def state(self, when):
        return (
            sum(start <= when <= end for start, end in self.dives),
            any(0 <= when - start < RECENT for start, _ in self.dives),
        )

    def full_tags(self, when):
        return frozenset(
            tag for tag, (start, end) in self.attached.items()
            if tag in self.by_tag and start <= when - WIN and when + WIN <= end
        )


def load(photos, retag, dives, deployments):
    days = {date_text: Day() for date_text in DAYS}
    identities = defaultdict(Counter)
    discrepancy = 0
    for row in rows(retag):
        tag = row["Tag"][2:]
        if tag not in ZERO:
            continue
        recording = days[day_of(tag)]
        when = ZERO[tag] + float(row["TsTo"])
        old_focal = row["Focal"] not in ("", "0", "0.0")
        focal = bool(row["Focal"]) and float(row["Focal"]) == 1
        discrepancy += old_focal != focal
        identities[tag][row["IDN"]] += old_focal
        if old_focal:
            recording.calls.append(when)
        if focal:
            recording.by_tag[tag].append(when)
    for tag, counts in identities.items():
        if sum(counts.values()):
            days[day_of(tag)].wearers.add(counts.most_common(1)[0][0])
    for tag, (_, whale) in EXTRA.items():
        days[day_of(tag)].wearers.add(whale)

    for row in rows(deployments):
        tag = row["tag"].split("_")[1]
        if tag in ZERO:
            start = ZERO[tag] + float(row["on_whale_s"])
            end = ZERO[tag] + float(row["off_whale_s"])
            if not start < end:
                raise ValueError(f"Unordered attachment bounds for {tag}")
            days[day_of(tag)].attached[tag] = start, end

    for row in rows(dives):
        tag = row["tag"].split("_")[1]
        if tag in ZERO:
            days[day_of(tag)].dives.append((
                ZERO[tag] + float(row["start_s"]), ZERO[tag] + float(row["end_s"])
            ))
        elif tag in EXTRA and float(row["max_depth_m"]) >= 200:
            offset, whale = EXTRA[tag]
            days[day_of(tag)].extra.append(((offset + float(row["start_s"]),), whale))

    for row in photo_rows(photos):
        elapsed = round(float(row["DateTime"]) * 86400)
        day_number, when = divmod(elapsed, 86400)
        day = (date(1899, 12, 30) + timedelta(days=day_number)).isoformat()
        part = row.get("Part", "").upper()
        if day in days and row.get("Class", "").upper() in ADULT and (part in ALONE or TAIL.search(part)):
            whale = row.get("IDN", "")
            days[day].photos.append(("?" if whale in ("", "0") else whale, when, row.get("Cluster", "")))

    for recording in days.values():
        recording.calls.sort()
        for tag, marks in recording.by_tag.items():
            start, end = recording.attached.get(tag, (0, -1))
            recording.by_tag[tag] = sorted(t for t in marks if start <= t <= end)
    return days, discrepancy


@dataclass
class Photo:
    whale: str
    start: int
    end: int
    cluster: str
    camera: str | None = None
    twin: bool = False


def camera_candidates(recording, gap):
    bursts = []
    for whale, when, cluster in sorted(recording.photos, key=lambda row: row[:2]):
        if bursts and bursts[-1].whale == whale and when - bursts[-1].end <= 20:
            bursts[-1].end = when
        else:
            bursts.append(Photo(whale, when, when, cluster))
    if not gap:
        return [((p.start,), p.whale) for p in bursts]

    for p in bursts:
        if p.whale in recording.wearers:
            late, early = (
                any(0 <= p.start + offset - start <= 10 for start, _ in recording.dives)
                for offset in (0, gap)
            )
            if late != early:
                p.camera = "late" if late else "early"
    for p in bursts:
        for q in bursts:
            if p.whale == q.whale and abs(q.start - p.start - gap) <= 6:
                p.camera, q.camera, p.twin = "early", "late", True
    known = [p for p in bursts if p.camera]
    for p in bursts:
        nearby = {q.camera for q in known if q.cluster == p.cluster and abs(q.start - p.start) <= 60}
        if not p.camera and len(nearby) == 1:
            p.camera = nearby.pop()

    candidates = []
    for p in bursts:
        if not p.twin:
            by_camera = {"early": (p.start + gap,), "late": (p.start,), None: (p.start, p.start + gap)}
            candidates.append((by_camera[p.camera], p.whale))
    return candidates


def episodes(recording, gap):
    photos = [
        (times, whale) for times, whale in camera_candidates(recording, gap)
        if whale not in recording.wearers
        and not (
            whale == "?" and any(abs(t - extra[0]) <= JOINT for t in times for extra, _ in recording.extra)
        )
    ]
    groups = []
    for times, whale in sorted(photos + recording.extra, key=lambda row: row[0][0]):
        if not groups or times[0] - groups[-1][0][0][0] > JOINT:
            groups.append([])
        groups[-1].append((times, whale))
    for group in groups:
        first = next((times for times, _ in group if len(times) == 1), group[0][0])
        if all(recording.prior(t) and recording.away_from_dive(t) for t in first):
            identities = {whale for _, whale in group}
            measured = bool(identities & {whale for _, whale in recording.extra})
            yield first, measured


def legacy_grid(recording, times):
    block = int(times[0] // BLOCK) * BLOCK
    for t in range(block, block + BLOCK, STEP):
        if recording.prior(t) and recording.away_from_dive(t) and recording.state(t) == recording.state(times[0]):
            yield (t,) if len(times) == 1 else (t, t + times[1] - times[0])


def full_set(recording, times):
    sets = [recording.full_tags(t) for t in times]
    if all(sets) and len(set(sets)) == 1:
        return sets[0]
    return frozenset()


def control_drop(recording, control, times, tags):
    if any(t // BLOCK != case // BLOCK for t, case in zip(control, times)):
        return "control_block"
    if any(not recording.away_from_dive(t) for t in control):
        return "control_dive"
    if any(recording.state(t) != recording.state(case) for t, case in zip(control, times)):
        return "control_state"
    control_tags = full_set(recording, control)
    if not control_tags:
        return "control_no_full_common_set"
    if control_tags != tags:
        return "control_other_tag_set"
    return None


def means(recording, times, grid, tags=None):
    streams = [recording.calls] if tags is None else [recording.by_tag[tag] for tag in sorted(tags)]

    def pair(times_at_index):
        before = after = 0
        for when in times_at_index:
            before += any(bisect_right(s, when) > bisect_right(s, when - WIN) for s in streams)
            after += any(bisect_right(s, when + WIN) > bisect_right(s, when) for s in streams)
        return before, after

    before, after = pair(times)
    control_hits = list(map(pair, grid))
    before_mean, after_mean = (sum(values) for values in zip(*control_hits))
    return (
        Fraction(before, len(times)), Fraction(before_mean, len(grid) * len(times)),
        Fraction(after, len(times)), Fraction(after_mean, len(grid) * len(times)),
    ), len({value[1] for value in control_hits}) > 1


def analyze(days, baseline_only=False):
    episodes_by_day = defaultdict(list)
    event_flow, grid_flow = Counter(), Counter()
    for day, recording in sorted(days.items()):
        for times, measured in episodes(recording, GAP.get(day)):
            grid = list(legacy_grid(recording, times))
            if len(grid) < MIN_GRID:
                event_flow["legacy_small_pool"] += 1
                continue
            before_after, _ = means(recording, times, grid)
            if baseline_only:
                episodes_by_day[day].append({"legacy": before_after})
                continue
            tags = full_set(recording, times)
            grid_flow["legacy_full_common_set"] += sum(bool(full_set(recording, controls)) for controls in grid)
            grid_flow["legacy_positions"] += len(grid)
            event_flow["legacy_full_common_set"] += bool(tags)
            event_flow["legacy_after_boundary"] += any(
                not any(start <= t <= end - WIN for start, end in recording.attached.values()) for t in times
            )
            restricted = []
            if tags:
                for control in grid:
                    reason = control_drop(recording, control, times, tags)
                    if reason is None:
                        restricted.append(control)
                    grid_flow[reason or "strict_positions"] += 1
            else:
                grid_flow["event_no_full_common_set"] += len(grid)
            status = "retained" if len(restricted) >= MIN_GRID else (
                "event_small_strict_pool" if tags else "event_no_full_common_set"
            )
            event_flow[status] += 1
            strict = pooled = None
            variable = False
            if status == "retained":
                pooled, _ = means(recording, times, restricted)
                strict, variable = means(recording, times, restricted, tags)
            episodes_by_day[day].append({
                "legacy": before_after, "pooled": pooled, "strict": strict,
                "clock_ambiguous": len(times) > 1, "measured": measured,
                "variable_after": variable, "legacy_grid": len(grid), "strict_grid": len(restricted),
                "status": status,
            })
    return dict(episodes_by_day), event_flow, grid_flow


def total(records, column):
    return [float(sum(row[column][index] for row in records)) for index in range(4)]


def residual(rows):
    if rows:
        return sum((row["strict"][2] - row["strict"][3] for row in rows), Fraction()) / len(rows)
    return None


def summarize(episodes_by_day, event_flow, grid_flow, discrepancy):
    initial = [row for rows in episodes_by_day.values() for row in rows]
    retained = [row for row in initial if row["strict"] is not None]
    clear = [row for row in retained if not row["clock_ambiguous"]]
    day_rows = {
        day: [row for row in rows if row["strict"] is not None] for day, rows in episodes_by_day.items()
    }
    day_residuals = [residual(rows) for rows in day_rows.values() if rows]
    strict_residual = sum((row["strict"][2] - row["strict"][3] for row in retained), Fraction())
    excluded = len(initial) - len(retained)
    return {
        "columns": ["before_observed", "before_expected", "after_observed", "after_expected"],
        "legacy": [len(initial), total(initial, "legacy")],
        "legacy_common_roster": [len(retained), total(retained, "legacy")],
        "common_roster_and_grid_pooled_calls": [len(retained), total(retained, "pooled")],
        "strict": [len(retained), total(retained, "strict")],
        "single_camera_strict": [len(clear), total(clear, "strict")],
        "focal_flag_disagreements": discrepancy,
        "clock_ambiguous_legacy": sum(row["clock_ambiguous"] for row in initial),
        "depth_defined_legacy": sum(row["measured"] for row in initial),
        "event_flow": dict(event_flow),
        "grid_flow": dict(grid_flow),
        "equal_date_after_residual": float(sum(day_residuals) / len(day_residuals)) if day_residuals else None,
        "strict_after_residual_all_roster_bounds": [
            float((strict_residual - excluded) / len(initial)),
            float((strict_residual + excluded) / len(initial)),
        ],
        "by_day": {
            day: {
                "legacy": [len(rows), total(rows, "legacy")],
                "legacy_common_roster": [len(day_rows[day]), total(day_rows[day], "legacy")],
                "strict": [len(day_rows[day]), total(day_rows[day], "strict")],
                "variable_after": sum(row["variable_after"] for row in day_rows[day]),
                "drop_reasons": dict(Counter(row["status"] for row in rows)),
                "episodes": [
                    {
                        "index": index, "status": row["status"],
                        "legacy_grid": row["legacy_grid"], "strict_grid": row["strict_grid"],
                        "after_listed": float(row["strict"][2]) if row["strict"] is not None else None,
                    }
                    for index, row in enumerate(rows, 1)
                ],
                "after_residual_leave_out": float(value) if value is not None else None,
            }
            for day, rows in episodes_by_day.items()
            for value in [residual([r for date, subset in day_rows.items() if date != day for r in subset])]
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("photos", "retag", "dives", "deployments"):
        parser.add_argument(argument)
    parser.add_argument("--baseline-only", action="store_true")
    args = parser.parse_args()
    paths = args.photos, args.retag, args.dives, args.deployments
    verify(paths)
    days, discrepancy = load(*paths)
    episodes_by_day, event_flow, grid_flow = analyze(days, args.baseline_only)
    if args.baseline_only:
        rows = [row for subset in episodes_by_day.values() for row in subset]
        summary = {"legacy": [len(rows), total(rows, "legacy")]}
    else:
        summary = summarize(episodes_by_day, event_flow, grid_flow, discrepancy)
    print(json.dumps(summary, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
