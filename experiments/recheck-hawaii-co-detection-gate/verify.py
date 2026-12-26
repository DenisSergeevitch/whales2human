"""Independent sweep, joins and direct recount from pinned table bytes."""

from collections import defaultdict
import csv
from datetime import datetime, timedelta
from decimal import Decimal
from hashlib import sha1
from pathlib import Path
from tempfile import TemporaryDirectory
from io import StringIO
import json
import subprocess
import sys

BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"
DATES = ("2017-07-16", "2017-07-19", "2017-07-31", "2017-09-18", "2017-10-28")
TABLES = {
    "codas": "a41e82da438a81fdba6f949b749dea3c2e9f4ec4",
    "codas-minutes": "4f8721df0207685a9663408637233a4b65fd72c8",
    "codas-noaa-times": "900d374359492d41fad01b057cfae2d93844d97f",
    "codas-encounters": "29b7d9185e5250600b118f854b9c002348293dcd",
}


def reread(stem):
    raw = subprocess.check_output(["git", "show", f"{BASE}:experiments/hawaii-{stem}.csv"])
    digest = sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    if digest != TABLES[stem]:
        raise ValueError(f"Hash mismatch for {stem}")
    grouped = defaultdict(list)
    for row in csv.DictReader(StringIO(raw.decode("utf-8-sig"))):
        if row["encounter"] in DATES:
            grouped[row["encounter"]].append(row)
    return grouped


def unite(windows):
    edges = defaultdict(int)
    for a, b in windows:
        if a >= b:
            raise ValueError("Invalid mark duration")
        edges[a] += 1
        edges[b] -= 1
    active = 0
    begin = None
    union = []
    for t, change in sorted(edges.items()):
        if not active and change:
            begin = t
        active += change
        if not active and change:
            union.append((begin, t))
    return union


def mask_intersects(begin, end, masks):
    return any(max(begin, start) < min(end, stop) for start, stop in masks)


def local_time(day, elapsed):
    microseconds = int(Decimal(elapsed) * 1_000_000)
    return datetime.fromisoformat(day) + timedelta(microseconds=microseconds)


def choose(day, minute_rows, mark_rows):
    raw = []
    for row in minute_rows:
        raw.append((local_time(day, row["start"]),
                    local_time(day, str(Decimal(row["start"]) + Decimal(row["seconds"])))))
    bins = {begin: end for i, (begin, end) in enumerate(raw)
            if end - begin == timedelta(minutes=1)
            and not any(i != j and max(begin, a) < min(end, b) for j, (a, b) in enumerate(raw))}
    mark_groups = defaultdict(list)
    for r in mark_rows:
        species = r["species"].strip()
        label = "ambiguous" if not species or " + " in species else species
        mark_groups[label].append(tuple(datetime.fromisoformat(r[c]) for c in ("start_utc", "end_utc")))
    sperm = unite(mark_groups.pop("Sperm whale", []))
    ambiguous = mark_groups.pop("ambiguous", [])
    other = unite([span for group in mark_groups.values() for span in group])
    transitions = sorted((edge, d, begin, end) for begin, end in other
                         for edge, d in ((begin, "onset"), (end, "offset")))
    matched = []
    min_gap = timedelta(seconds=1)
    max_gap = timedelta(minutes=5)
    for edge, direction, intro, outro in transitions:
        wanted = {"before": None, "after": None}
        for begin, end in sorted(bins.items()):
            if mask_intersects(begin, end, ambiguous):
                continue
            if not any(a <= min(begin, edge) and max(end, edge) <= b and a < edge < b for a, b in sperm):
                continue
            before = edge - max_gap <= begin and end + min_gap <= edge
            after = edge + min_gap <= begin and end <= edge + max_gap
            occupied = intro <= begin and end <= outro
            clear = not mask_intersects(begin, end, other)
            if before and (clear if direction == "onset" else occupied):
                wanted["before"] = begin
            if after and (occupied if direction == "onset" else clear) and wanted["after"] is None:
                wanted["after"] = begin
        left, right = wanted["before"], wanted["after"]
        if left is None or right is None:
            continue
        if mask_intersects(left, bins[right], ambiguous):
            continue
        if any(left < t < bins[right] and t != edge for t, _, _, _ in transitions):
            continue
        arm_minutes = (right, left) if direction == "onset" else (left, right)
        matched.append((direction, *arm_minutes, edge))
        del bins[left]
        del bins[right]
    return matched


def count(day, candidates, begin):
    totals = [0] * 4
    slots = [(local_time(day, r["start"]), local_time(day, r["end"]), r) for r in candidates]
    for start, end, row in slots:
        if start < begin + timedelta(seconds=3) or end > begin + timedelta(seconds=57):
            continue
        if "endfire" in row["flags"].split():
            continue
        try:
            sharp, spread, score = [Decimal(row[col]) for col in ("sharp_db", "delay_sd_ms", "likely")]
            near = int(row["near"])
        except ArithmeticError:
            continue
        except ValueError:
            continue
        if not all(x.is_finite() for x in (sharp, spread, score)) or spread < 0 or not 0 <= score <= 1 or near < 0:
            continue
        for offset, decrease, increase in ((0, ".05", ".0005"), (2, "0", "0")):
            rhs = Decimal("2.16") + Decimal(".818") * (1 + 100 * (spread + Decimal(increase))).ln()
            lhs = Decimal(".336") * (sharp - Decimal(decrease))
            if lhs >= rhs:
                totals[offset] += 1
                totals[offset + 1] += score < Decimal(".50")
    return totals


def check():
    candidates, minutes, marks, encounters = (reread(name) for name in TABLES)
    if set(encounters) != set(DATES) or any(len(rows) != 1 for rows in encounters.values()):
        raise ValueError("Development encounter table mismatch")
    with TemporaryDirectory() as work:
        detail_path = Path(work) / "details.json"
        observed = json.loads(subprocess.check_output(
            [sys.executable, "-I", "experiments/recheck-hawaii-co-detection-gate/score.py",
             "--details", str(detail_path)], text=True,
        ))
        details = json.loads(detail_path.read_text(encoding="utf-8"))
    independent = {}
    for day in DATES:
        pairs = choose(day, minutes[day], marks[day])
        declared = observed["encounters"][day]["coverage"].get("paired_boundaries", 0)
        if len(pairs) != declared:
            raise ValueError(f"{day}: {len(pairs)} independently matched versus {declared} scored pairs")
        declared_pairs = [(row["direction"], local_time(day, str(row["exposed"])),
                           local_time(day, str(row["unmarked"])), local_time(day, str(row["boundary"])))
                          for row in details["pairs"] if row["encounter"] == day]
        if pairs != declared_pairs:
            raise ValueError(f"{day}: independently selected minute locators differ")
        print(day, "pairs", len(pairs))
        deltas = []
        for direction in ("onset", "offset"):
            arm_totals = []
            for j, arm in enumerate(("exposed", "unmarked"), start=1):
                totals = [count(day, candidates[day], row[j]) for row in pairs if row[0] == direction]
                sums = [sum(line[k] for line in totals) for k in range(4)]
                declared = observed["encounters"][day]["counts"][direction][arm]
                if sums != [declared[key] for key in ("neutral", "lost", "nominal", "nominal_lost")]:
                    raise ValueError(f"{day} {direction} {arm}: independent count {sums} differs from {declared}")
                arm_totals.append(sums)
                print(f"  {direction} {arm}: {sums[1]}/{sums[0]} guarded, {sums[3]}/{sums[2]} nominal")
            x, y = arm_totals
            if x[0] and y[0]:
                deltas.append(Decimal(x[1]) / x[0] - Decimal(y[1]) / y[0])
        if deltas:
            independent[day] = sum(deltas) / len(deltas)
    if independent:
        expected = float(sum(independent.values()) / len(independent))
        if abs(expected - observed["equal_encounter_delta"]) > 1e-12:
            raise ValueError(f"Equal encounter delta differs: {expected}")
    elif observed["equal_encounter_delta"] is not None:
        raise ValueError("Independent table shows no supported encounters")
    print("Independent minute locators and guarded/nominal counts agree.")


if __name__ == "__main__":
    check()
