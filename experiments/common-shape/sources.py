"""Pinned CSV versions to separate blocks. No other inputs."""

from collections import Counter, defaultdict
import csv
from datetime import date
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate
from pathlib import Path

PINS = {
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S03": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}
COPIES = {*range(135, 149), 278, 279, 1029, 1030, *range(1032, 1039),
          2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101}
TAGS = {"sw" + s for s in
        "106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b 133a 134a".split()}


def intervals(record):
    try:
        gaps = [F(v) if v else F(0) for k, v in record.items() if k.startswith("ICI")]
        while gaps and gaps[-1] == 0:
            gaps.pop()
        n = int(record.get("nclicks", record.get("nClicks", len(gaps) + 1)))
    except (ValueError, TypeError, ZeroDivisionError):
        return None
    if n < 3 or len(gaps) != n - 1 or min(gaps) < max(F(".015"), sum(gaps) / 200):
        return None
    return tuple(accumulate(gaps, initial=F(0)))


def normalize(marks):
    span = marks[-1] - marks[0]
    return tuple((x - marks[0]) / span for x in marks)


def catalogue(src, rows, dropped):
    records = {int(r["codanum"]): r for r in rows}
    assert len(records) == len(rows)
    if src == "S782M":
        assert len(COPIES) == 33 and COPIES <= records.keys()
    blocks, previous = [], None
    for i, r in sorted(records.items()):
        if src == "S782M":
            day = date(*(int(r[k]) for k in ("year", "month", "day"))).isoformat()
        else:
            day = date.fromisoformat(r["date"]).isoformat()
        file = r.get("file")
        marks = intervals(r)
        reason = None
        if src == "S782M" and i in COPIES:
            reason = "copy"
        elif src == "S782M" and day == "2005-07-22":
            reason = "order"
        elif r.get("codacontam", "clean") != "clean":
            reason = "contamination"
        elif marks is None:
            reason = "intervals"
        if reason:
            dropped[reason] += 1
            previous = None
            continue
        if previous != (day, file, i - 1):
            blocks.append((day, []))
        blocks[-1][1].append((i, normalize(marks)))
        previous = day, file, i
    return blocks


def tag_blocks(rows, dropped):
    groups = defaultdict(list)
    for line, record in enumerate(rows, 2):
        tag = record["Tag"]
        if tag not in TAGS:
            dropped["tag"] += 1
            continue
        try:
            start = F(record["TsTo"])
        except (ValueError, TypeError, ZeroDivisionError):
            start = None
        groups[tag].append((start, line, record))
    blocks = []
    for tag, entries in sorted(groups.items()):
        unit = "sw090a+091a" if tag in ("sw090a", "sw091a") else tag
        frequency = Counter(t for t, _, _ in entries)
        if None in frequency:
            dropped["time"] += len(entries)
            continue
        parts, previous = [], None
        for start, line, r in sorted(entries):
            marks = intervals(r)
            role = r["Focal"]
            if frequency[start] > 1 or role not in ("0.0", "1.0") or marks is None:
                dropped["tie" if frequency[start] > 1 else
                        "role" if role not in ("0.0", "1.0") else "intervals"] += 1
                previous = None
                continue
            if previous != r["REC"]:
                parts.append([])
            parts[-1].append((line, role, [start + x for x in marks]))
            previous = r["REC"]

        for part in parts:
            bad = set()
            ticks = sorted((t, i) for i, _, marks in part for t in marks)
            # Within-row spacings are >=15 ms, so close pairs are cross-row.
            for (t, i), (u, j) in zip(ticks, ticks[1:]):
                if u - t <= F(".002"):
                    bad.update([i, j])
            before = None
            for line, role, marks in part:
                if line in bad:
                    dropped["shared"] += 1
                    before = None
                    continue
                if role == "0.0":
                    dropped["other"] += 1
                    continue
                if before is None or marks[0] - before[0] > 10 or marks[0] <= before[-1]:
                    blocks.append((unit, []))
                blocks[-1][1].append((line, normalize(marks)))
                before = marks
    return blocks


def data(src, filename):
    path = Path(filename)
    if sha256(path.read_bytes()).hexdigest() != PINS[src]:
        raise SystemExit(f"Unexpected {src} version.")
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    dropped = Counter()
    blocks = (tag_blocks(rows, dropped) if src == "S19A" else
              catalogue(src, rows, dropped))
    assert len(rows) == sum(dropped.values()) + sum(len(b) for _, b in blocks)
    return blocks, len(rows), dict(sorted(dropped.items()))
