"""Audit exact pulse-label admissibility by partitioning each own interval."""

import argparse
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from statistics import mean, median

DIGEST = "edee5098c567f9d4d506df1621d8e209a55917fe652222d803027cff1500a774"
OWN = Fraction(".050")
RIVAL = Fraction(".100")
BINS = ("empty", "single", "unseen", "short", "long")
CLASSES = ("impossible", "center", "off-center")
FAILURES = ("own", "rival", "both", "neither")


def load(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unexpected input digest")
    cells = defaultdict(list)
    for row in raw.decode("utf-8").splitlines()[2:41]:
        sheet, name, day, file_name, pulse = (field.strip() for field in row.split("|")[1:6])
        if not all((sheet, name, day, file_name, pulse)):
            raise ValueError("Empty field in the pinned dive table")
        cells[date.fromisoformat(day), sheet, name].append(Fraction(pulse))
    return {key: median(pulses) for key, pulses in cells.items()}


def rival_clear(pulse, rivals):
    return all(abs(pulse - rival) >= RIVAL for rival in rivals)


def pieces(center, rivals):
    lower, upper = center - OWN, center + OWN
    cuts = {lower, upper}
    for rival in rivals:
        cuts.update(edge for edge in (rival - RIVAL, rival + RIVAL) if lower < edge < upper)
    edges = sorted(cuts)
    retained = [(edge, edge) for edge in edges if rival_clear(edge, rivals)]
    for left, right in zip(edges, edges[1:]):
        if rival_clear((left + right) / 2, rivals):
            retained.append((left, right))
    return retained


def profile(pulse, references, name):
    center = references[name]
    rivals = [value for rival, value in references.items() if rival != name]
    retained = pieces(center, rivals)
    own_ok = abs(pulse - center) <= OWN
    clear = rival_clear(pulse, rivals)
    failure = {(False, True): "own", (True, False): "rival",
               (False, False): "both", (True, True): "neither"}[own_ok, clear]
    if not retained:
        return "impossible", failure, None, None
    width = sum((right - left for left, right in retained), Fraction(0))
    displacement = min(max(left - pulse, pulse - right, 0) for left, right in retained)
    position = "center" if rival_clear(center, rivals) else "off-center"
    return position, failure, width, displacement


def evaluate(cells, omitted=None):
    records = []
    for (day, sheet, name), pulse in sorted(cells.items()):
        if day == omitted:
            continue
        previous = defaultdict(dict)
        for (past, past_sheet, past_name), value in cells.items():
            if past_sheet == sheet and past < day and past != omitted:
                previous[past_name][past] = value
        references = {candidate: median(values.values()) for candidate, values in previous.items()}
        size = len(references)
        found = []
        if size >= 2:
            for candidate, reference in references.items():
                rivals = [value for key, value in references.items() if key != candidate]
                if abs(pulse - reference) <= OWN and rival_clear(pulse, rivals):
                    found.append(candidate)
            if len(found) > 1:
                raise ValueError("Strict rule named multiple rivals")
        call = "refused" if not found else "right" if found[0] == name else "wrong"
        gap = (day - max(previous[name])).days if name in previous else None
        group = "empty" if size == 0 else "single" if size == 1 else "unseen" if gap is None else (
            "long" if gap >= 30 else "short"
        )
        geometry = profile(pulse, references, name) if group in ("long", "short") else None
        records.append((day, sheet, name, group, call, geometry))
    return records


def date_mean(rows):
    days = defaultdict(list)
    for day, _, _, _, _, geometry in rows:
        days[day].append(Fraction(geometry[0] == "impossible"))
    return mean(mean(flags) for flags in days.values()) if days else None


def show(cells, details):
    records = evaluate(cells)
    print(f"daily observations {len(records)}")
    for group in BINS:
        selected = [row for row in records if row[3] == group]
        print(group, "queries/dates", len(selected), len({row[0] for row in selected}))
        if group not in ("short", "long"):
            continue
        profiles = [row[5] for row in selected]
        classes = Counter(item[0] for item in profiles)
        failures = Counter(item[1] for item in profiles)
        widths = [width for _, _, width, _ in profiles if width is not None]
        shifts = [shift for _, _, _, shift in profiles if shift is not None]
        print("  geometry", *(f"{key}={classes[key]}" for key in CLASSES))
        print("  observed", *(f"{key}={failures[key]}" for key in FAILURES))
        print("  singleton-only", widths.count(0), "median width/displacement",
              median(widths) if widths else None, median(shifts) if shifts else None,
              "date mean impossible", date_mean(selected))
    scored = Counter(row[4] for row in records if row[3] not in ("empty", "single"))
    print("strict calls", *(f"{key}={scored[key]}" for key in ("right", "wrong", "refused")))
    omissions = {}
    for omitted in sorted({key[0] for key in cells}):
        omissions[omitted] = date_mean([row for row in evaluate(cells, omitted) if row[3] == "long"])
    valid = [value for value in omissions.values() if value is not None]
    print("omit-date range/empty", min(valid, default=None), max(valid, default=None),
          len(omissions) - len(valid))
    if details:
        for day, sheet, name, group, call, geometry in records:
            print("query", day, sheet, name, group, call, *(geometry or ()))
        for omitted, value in omissions.items():
            print("omission", omitted, value)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dive_summary", type=Path)
    parser.add_argument("--private-details", action="store_true")
    args = parser.parse_args()
    show(load(args.dive_summary), args.private_details)
