"""Independent direct recount of the recorded support failure."""
import collections
import csv
import hashlib
import io
import itertools
import math
from pathlib import Path
import statistics
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
FAULTS = "9a17c9e08387038e559216913ad1c80fe01b9b38"
DATES = {
    "2014-04-29": ("sw119a", "sw119b"),
    "2015-03-19": ("sw078a", "sw078c"),
    "2015-03-31": ("sw090a", "sw090b"),
    "2015-04-01": ("sw091a", "sw091b"),
    "2016-05-12": ("sw133a", "sw133b"),
}
SKIP = {"sw078c": 16346, "sw091a": 6432}


def pinned(revision, path):
    raw = subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=ROOT)
    return csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))


def calls(source):
    bad = set((901, 902, 903, 904, 3785, 3786, 3787, 3788, 3800, 3801))
    for row in pinned(BASE, "tools/shared-clicks.csv"):
        if row["table"] == "S19A":
            bad.update(map(int, (row["line"], row["other_line"])))
    bad.update(int(row["line"]) for row in pinned(FAULTS, "experiments/s19a-rows/rows.csv"))
    tags = set(itertools.chain.from_iterable(DATES.values()))
    indexed = {}
    by_tag = collections.defaultdict(list)
    for line, row in enumerate(csv.DictReader(source), 2):
        if row["Tag"] not in tags:
            continue
        count = int(float(row["nClicks"]))
        gaps = [float(row[f"ICI{i}"] or "nan") for i in range(1, min(count, 41))]
        start = float(row["TsTo"])
        span = math.fsum(gaps) if gaps and all(map(math.isfinite, gaps)) else 0
        duration = float(row["Duration"] or "nan")
        clean = (
            line not in bad and 2 <= count <= 41 and start >= 0
            and all(gap >= .015 and math.isfinite(gap) for gap in gaps)
            and duration > 0 and math.isfinite(duration) and abs(duration - span) <= .015
        )
        role, focal, animal = (float(row[field] or "nan") for field in ("Whale", "Focal", "IDN"))
        wearer = focal == role == 1 and animal.is_integer() and animal > 0
        companion = focal == animal == 0 and role.is_integer() and role >= 2
        indexed[line] = dict(row, start=start, span=span, count=count, duration=duration,
                             gaps=gaps, clean=clean, role="A" if wearer else "B" if companion else "?")
        by_tag[row["Tag"]].append(line)
    for lines in by_tag.values():
        lines.sort(key=lambda line: (indexed[line]["start"], line))
        for i, line in enumerate(lines):
            a = indexed[line]
            for other in lines[i + 1:]:
                b = indexed[other]
                if b["start"] - a["start"] > .15:
                    break
                if a["count"] == b["count"] and (
                    (a["start"], a["duration"]) == (b["start"], b["duration"])
                    or a["gaps"] and len(a["gaps"]) == len(b["gaps"])
                    and max(abs(x - y) for x, y in zip(a["gaps"], b["gaps"])) <= .005
                ):
                    a["clean"] = b["clean"] = False
    for row in indexed.values():
        span = row["span"] if row["clean"] else max(row["span"], row["duration"], 0)
        row["end"] = row["start"] + span
    return indexed, by_tag


def linked_geometry(rows, ref, mirror):
    counts_a = collections.Counter(int(row["line"]) for row in rows)
    counts_b = collections.Counter(int(row["other_line"]) for row in rows)
    conflicts = set()
    pairs = []
    for row in rows:
        r, m = int(row["line"]), int(row["other_line"])
        a, b = ref[r], mirror[m]
        if a["role"] == b["role"] == "A":
            conflicts.add(r)
        if (
            row["part"] != "0" or counts_a[r] != 1 or counts_b[m] != 1
            or not a["clean"] or not b["clean"] or a["count"] != b["count"] or a["count"] < 3
            or max(abs(x - y) for x, y in zip(a["gaps"], b["gaps"])) > .002
            or any(mark["start"] >= SKIP.get(mark["Tag"], math.inf) for mark in (a, b))
        ):
            continue
        pairs.append((b["start"], a["start"]))
    return pairs, conflicts


def calibration(pairs):
    def regression(points):
        mirror, ref = zip(*points)
        diff = [r - m for m, r in points]
        slope = statistics.covariance(mirror, diff) / statistics.variance(mirror)
        if abs(slope) > .00002:
            shift = statistics.median(diff)
            return lambda m: m + shift
        mid, shift = statistics.mean(mirror), statistics.mean(diff)
        return lambda m: m + shift + slope * (m - mid)

    if len({a for a, b in pairs}) < 4:
        return None
    predict = regression(pairs)
    kept = [(a, b) for a, b in pairs if abs(predict(a) - b) <= .10]
    if len({a for a, b in kept}) < 4:
        return None
    predict = regression(kept)
    if any(abs(predict(a) - b) > .10 for a, b in kept):
        return None
    return min(b for a, b in kept), max(b for a, b in kept)


def direct_recount(marks, tags, cases):
    links = collections.defaultdict(list)
    for row in pinned(BASE, "tools/coda-pairs.csv"):
        if row["table"] == "S19A":
            links[row["tag"], row["other_tag"]].append(row)
    actual = {}
    flags = collections.Counter()
    for date, (a, b) in DATES.items():
        ref = {line: marks[line] for line in tags[a]}
        mirror = {line: marks[line] for line in tags[b]}
        pairs, conflicts = linked_geometry(links[a, b], ref, mirror)
        span = calibration(pairs)
        for line, anchor in ref.items():
            if not anchor["clean"] or anchor["role"] != "A":
                continue
            t = anchor["start"] + 1
            earlier = [key for key in ref if ref[key]["start"] < t]
            recent = [key for key in earlier if ref[key]["start"] >= t - 30]
            ids = recent[-4:]
            if len(ids) < 4 or ids[-1] != line:
                continue
            last = [ref[key] for key in ids]
            cue = "".join(mark["role"] for mark in last)
            if cue not in ("ABBA", "BABA"):
                continue
            reasons = {
                "quarantined_recent_mark": any(not ref[key]["clean"] for key in recent),
                "context_boundary": any(
                    not mark["REC"].strip() or not mark["Bout"].strip()
                    or (mark["REC"], mark["Bout"]) != (anchor["REC"], anchor["Bout"])
                    for mark in last
                ),
                "role_conflict": len({m["Whale"] for m in last if m["role"] == "B"}) != 1
                or len({m["IDN"] for m in last if m["role"] == "A"}) != 1
                or bool(conflicts.intersection(ids)),
                "overlapping_history": any(
                    left["end"] >= right["start"] for left, right in zip(last, last[1:])
                ) or any(ref[key]["end"] >= last[0]["start"] for key in earlier[:-4]),
                "active_at_cutoff": any(ref[key]["end"] >= t for key in earlier),
            }
            flags.update(name for name, present in reasons.items() if present)
            if any(reasons.values()):
                status = "history_ambiguous"
            elif b == "sw133b":
                status = "missing_mirror_pressure"
            elif span is None:
                status = "no_clock"
            elif last[0]["start"] - .20 < span[0] or t + 10.20 > span[1]:
                status = "outside_calibration"
            else:
                raise AssertionError("Pressure and outcome recount required")
            actual[date, line] = (cue, status, tuple(ids))
    expected = {
        (row["date"], int(row["anchor"])): (
            row["history"], row["status"], tuple(map(int, row["history_lines"].split()))
        ) for row in cases
    }
    assert len(expected) == len(cases), "Duplicate candidate"
    assert actual == expected, f"Per-case recount differs ({len(actual)} vs {len(expected)})"
    print("Nonexclusive history flags:", " ".join(f"{k}={v}" for k, v in sorted(flags.items())))
    return collections.Counter(status for _, status, _ in actual.values())


def main():
    source, pressure, cases = map(Path, sys.argv[1:])
    expected = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    assert hashlib.sha256(source.read_bytes()).hexdigest() == expected
    assert not (pressure / "sw16_133bprh13.mat").exists(), "Plan's input availability changed"
    with source.open(encoding="utf-8-sig", newline="") as stream:
        marks, tags = calls(stream)
    with cases.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    count = direct_recount(marks, tags, rows)
    assert count == {"history_ambiguous": 71, "no_clock": 3, "outside_calibration": 1}
    print("RECOUNT_PASS candidates=75 history_ambiguous=71 no_clock=3 outside_calibration=1 scored=0")


if __name__ == "__main__":
    main()
