"""Verify the S2526P replay using a second worksheet parser and optimizer."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import atan2, cos, degrees, exp, fsum, hypot, isclose, isfinite, log, radians, sin
from pathlib import Path
from statistics import mean
from xml.dom import minidom
from zipfile import ZipFile


WORKBOOK_HASH = "43ef72e826876e0ba4a49ff9b94926316bf70fab9ed8dbbe02288d2c79e64ffc"


def reading(path):
    if sha256(path.read_bytes()).hexdigest() != WORKBOOK_HASH:
        raise ValueError("unexpected workbook")
    with ZipFile(path) as z:
        string_xml = minidom.parseString(z.read("xl/sharedStrings.xml"))
        strings = ["".join(part.firstChild.data for part in item.getElementsByTagName("t")
                           if part.firstChild) for item in string_xml.getElementsByTagName("si")]
        sheet = minidom.parseString(z.read("xl/worksheets/sheet3.xml"))
    valid = []
    invalid = 0
    order = sorted(sheet.getElementsByTagName("row"), key=lambda row: int(row.getAttribute("r")))
    for row in order[1:]:
        cells = {}
        for cell in row.getElementsByTagName("c"):
            values = cell.getElementsByTagName("v")
            if values and values[0].firstChild:
                raw = values[0].firstChild.data
                column = cell.getAttribute("r").rstrip("0123456789")
                cells[column] = (strings[int(raw)] if cell.getAttribute("t") == "s" else raw).strip()
        try:
            angle = float(cells.get("B", "nan"))
        except ValueError:
            angle = float("nan")
        if cells.get("C") in {"A", "B"} and isfinite(angle):
            valid.append((int(row.getAttribute("r")), cells.get("A", ""), cells["C"], angle % 360))
        else:
            invalid += 1

    split = []
    unnamed = 0
    for row, alliance, role, angle in valid:
        continuing = (split and split[-1][1][-1][0] == row - 1
                      and (not alliance or split[-1][0] == alliance))
        if continuing:
            split[-1][1].append((row, role, angle))
        elif alliance:
            split.append((alliance, [(row, role, angle)]))
        else:
            unnamed += 1
    short = [records for _, records in split if len(records) < 7]
    ingest = {"short_blocks": len(short), "short_block_marks": sum(map(len, short)),
              "unnamed_marks": unnamed, "ineligible_sheet_rows": invalid}
    return [(group, records) for group, records in split if len(records) >= 7], ingest


def circular_gap(a, b):
    gap = abs(a % 360 - b % 360)
    return min(gap, 360 - gap)


def describe_prefix(prefix):
    parts = [[angle for _, label, angle in prefix if label == role][-2:] for role in ("A", "B")]
    if any(len(part) != 2 for part in parts):
        return None, "insufficient_role_history"
    within = [circular_gap(*part) for part in parts]
    if 180 in within:
        return None, "antipodal_midpoint"
    centers = []
    for part in parts:
        angles = list(map(radians, part))
        x, y = fsum(map(cos, angles)), fsum(map(sin, angles))
        if hypot(x, y) == 0:
            raise ArithmeticError("undefined angle mean")
        centers.append(degrees(atan2(y, x)))
    streak = 0
    for previous, current in zip(prefix[-2::-1], prefix[:0:-1]):
        if previous[1] == current[1]:
            break
        streak += 1
    jitter = max(1.93, *within)
    return [1.0, log(streak + 1), log(len(prefix)), log(jitter / 1.93),
            log(1 + circular_gap(*centers) / jitter)], None


def opportunities(blocks):
    rows, deletions, terminals = [], [], []
    for alliance, records in blocks:
        start = records[0][0]
        for index, (mark, following) in enumerate(zip(records, records[1:]), 1):
            row, label, _ = mark
            next_row, next_label, _ = following
            x, abstain = describe_prefix(records[:index])
            rows.append({"alliance": alliance, "block": start, "row": row, "target": next_row,
                         "x": x, "reason": abstain, "error": int(label == next_label)})
            if index + 1 < len(records) and label != next_label and records[index + 1][1] == label:
                changed = [record for record in records if record[0] != next_row]
                features, reason = describe_prefix(changed[:index])
                assert (features, reason) == (x, abstain)
                deletions.append({"block": start, "row": row, "removed": next_row,
                                  "retained": changed[index][0], "x": features, "reason": reason})
        terminals.append({"alliance": alliance, "block": start,
                          "row": records[-1][0], "reason": "terminal_mark"})
    return rows, deletions, terminals


def prob(features, coefficients):
    return 1 / (1 + exp(-fsum(x * b for x, b in zip(features, coefficients))))


def fit_independently(cases, dimensions):
    groups = Counter(case["block"] for case in cases)
    data = [(case["x"][:dimensions], case["error"], 1 / (len(groups) * groups[case["block"]]))
            for case in cases]
    # The trace bounds the Hessian norm, so this gradient step is stable globally.
    lipschitz = 0.02 + fsum(weight * fsum(v * v for v in x) / 4 for x, _, weight in data)
    beta = [0.0] * dimensions
    for _ in range(30000):
        residuals = [(x, weight * (prob(x, beta) - y)) for x, y, weight in data]
        gradient = [fsum(x[i] * residual for x, residual in residuals) + 0.02 * beta[i]
                    for i in range(dimensions)]
        if max(map(abs, gradient)) < 2e-11:
            return beta
        beta = [b - g / lipschitz for b, g in zip(beta, gradient)]
    raise ArithmeticError("reference gradient descent did not converge")


def replay(rows):
    groups = sorted({case["alliance"] for case in rows if case["x"] is not None})
    output, coefficients = {}, {}
    if len(groups) < 2:
        return output, coefficients
    supported = [case for case in rows if case["x"] is not None]
    for group in groups:
        training = [case for case in supported if case["alliance"] != group]
        fits = [fit_independently(training, dimensions) for dimensions in (4, 5)]
        coefficients[group] = fits[1][-1]
        output.update({case["row"]: [prob(case["x"], fit) for fit in fits]
                       for case in supported if case["alliance"] == group})
    return output, coefficients


def brier(rows, predictions):
    losses = defaultdict(list)
    for case in rows:
        if case["row"] in predictions:
            losses[case["block"]].append([(value - case["error"]) ** 2
                                          for value in predictions[case["row"]]])
    if losses:
        return [mean(mean(loss[index] for loss in group) for group in losses.values())
                for index in range(2)]
    return None


def gain(rows):
    values = brier(rows, replay(rows)[0])
    return values[0] - values[1] if values is not None else None


def compare(first, second):
    if isinstance(first, dict):
        assert first.keys() == second.keys(), (first.keys(), second.keys())
        for key in first:
            compare(first[key], second[key])
    elif isinstance(first, list):
        assert len(first) == len(second), (len(first), len(second))
        for a, b in zip(first, second):
            compare(a, b)
    elif isinstance(first, float):
        assert isclose(first, second, abs_tol=2e-8, rel_tol=2e-8), (first, second)
    else:
        assert first == second, (first, second)


def verify(workbook, cases_file):
    source, ingest = reading(workbook)
    rows, deletions, terminals = opportunities(source)
    predictions, coefficients = replay(rows)
    originals = {row["row"]: row for row in rows}
    for row in rows:
        row["prediction"] = predictions.get(row["row"])
    for case in deletions:
        assert originals[case["row"]]["error"] == 0
        case["before"] = predictions.get(case["row"])
        case["after"] = predictions.get(case["row"])

    panel = defaultdict(list)
    blocks = defaultdict(list)
    for case in rows:
        panel[case["alliance"]].append(case)
        blocks[case["block"]].append(case)
    informative = 0
    by_alliance, by_block = {}, {}
    for groups, target in ((panel, by_alliance), (blocks, by_block)):
        for key, subset in groups.items():
            supported = [row for row in subset if row["x"] is not None]
            useful_errors = sum(row["error"] for row in supported)
            target[key] = {"transitions": len(subset), "errors": sum(row["error"] for row in subset),
                           "supported": len(supported), "supported_errors": useful_errors,
                           "brier": brier(subset, predictions)}
            if groups is panel and 0 < useful_errors < len(supported):
                informative += 1

    omissions = {group: gain([case for case in rows if case["alliance"] != group])
                 for group in panel}
    removed = min(by_block, key=lambda block: (-by_block[block]["supported_errors"], block))
    removed_gain = gain([case for case in rows if case["block"] != removed])
    values = brier(rows, predictions)
    primary = values[0] - values[1] if values is not None else None
    changes = [primary, removed_gain, *omissions.values()]
    if informative < 3 or primary is None:
        verdict = "insufficient coverage"
    elif primary <= 0 or not any(value < 0 for value in coefficients.values()):
        verdict = "expected improvement not supported on this panel"
    elif any(change is None or change <= 0 for change in changes) or any(
            value >= 0 for value in coefficients.values()):
        verdict = "inconclusive stability"
    else:
        verdict = "positive descriptive calibration"

    covered = [row for row in rows if row["x"] is not None]
    scored = [row for row in rows if row["prediction"] is not None]
    scored_deletions = [case for case in deletions if case["after"] is not None]
    summary = {
        "blocks": len(source), "alliances": len(panel), "ingest": ingest, "transitions": len(rows),
        "errors": sum(row["error"] for row in rows), "covered": len(covered),
        "covered_errors": sum(row["error"] for row in covered), "scored": len(scored),
        "scored_errors": sum(row["error"] for row in scored),
        "coverage_abstentions": dict(Counter(row["reason"] for row in rows if row["reason"])),
        "terminal_marks": len(terminals), "informative_alliances": informative,
        "primary_brier": values, "primary_gain": primary, "coefficients": coefficients,
        "alliance_omissions": omissions, "block_omission": removed_gain,
        "block_omission_error_count": by_block[removed]["supported_errors"],
        "deletions": len(deletions), "deletions_supported": sum(d["x"] is not None for d in deletions),
        "deletions_scored": len(scored_deletions),
        "deletions_at_or_above_base": sum(case["after"][1] >= case["after"][0] for case in scored_deletions),
        "deletion_prefix_abstentions": dict(Counter(case["reason"] for case in deletions if case["reason"])),
        "verdict": verdict,
    }
    if cases_file is not None:
        expected = json.loads(cases_file.read_text(encoding="utf-8"))
        compare(summary, expected["summary"])
        compare(by_alliance, expected["by_alliance"])
        compare({str(key): value for key, value in by_block.items()}, expected["by_block"])
        compare(removed, expected["omitted_block"])
        compare(rows, expected["opportunities"])
        compare(deletions, expected["deletions"])
        compare(terminals, expected["terminal_marks"])
        print(f"Matched {len(rows)} opportunities, {len(deletions)} deletions, and {len(terminals)} termini.")
    print(json.dumps(summary, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--cases", type=Path, help="optional PRIVATE JSON from score.py")
    args = parser.parse_args()
    verify(args.workbook, args.cases)


if __name__ == "__main__":
    main()
