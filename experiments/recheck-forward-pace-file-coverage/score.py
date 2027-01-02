"""Coverage of published AEON pace issues in selected recording inventories."""

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import gzip
import hashlib
import io
import json
from pathlib import PurePosixPath
import re
import subprocess


REV = "8d2b836245a5619f098f2ba48526efda2dee8cf8"
PIN = {
    "forward-pace/results/decisions.csv": "883ff828bc3d3493d70af8009447c51a8d2b867e",
    "forward-pace/tables.sha256": "d685ed5667b4b146060ecce3d71492e4811eeacb",
    "start-stop/inputs.csv": "1bf86a9cdd9be486d08c5aba09d32da11d778e76",
    "start-stop/inputs-recordings.txt.gz": "ba10ac659f0309004163399147278e0bf02b75d8",
    "near-quiet/arrays.json": "da39b5455e2d5f23a069df19880c7c755265d9bd",
    "near-quiet/files.csv.gz": "1f8363f494da766697ffe68af8bcc6a09888475b",
}
DEPLOYMENTS = {
    "2022": ("sides-pace.csv", "aeon1", "AMAR511", "2022", None),
    "2023": ("pace.csv", "aeon1-nec", "AMAR700", "2023", None),
    "2024": ("last-pace.csv", "aeon1-nec", "AMAR370", "2024", None),
    "georges2022": ("inner-pace.csv", "aeon2", "AMAR507", None, "georges2022"),
    "georges2023": ("sides-pace.csv", "aeon2-ecs", "AMAR705", "AE22023-705", None),
    "georges2024": ("inner-pace.csv", "aeon2-ecs", "AMAR507", None, "georges2024"),
    "jordan2023": ("inner-pace.csv", "aeon4-job", "AMAR929", None, "jordan2023"),
    "wilkinson2024": ("inner-pace.csv", "aeon5-wib", "AMAR504", None, "wilkinson2024"),
    "basin2023": ("inner-pace.csv", "aeon3-geb", "AMAR679", None, "basin2023"),
}
STATUS = {"no_rows": 45, "no_clear": 35, "no_match": 134, "ambiguous": 7, "unique": 165}
GRADES = ("detector_input", "archive_list", "ambiguous", "no_attestation", "unmapped")
TIME = re.compile(r"(?<!\d)(\d{8}T\d{6}Z)(?!\d)")
START = re.compile(r"(?i)^(AMAR\d+)\.")


@dataclass(frozen=True)
class Issue:
    deployment: str
    line: int
    date: str
    time: int
    target: int | None
    status: str
    leverage: Decimal

    @property
    def week(self):
        day = datetime.fromisoformat(self.date)
        return (day - timedelta(days=day.weekday())).date().isoformat()


def git_file(path, digest=None, sha256=None):
    raw = subprocess.check_output(["git", "show", f"{REV}:experiments/{path}"])
    if digest:
        blob_header = f"blob {len(raw)}\0".encode()
        if hashlib.sha1(blob_header + raw).hexdigest() != digest:
            raise ValueError(f"Blob differs: {path}")
    if sha256 and hashlib.sha256(raw).hexdigest() != sha256:
        raise ValueError(f"SHA-256 differs: {path}")
    return raw


def csv_rows(raw):
    return csv.DictReader(io.StringIO(raw.decode("utf-8"), newline=""))


def parse_name(name):
    path = PurePosixPath(name)
    stem = path.stem if path.suffix.lower() in {".wav", ".flac"} else path.name
    recorder = START.match(stem)
    times = TIME.findall(stem)
    if len(times) != 1:
        return None, None, stem.casefold()
    when = datetime.strptime(times[0], "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
    return recorder[1].upper() if recorder else None, int(when.timestamp()), stem.casefold()


def checked_pace_line(record, deployment):
    _, station, expected_recorder, _, _ = DEPLOYMENTS[deployment]
    recorder, time, stem = parse_name(record["recording"])
    if recorder != expected_recorder or time is None:
        raise ValueError(f"Bad pace recording identity: {deployment} {record['recording']}")
    date = datetime.fromtimestamp(time, timezone.utc)
    if record["station_day"] != f"{station}{date:%Y%m%d}":
        raise ValueError(f"Inconsistent station date: {deployment} {record['station_day']}")
    return time, stem


def read_inputs():
    pins = dict(line.split()[::-1] for line in git_file(
        "forward-pace/tables.sha256", PIN["forward-pace/tables.sha256"]
    ).decode().splitlines())
    tables = {
        table: list(csv_rows(git_file("aeon/" + table, sha256=pins["aeon/" + table])))
        for table in sorted({entry[0] for entry in DEPLOYMENTS.values()})
    }
    pace = {}
    for deployment, (table, station, _, _, _) in DEPLOYMENTS.items():
        by_start = defaultdict(set)
        for row in tables[table]:
            if row["station_day"][:-8] == station:
                time, stem = checked_pace_line(row, deployment)
                by_start[time].add(stem)
        pace[deployment] = dict(by_start)

    decisions_path = "forward-pace/results/decisions.csv"
    issues = []
    for row in csv_rows(git_file(decisions_path, PIN[decisions_path])):
        deployment = row["deployment"]
        table = tables[DEPLOYMENTS[deployment][0]]
        b_line, a_line = int(row["B"]), int(row["A"])
        issue_time, b_name = checked_pace_line(table[b_line - 2], deployment)
        a_time, a_name = checked_pace_line(table[a_line - 2], deployment)
        date = datetime.fromtimestamp(issue_time, timezone.utc).date().isoformat()
        if (a_time, a_name) != (issue_time, b_name) or row["date"] != date or b_line == a_line:
            raise ValueError(f"Inconsistent issued row: {deployment} {b_line}")
        target = None
        if row["target"]:
            target, _ = checked_pace_line(table[int(row["target"]) - 2], deployment)
            if not issue_time + 720 < target < issue_time + 5400:
                raise ValueError(f"Target outside parent window: {deployment} {b_line}")
        if (row["status"] == "unique") != (target is not None):
            raise ValueError(f"Parent target/status disagreement: {deployment} {b_line}")
        issues.append(Issue(deployment, b_line, date, issue_time, target, row["status"],
                            Decimal(row["leverage"])))
    if Counter(issue.status for issue in issues) != STATUS:
        raise ValueError("Parent status totals disagree")
    if len({(issue.deployment, issue.line) for issue in issues}) != 386:
        raise ValueError("Duplicated or missing decision keys")
    return issues, pace


def inventory_layout():
    path = "start-stop/inputs.csv"
    detector = {
        row["recorder"]: tuple(folder.rstrip("/") for folder in row["folder"].split("|"))
        for row in csv_rows(git_file(path, PIN[path]))
    }
    path = "near-quiet/arrays.json"
    archive = json.loads(git_file(path, PIN[path]))
    layout = {}
    for deployment, (_, station, recorder, detector_label, archive_label) in DEPLOYMENTS.items():
        folder = f"aeon/audio/{station}/aeon_{station}_{recorder.lower()}.1-2-3-4.16000/audio"
        if detector_label:
            if detector.get(detector_label) != (folder,):
                raise ValueError(f"Nonunique detector layout: {deployment}")
            layout["detector_input", detector_label] = deployment, folder
        if archive_label:
            if archive.get(archive_label, {}).get("folder", "").rstrip("/") != folder:
                raise ValueError(f"Nonunique archive layout: {deployment}")
            layout["archive_list", archive_label] = deployment, folder
    return layout


def inventory_rows():
    path = "start-stop/inputs-recordings.txt.gz"
    for line, entry in enumerate(gzip.decompress(git_file(path, PIN[path])).decode().splitlines(), 1):
        label, name = entry.split()
        yield "detector_input", label, name, line
    path = "near-quiet/files.csv.gz"
    for line, entry in enumerate(csv_rows(gzip.decompress(git_file(path, PIN[path]))), 2):
        yield "archive_list", entry["recorder"], entry["file"], line


def witnesses(issues, pace):
    layout = inventory_layout()
    issue_starts = {
        deployment: sorted({issue.time for issue in issues if issue.deployment == deployment})
        for deployment in DEPLOYMENTS
    }
    anchors = {(issue.deployment, time) for issue in issues
               for time in (issue.time, issue.target) if time is not None}
    grouped = defaultdict(lambda: defaultdict(list))
    parse_errors = []
    for grade, label, name, line in inventory_rows():
        if (grade, label) not in layout:
            continue
        deployment, folder = layout[grade, label]
        recorder, when, stem = parse_name(name)
        if when is None:
            parse_errors.append((grade, label, line))
            continue
        starts = issue_starts[deployment]
        if ((deployment, when) not in anchors
                and bisect_right(starts, when - 5400) == bisect_left(starts, when - 720)):
            continue
        location = str(PurePosixPath(name).parent)
        eligible = recorder == DEPLOYMENTS[deployment][2] and location in {".", folder}
        grouped[deployment, when][grade].append((stem, eligible, line))

    verified = defaultdict(dict)
    for (deployment, when), reports in grouped.items():
        grades = []
        lines = []
        for grade, entries in sorted(reports.items()):
            lines.extend((grade, line) for _, _, line in entries)
            parent_keys = pace[deployment].get(when, set())
            if (any(not eligible for _, eligible, _ in entries)
                    or len({stem for stem, _, _ in entries}) != 1 or len(parent_keys) > 1):
                grades.append("ambiguous")
            else:
                grades.append(grade)
        verified[deployment][when] = tuple(sorted(set(grades))), tuple(lines)
    return dict(verified), {deployment for deployment, _ in layout.values()}, parse_errors


def between(starts, issue):
    return starts[bisect_right(starts, issue.time + 720):bisect_left(starts, issue.time + 5400)]


def classify(issues, pace, verified, mapped):
    pace_starts = {deployment: sorted(keys) for deployment, keys in pace.items()}
    witness_starts = {deployment: sorted(verified.get(deployment, {})) for deployment in DEPLOYMENTS}
    decisions = []
    for issue in issues:
        deployment = issue.deployment
        pace_rows = between(pace_starts[deployment], issue)
        if (len(pace_rows) == 0) != (issue.status == "no_rows"):
            raise ValueError(f"Parent no-row status disagrees: {deployment} {issue.line}")
        window = between(witness_starts[deployment], issue)
        observations = []
        for time in window:
            flags, lines = verified[deployment][time]
            observations.append((time - issue.time, time in pace[deployment], flags, lines))
        flags = {flag for _, _, at_start, _ in observations for flag in at_start}
        grade = next((grade for grade in GRADES[:3] if grade in flags),
                     "no_attestation" if deployment in mapped else "unmapped")
        anchors = [
            any(flag in verified.get(deployment, {}).get(time, ((), ()))[0] for flag in GRADES[:2])
            if time is not None else None
            for time in (issue.time, issue.target)
        ]
        decisions.append((grade, len(pace_rows), observations, *anchors))
    return decisions


def totals(cases):
    status_counts = Counter()
    grades = Counter()
    matched = Counter()
    missing_leverage = Decimal(0)
    no_rows_leverage = Decimal(0)
    witnessed_leverage = Decimal(0)
    extra = set()
    for issue, (grade, _, observations, index, target) in cases:
        status_counts[issue.status] += 1
        grades[grade] += 1
        matched["index"] += int(index)
        matched["target"] += int(target is True)
        if issue.status != "unique":
            missing_leverage += issue.leverage
        if issue.status == "no_rows":
            no_rows_leverage += issue.leverage
            if grade in GRADES[:2]:
                witnessed_leverage += issue.leverage
        for offset, pace_exists, flags, _ in observations:
            if not pace_exists and any(flag in flags for flag in GRADES[:2]):
                matched["extra_file_opportunities"] += 1
                extra.add((issue.deployment, issue.time + offset))
            if "ambiguous" in flags:
                matched["ambiguous_file_opportunities"] += 1
    return dict(
        issued=sum(status_counts.values()), statuses=dict(status_counts), grades=dict(grades),
        index_witnesses=matched["index"], target_witnesses=matched["target"],
        extra_file_opportunities=matched["extra_file_opportunities"], distinct_extra_files=len(extra),
        ambiguous_file_opportunities=matched["ambiguous_file_opportunities"],
        unchecked_leverage=str(missing_leverage), no_rows_leverage=str(no_rows_leverage),
        witnessed_no_rows_leverage=str(witnessed_leverage),
    )


def report(issues, decisions, parse_errors):
    cases = list(zip(issues, decisions, strict=True))
    groups = {}
    no_row_groups = {}
    attributes = {
        "status": lambda issue: issue.status, "deployment": lambda issue: issue.deployment,
        "date": lambda issue: issue.date, "week": lambda issue: issue.week,
    }
    for name, attribute in attributes.items():
        grouped = defaultdict(list)
        for issue, decision in cases:
            grouped[attribute(issue)].append((issue, decision))
        groups[name] = {label: totals(rows) for label, rows in sorted(grouped.items())}
        if name != "status":
            no_row_groups[name] = {
                label: totals([(issue, row) for issue, row in rows if issue.status == "no_rows"])
                for label, rows in sorted(grouped.items())
            }
    largest_week = min(
        groups["week"], key=lambda week: (-groups["week"][week]["statuses"].get("no_rows", 0), week)
    )
    remaining = [(issue, row) for issue, row in cases if issue.week != largest_week]
    return {
        "all": totals(cases), "groups": groups, "no_row_groups": no_row_groups,
        "parse_errors": parse_errors,
        "omit_largest_week": dict(week=largest_week, **totals(remaining)),
        "omit_largest_week_no_rows": totals(
            [(issue, row) for issue, row in remaining if issue.status == "no_rows"]
        ),
        "decisions": [
            dict(deployment=issue.deployment, pace_line=issue.line, status=issue.status,
                 grade=grade, later_pace_starts=count, observations=observations,
                 index_witness=index, target_witness=target)
            for issue, (grade, count, observations, index, target) in cases
        ],
    }


if __name__ == "__main__":
    issues, pace = read_inputs()
    verified, mapped, errors = witnesses(issues, pace)
    decisions = classify(issues, pace, verified, mapped)
    print(json.dumps(report(issues, decisions, errors), indent=2, sort_keys=True))
