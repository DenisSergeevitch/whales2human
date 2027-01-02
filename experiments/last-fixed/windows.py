"""T-4279. Form nine-call records from the two pinned, local CSV files."""

import csv
import hashlib
import io
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from itertools import groupby, pairwise
from pathlib import Path

PACIFIC = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
DOMINICA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
REGISTRY = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"


@dataclass(frozen=True)
class Window:
    day: date
    history: tuple
    goal: int
    offset: int
    strict: bool
    flagged: bool
    roles: tuple = ()
    strict_end: bool = False


def table(path, expected, lf=False):
    data = path.read_bytes()
    if lf:
        data = data.replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Expected CSV with SHA-256 {expected}")
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline="")))


def band(value):
    try:
        x = float(value)
    except ValueError:
        return None
    if not x.is_integer() or x <= 0:
        return None
    return min(3, max(0, int(x) - 4))


def pacific(path):
    rows = table(path, PACIFIC)
    assert len(rows) == 24237
    order = defaultdict(list)
    loss = Counter()
    for r in rows:
        try:
            d = date.fromisoformat(r["date"].strip())
        except ValueError:
            loss["incomplete"] += 1
            continue
        if d.year != int(r["year"]):
            loss["year"] += 1
            continue
        parsed = re.fullmatch(r"(\D*)(\d+)", r["coda_number"].strip())
        if not parsed:
            loss["number"] += 1
            continue
        prefix, index = parsed.groups()
        loss["prefix_present"] += int(bool(prefix))
        order[d, r["loc"].strip(), prefix].append((int(index), band(r["nclicks"])))
    runs = []
    for (d, _, _), records in sorted(order.items()):
        segment = []
        for _, group in groupby(sorted(records, key=lambda x: x[0]), key=lambda x: x[0]):
            block = list(group)
            if len(block) > 1:
                loss["ties"] += len(block)
                if segment:
                    runs.append((d, segment))
                segment = []
            else:
                segment.extend(block)
        if segment:
            runs.append((d, segment))
    print("S02 rows", len(rows), *(f"{k}={loss[k]}" for k in [
        "incomplete", "year", "number", "prefix_present", "ties"]))
    print("kept, groups, runs, dates", sum(len(r) for _, r in runs),
          len(order), len(runs), len({d for d, _ in runs}))
    out = []
    invalid = 0
    for d, run in runs:
        affected = date(1992, 6, 1) <= d < date(1993, 5, 1)
        for k in range(len(run) - 8):
            idx, marks = zip(*run[k:k+9], strict=True)
            if None in marks:
                invalid += 1
                continue
            consecutive = all(a + 1 == b for a, b in pairwise(idx))
            out.append(Window(d, marks[:8], marks[8], k % 9, consecutive, affected))
    print("candidate windows, invalid count", len(out)+invalid, invalid)
    return out


def calendar(r):
    s = r["Date"].replace("/", "-").replace("מרץ", "03").replace("מאי", "05")
    day, month, year = map(int, s.split("-"))
    return date(year, month, day)


def dominica(path):
    rows = table(path, DOMINICA)
    assert len(rows) == 3933
    tags = defaultdict(Counter)
    for r in rows:
        tags[calendar(r)][r["Tag"]] += 1
    chosen = {d: min(counts, key=lambda tag: (-counts[tag], tag)) for d, counts in tags.items()}
    lines = set()
    order = defaultdict(list)
    secondary = no_bout = 0
    for line, r in enumerate(rows, 2):
        d = calendar(r)
        if chosen[d] != r["Tag"]:
            secondary += 1
            continue
        if not r["Bout"].strip():
            no_bout += 1
            continue
        lines.add(line)
        order[d, r["REC"], r["Bout"]].append((float(r["TsTo"]), line,
                                               float(r["Duration"]), band(r["nClicks"])))
    pairs = table(Path(__file__).resolve().parents[2] / "tools" / "coda-pairs.csv",
                  REGISTRY, lf=True)
    links = [r for r in pairs if r["table"] == "S19A"]
    retained = sum(int(r["line"]) in lines and int(r["other_line"]) in lines for r in links)
    assert len(links) == 461 and retained == 0
    print("S19A rows, secondary, no bout, kept, dates, groups", len(rows), secondary,
          no_bout, len(lines), len(chosen), len(order))
    print("registered linked pairs checked and retained", len(links), retained)
    out = []
    loss = Counter()
    for (d, _, _), run in sorted(order.items()):
        run.sort()
        affected = chosen[d].endswith(("061b", "091a", "078c"))
        for k in range(len(run) - 8):
            t, source, durations, marks = zip(*run[k:k+9], strict=True)
            if None in marks:
                loss["count"] += 1
            elif min(durations) <= 0:
                loss["duration"] += 1
            elif any(x >= y for x, y in pairwise(t)):
                loss["starts"] += 1
            elif any(y-x > 30 for x, y in pairwise(t)):
                loss["distance"] += 1
            elif any(t[i]+durations[i] >= t[8] for i in range(8)):
                loss["unfinished"] += 1
            else:
                separate = all(t[i]+durations[i] < t[i+1] for i in range(8))
                labels = tuple(rows[i-2]["Whale"].strip() for i in source[6:])
                clean = all(t[i]+durations[i] < t[i+1] for i in [6, 7])
                out.append(Window(d, marks[:8], marks[8], k % 9, separate, affected, labels, clean))
    print("candidate windows", len(out) + loss.total(), *(f"{k}={loss[k]}" for k in [
        "count", "duration", "starts", "distance", "unfinished"]))
    return out
