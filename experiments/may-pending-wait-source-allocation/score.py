"""Bound the timing contrast attributable to the listed pair of trains."""

import csv
import hashlib
import io
import itertools
import json
import subprocess
from collections import Counter
from decimal import Decimal

REVISION = "17a427defdd6b1d084c02b253203027dbef7eb91"
SOURCE = "experiments/coda-in-progress/results"
PINS = {
    "transfer_cases": "ab93dc04d52bed63090f18b2d3776f7adb21125bbd3bac15362b12ee8881fa21",
    "sound_order": "4a9fe7c8a34a1b9a450f8bdd0a2ef8b81a730bda5b36643196adc303adabc617",
}
LABELS = ("original", "swap", "both B", "both C")


def records(table):
    data = subprocess.check_output(["git", "show", f"{REVISION}:{SOURCE}/{table}.tsv"])
    if hashlib.sha256(data).hexdigest() != PINS[table]:
        raise ValueError(f"Unexpected bytes in {table}")
    return csv.DictReader(io.StringIO(data.decode("utf-8")), delimiter="\t")


def load():
    cases = [
        (r["name"], int(r["C"]), int(r["k"]) + 1, int(r["B"]), Decimal(r["delta"]))
        for r in records("transfer_cases")
        if r["panel"] == "core_wearer" and r["controls"]
    ]
    acoustic = {}
    for r in records("sound_order"):
        if r["source"] != "May" or r["j"] != "1" or r["phone"] != "0":
            continue
        key = tuple(int(r[k]) for k in ("C", "k", "B", "width", "guard"))
        if key in acoustic:
            raise ValueError(f"Duplicate acoustic record {key}")
        acoustic[key] = r
    return cases, acoustic


def vote(rows, column, listed, rival):
    if all(r and r["status"] == "ok" and r[column] for r in rows):
        margins = [Decimal(r[column]) for r in rows]
        if all(m > 0 for m in margins):
            return {listed}
        if all(m < 0 for m in margins):
            return {rival}
    return {listed, rival}


def ballot(cases, acoustic, guard):
    domains = {}
    for _, c, k, b, _ in cases:
        rows = [acoustic.get((c, k, b, width, guard)) for width in (30, 75)]
        for target, column, listed, rival in (
            ((c, k), "C_margin", c, b),
            ((b, 1), "B_margin", b, c),
        ):
            allowed = vote(rows, column, listed, rival)
            domains[target] = domains.get(target, allowed) & allowed
    return domains


def bounds(cases, acoustic, guard):
    counts = Counter()
    per_sheet = {}
    details = []
    contradictions = []
    for sheet in sorted({row[0] for row in cases}):
        group = [row for row in cases if row[0] == sheet]
        domains = ballot(group, acoustic, guard)
        contradictions.extend((sheet, *target) for target, domain in domains.items() if not domain)
        if any(not allowed for allowed in domains.values()):
            continue
        for _, c, k, b, delta in group:
            allocations = ((c, b), (b, c), (b, b), (c, c))
            allowed = [
                label for label, (x, y) in zip(LABELS, allocations)
                if x in domains[c, k] and y in domains[b, 1]
            ]
            counts.update(allowed)
            details.append((sheet, c, k, b, str(delta), allowed))
        # A target's sheet fixes its component. Choose its owner once per assignment.
        size = 0
        lo = hi = None
        for values in itertools.product(*map(sorted, domains.values())):
            assignment = dict(zip(domains, values))
            total = sum(
                (delta for _, c, k, b, delta in group if assignment[c, k] == c and assignment[b, 1] == b),
                Decimal(0),
            )
            lo = total if lo is None else min(lo, total)
            hi = total if hi is None else max(hi, total)
            size += 1
        per_sheet[sheet] = (len(group), lo, hi, size)

    if contradictions:
        return {"contradictions": contradictions, "cases": details}
    n = len(cases)
    lo = sum(row[1] for row in per_sheet.values())
    hi = sum(row[2] for row in per_sheet.values())
    return {
        "cases": details,
        "counts": {key: counts[key] for key in LABELS},
        "unresolved": sum(len(row[-1]) > 1 for row in details),
        "range": [str(lo / n), str(hi / n)],
        "sheets": {
            sheet: [str(low), str(high), size] for sheet, (_, low, high, size) in per_sheet.items()
        },
        "without": {
            sheet: [str((lo - low) / (n - size)), str((hi - high) / (n - size))]
            for sheet, (size, low, high, _) in per_sheet.items() if n > size
        },
    }


def main():
    cases, acoustic = load()
    if len(cases) != 12 or len(set(cases)) != len(cases):
        raise ValueError("Unexpected matched cohort")
    original = sum(row[-1] for row in cases) / len(cases)
    if round(original, 2) != Decimal("24.83"):
        raise ValueError("Published contrast did not reproduce")
    result = {"n": len(cases), "original": str(original)}
    for guard in (9, 12):
        result[str(guard)] = bounds(cases, acoustic, guard)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
