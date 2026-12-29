"""Calibrate next-mark alternation errors on a pinned S2526P workbook."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import exp, isfinite, log, log1p
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile


DIGEST = "43ef72e826876e0ba4a49ff9b94926316bf70fab9ed8dbbe02288d2c79e64ffc"
DIRECTORY = "xl/"
SCALE = 1.93
MIN_MARKS = 7
PENALTY = 0.01


def read_blocks(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("S2526P workbook SHA-256 mismatch")
    ns = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with ZipFile(path) as book:
        pool = ET.fromstring(book.read(DIRECTORY + "sharedStrings.xml"))
        strings = ["".join(node.text or "" for node in item.findall(".//x:t", ns))
                   for item in pool]
        sheet = ET.fromstring(book.read(DIRECTORY + "worksheets/sheet3.xml"))
    blocks = []
    counts = Counter(ineligible_sheet_rows=0, unnamed_marks=0)
    previous = None
    current = None
    rows = sorted(sheet.findall("x:sheetData/x:row", ns), key=lambda row: int(row.attrib["r"]))
    for row in rows[1:]:
        index = int(row.attrib["r"])
        cells = {}
        for cell in row.findall("x:c", ns):
            value = cell.findtext("x:v", namespaces=ns)
            if value is not None:
                raw = strings[int(value)] if cell.get("t") == "s" else value
                cells[cell.get("r").rstrip("0123456789")] = raw.strip()
        role = cells.get("C")
        alliance = cells.get("A", "")
        try:
            bearing = float(cells.get("B", "nan"))
        except ValueError:
            bearing = float("nan")
        if role not in {"A", "B"} or not isfinite(bearing):
            counts["ineligible_sheet_rows"] += 1
            current = None
        else:
            if previous != index - 1 or (current and alliance and alliance != current["alliance"]):
                current = None
            if current is None and alliance:
                current = {"alliance": alliance, "block": index, "marks": []}
                blocks.append(current)
            if current is None:
                counts["unnamed_marks"] += 1
            else:
                current["marks"].append((index, role, bearing % 360))
        previous = index
    counts["short_blocks"] = sum(len(block["marks"]) < MIN_MARKS for block in blocks)
    counts["short_block_marks"] = sum(len(block["marks"]) for block in blocks
                                      if len(block["marks"]) < MIN_MARKS)
    return [block for block in blocks if len(block["marks"]) >= MIN_MARKS], dict(counts)


def direction_delta(first, second):
    return (second - first + 180) % 360 - 180


def feature_prefix(marks):
    history = {"A": [], "B": []}
    streak = 0
    previous = None
    for position, (_, role, bearing) in enumerate(marks, 1):
        streak = streak + 1 if previous is not None and role != previous else 0
        previous = role
        history[role].append(bearing)

    if min(map(len, history.values())) < 2:
        return None, "insufficient_role_history"
    centers = []
    changes = []
    for bearings in history.values():
        first, second = bearings[-2:]
        arc = direction_delta(first, second)
        if arc == -180:
            return None, "antipodal_midpoint"
        centers.append((first + arc / 2) % 360)
        changes.append(abs(arc))
    jitter = max(SCALE, *changes)
    center_gap = abs(centers[1] - centers[0])
    separation = min(center_gap, 360 - center_gap)
    return [1.0, log1p(streak), log(position), log(jitter / SCALE),
            log1p(separation / jitter)], None


def make_cases(blocks):
    opportunities, deletions, terminals = [], [], []
    for block in blocks:
        alliance = block["alliance"]
        block_id = block["block"]
        marks = block["marks"]
        for index, (row, role, _) in enumerate(marks[:-1]):
            next_row, next_role, _ = marks[index + 1]
            prefix = marks[:index + 1]
            features, reason = feature_prefix(prefix)
            reversed_labels = [(r, "B" if v == "A" else "A", b) for r, v, b in prefix]
            if feature_prefix(reversed_labels) != (features, reason):
                raise AssertionError("prefix changed on exchanging roles")
            modified = prefix + [(r, "B" if v == "A" else "A", (b + 90) % 360)
                                 for r, v, b in marks[index + 1:]]
            if feature_prefix(modified[:index + 1]) != (features, reason):
                raise AssertionError("prefix changed on replacing the suffix")
            case = {"alliance": alliance, "block": block_id, "row": row, "target": next_row,
                    "error": int(role == next_role), "x": features, "reason": reason}
            opportunities.append(case)
            if index + 2 < len(marks) and role != next_role and role == marks[index + 2][1]:
                deleted = marks[:index + 1] + marks[index + 2:]
                deleted_features, deleted_reason = feature_prefix(deleted[:index + 1])
                if (deleted_features, deleted_reason) != (features, reason):
                    raise AssertionError("prefix changed on deleting the next mark")
                deletions.append({"row": row, "block": block_id, "removed": next_row,
                                  "retained": marks[index + 2][0], "x": deleted_features,
                                  "reason": deleted_reason})
        terminals.append({"alliance": alliance, "block": block_id, "row": marks[-1][0],
                          "reason": "terminal_mark"})
    return opportunities, deletions, terminals


def dot(left, right):
    return sum(x * y for x, y in zip(left, right))


def sigmoid(value):
    tail = exp(-abs(value))
    return 1 / (1 + tail) if value >= 0 else tail / (1 + tail)


def solve_linear(matrix, vector):
    augmented = [row[:] + [value] for row, value in zip(matrix, vector)]
    size = len(vector)
    for column in range(size):
        pivot = max(range(column, size), key=lambda row: abs(augmented[row][column]))
        augmented[pivot], augmented[column] = augmented[column], augmented[pivot]
        divisor = augmented[column][column]
        augmented[column] = [value / divisor for value in augmented[column]]
        for row in range(size):
            if row != column:
                scale = augmented[row][column]
                augmented[row] = [a - scale * b for a, b in zip(augmented[row], augmented[column])]
    return [row[-1] for row in augmented]


def block_weights(cases):
    sizes = Counter(case["block"] for case in cases)
    return [1 / (len(sizes) * sizes[case["block"]]) for case in cases]


def fit(cases, size, *, penalize_intercept=True):
    weighted = [(case["x"][:size], case["error"], weight)
                for case, weight in zip(cases, block_weights(cases))]
    penalties = [PENALTY if i or penalize_intercept else 0.0 for i in range(size)]

    def objective(beta):
        penalized = beta if penalize_intercept else beta[1:]
        value = PENALTY * dot(penalized, penalized)
        for x, y, weight in weighted:
            z = dot(x, beta)
            value += weight * (max(z, 0) - y * z + log1p(exp(-abs(z))))
        return value

    beta = [0.0] * size
    for _ in range(100):
        gradient = [2 * penalty * value for penalty, value in zip(penalties, beta)]
        hessian = [[2 * penalties[i] if i == j else 0.0 for j in range(size)]
                   for i in range(size)]
        for x, y, weight in weighted:
            p = sigmoid(dot(x, beta))
            curvature = weight * p * (1 - p)
            for i, a in enumerate(x):
                gradient[i] += weight * (p - y) * a
                for j, b in enumerate(x):
                    hessian[i][j] += curvature * a * b
        if max(map(abs, gradient)) < 1e-10:
            return beta
        direction = solve_linear(hessian, gradient)
        current = objective(beta)
        step = 1.0
        for _ in range(30):
            updated = [b - step * d for b, d in zip(beta, direction)]
            if objective(updated) <= current + 1e-15:
                beta = updated
                break
            step *= 0.5
        else:
            raise ArithmeticError("Newton iteration could not lower the objective")
    raise ArithmeticError("Newton iteration did not converge")


def center_features(x, centers):
    return [1.0, *(value - center for value, center in zip(x[1:], centers))]


def forecast(cases, *, centered_unpenalized=False):
    supported = [case for case in cases if case["x"] is not None]
    alliances = sorted({case["alliance"] for case in supported})
    predictions = {}
    coefficients = {}
    if len(alliances) < 2:
        return predictions, coefficients
    for alliance in alliances:
        training = [case for case in supported if case["alliance"] != alliance]
        if centered_unpenalized:
            weights = block_weights(training)
            centers = [dot(column, weights) for column in zip(*(case["x"][1:] for case in training))]
            training = [dict(case, x=center_features(case["x"], centers)) for case in training]
        baseline = fit(training, 4, penalize_intercept=not centered_unpenalized)
        extended = fit(training, 5, penalize_intercept=not centered_unpenalized)
        coefficients[alliance] = extended[-1]
        for case in supported:
            if case["alliance"] == alliance:
                x = case["x"]
                if centered_unpenalized:
                    x = center_features(x, centers)
                predictions[case["row"]] = [sigmoid(dot(x[:4], baseline)), sigmoid(dot(x, extended))]
    return predictions, coefficients


def mean(values):
    return sum(values) / len(values) if values else None


def loss(cases, predictions):
    per_block = defaultdict(list)
    for case in cases:
        if case["row"] in predictions:
            per_block[case["block"]].append([(p - case["error"]) ** 2
                                            for p in predictions[case["row"]]])
    block_means = {block: [mean(list(column)) for column in zip(*values)]
                   for block, values in per_block.items()}
    if not block_means:
        return {"brier": None, "gain": None, "blocks": {}}
    brier = [mean(list(column)) for column in zip(*block_means.values())]
    return {"brier": brier, "gain": brier[0] - brier[1], "blocks": block_means}


def breakdown(cases, predictions, key):
    groups = defaultdict(list)
    for case in cases:
        groups[case[key]].append(case)
    return {group: {"transitions": len(rows), "errors": sum(row["error"] for row in rows),
                    "supported": sum(row["x"] is not None for row in rows),
                    "supported_errors": sum(row["error"] for row in rows if row["x"] is not None),
                    "brier": loss(rows, predictions)["brier"]}
            for group, rows in sorted(groups.items())}


def summary_and_cases(blocks, ingest):
    cases, deletions, terminals = make_cases(blocks)
    predictions, coefficients = forecast(cases)
    associations = breakdown(cases, predictions, "alliance")
    per_block = breakdown(cases, predictions, "block")
    primary = loss(cases, predictions)
    informative = sum(0 < row["supported_errors"] < row["supported"] for row in associations.values())
    omission = {}
    for alliance in associations:
        subset = [case for case in cases if case["alliance"] != alliance]
        omission[alliance] = loss(subset, forecast(subset)[0])["gain"]
    loudest_block = max(per_block, key=lambda b: (per_block[b]["supported_errors"], -b)) if per_block else None
    subset = [c for c in cases if c["block"] != loudest_block]
    block_drop = loss(subset, forecast(subset)[0])["gain"]
    contrasts = [primary["gain"], *omission.values(), block_drop]
    if informative < 3 or primary["gain"] is None:
        verdict = "insufficient coverage"
    elif primary["gain"] <= 0 or all(beta >= 0 for beta in coefficients.values()):
        verdict = "expected improvement not supported on this panel"
    elif all(gain is not None and gain > 0 for gain in contrasts) and all(
            beta < 0 for beta in coefficients.values()):
        verdict = "positive descriptive calibration"
    else:
        verdict = "inconclusive stability"

    for case in cases:
        case["prediction"] = predictions.get(case["row"])
    for deletion in deletions:
        probabilities = predictions.get(deletion["row"])
        deletion["before"] = probabilities
        deletion["after"] = probabilities
    scored_deletions = [case for case in deletions if case["after"] is not None]
    summary = {
        "blocks": len(blocks), "alliances": len(associations), "ingest": ingest,
        "transitions": len(cases), "errors": sum(c["error"] for c in cases),
        "covered": sum(c["x"] is not None for c in cases),
        "covered_errors": sum(c["error"] for c in cases if c["x"] is not None),
        "scored": len(predictions), "scored_errors": sum(c["error"] for c in cases if c["prediction"]),
        "coverage_abstentions": dict(Counter(c["reason"] for c in cases if c["reason"])),
        "terminal_marks": len(terminals), "informative_alliances": informative,
        "primary_brier": primary["brier"], "primary_gain": primary["gain"],
        "coefficients": coefficients, "alliance_omissions": omission, "block_omission": block_drop,
        "block_omission_error_count": per_block[loudest_block]["supported_errors"] if per_block else None,
        "deletions": len(deletions), "deletions_supported": sum(d["x"] is not None for d in deletions),
        "deletions_scored": len(scored_deletions),
        "deletions_at_or_above_base": sum(d["after"][1] >= d["after"][0] for d in scored_deletions),
        "deletion_prefix_abstentions": dict(Counter(d["reason"] for d in deletions if d["reason"])),
        "verdict": verdict,
    }
    private = {"summary": summary, "by_alliance": associations, "by_block": per_block,
               "omitted_block": loudest_block, "opportunities": cases, "deletions": deletions,
               "terminal_marks": terminals}
    return summary, private


def review_sensitivity(cases, omitted_block):
    frozen_predictions = {case["row"]: case["prediction"] for case in cases
                          if case["prediction"] is not None}
    predictions, coefficients = forecast(cases, centered_unpenalized=True)
    alliances = sorted(coefficients)
    frozen_blocks = loss(cases, frozen_predictions)["blocks"]
    frozen_by_alliance = {}
    refit_omissions = {}
    for alliance in alliances:
        in_alliance = [case for case in cases if case["alliance"] == alliance]
        scored_blocks = loss(in_alliance, frozen_predictions)["blocks"]
        frozen_by_alliance[alliance] = {
            "scored_blocks": len(scored_blocks),
            "summed_gain": sum(base - extended for base, extended in scored_blocks.values()),
        }
        outside = [case for case in cases if case["alliance"] != alliance]
        refit_omissions[alliance] = loss(
            outside, forecast(outside, centered_unpenalized=True)[0]
        )["gain"]
    outside_rr = [case for case in cases if case["alliance"] != "RR"]
    outside_block = [case for case in cases if case["block"] != omitted_block]
    sensitivity = loss(cases, predictions)
    return {
        "analysis": "post hoc: training-centered features, unpenalized intercept",
        "scored": len(predictions),
        "brier": sensitivity["brier"],
        "gain": sensitivity["gain"],
        "coefficients": coefficients,
        "alliance_omissions": refit_omissions,
        "block_omission": loss(
            outside_block, forecast(outside_block, centered_unpenalized=True)[0]
        )["gain"],
        "frozen_scored_blocks": len(frozen_blocks),
        "frozen_summed_gain": sum(base - extended for base, extended in frozen_blocks.values()),
        "frozen_by_alliance": frozen_by_alliance,
        "frozen_gain_excluding_rr_without_refit": loss(outside_rr, frozen_predictions)["gain"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--cases", type=Path, help="optional PRIVATE JSON output")
    output.add_argument("--review-sensitivity", action="store_true",
                        help="show aggregate results for the post hoc review check")
    args = parser.parse_args()
    blocks, ingest = read_blocks(args.workbook)
    if len(blocks) != 18:
        print(f"Panel discrepancy: expected 18 reviewed long blocks, found {len(blocks)}.")
        raise SystemExit(1)
    summary, private = summary_and_cases(blocks, ingest)
    if args.review_sensitivity:
        print(json.dumps(review_sensitivity(private["opportunities"], private["omitted_block"]),
                         indent=2))
        return
    print(json.dumps(summary, indent=2))
    if args.cases is not None:
        args.cases.write_text(json.dumps(private, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
