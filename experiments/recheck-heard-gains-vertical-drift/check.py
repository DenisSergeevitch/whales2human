"""Read the pinned XLSX as XML and independently replay the registered comparisons."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import isfinite, sqrt
import os
from pathlib import Path, PurePosixPath
import random
import xml.etree.ElementTree as ET
from zipfile import ZipFile

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

DIGEST = "3900002181b1112f21e3ae80bd95bcb3e65a5cbaba31ecc92147f47828123b10"
P = ["history", "history_gain", "acoustic", "forecast", "late"]
Q = ["history", "acoustic"]


def fragment(value):
    try:
        value = float(value)
        return value if isfinite(value) else float("nan")
    except (TypeError, ValueError):
        return float("nan")


def archive_rows(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected workbook contents")
    with ZipFile(path) as archive:
        xml = lambda name: ET.fromstring(archive.read(name))
        workbook = xml("xl/workbook.xml")
        view = workbook.find(".//{*}workbookView")
        active = int(view.get("activeTab", "0")) if view is not None else 0
        sheet = workbook.findall(".//{*}sheet")[active]
        sheet_id = next(value for key, value in sheet.attrib.items() if key.endswith("}id"))
        rels = xml("xl/_rels/workbook.xml.rels")
        target = next(link.get("Target") for link in rels if link.get("Id") == sheet_id)
        sheet_path = target[1:] if target.startswith("/") else str(PurePosixPath("xl") / target)
        strings = []
        if "xl/sharedStrings.xml" in archive.namelist():
            for element in xml("xl/sharedStrings.xml"):
                strings.append("".join(part.text or "" for part in element.findall(".//{*}t")))
        for record in xml(sheet_path).findall(".//{*}row"):
            line = int(record.get("r"))
            if line < 2:
                continue
            cells = {}
            for cell in record.findall("{*}c"):
                col = cell.get("r").rstrip("0123456789")
                if col not in "ABCDEFGH" or len(col) != 1:
                    continue
                if cell.get("t") == "inlineStr":
                    value = "".join(part.text or "" for part in cell.findall(".//{*}t"))
                else:
                    value = cell.findtext("{*}v")
                    if value is not None and cell.get("t") == "s":
                        value = strings[int(value)]
                    elif value is not None and cell.get("t") not in ("str", "e"):
                        value = fragment(value)
                        if isfinite(value) and value.is_integer():
                            value = int(value)
                if value is not None:
                    cells[col] = value
            if cells:
                yield line, cells


def input_dives(path):
    tag = dive = None
    blocks = defaultdict(list)
    invalid = []
    for line, row in archive_rows(path):
        tag = row.get("A") or tag
        dive = row.get("B") or dive
        if tag is None or dive is None:
            invalid.append([line, "missing tag or dive"])
            continue
        others = fragment(row.get("D")) - 1
        if not isfinite(others) or not others.is_integer() or others < 0:
            others = float("nan")
        blocks[str(tag), str(dive)].append((fragment(row.get("C")), fragment(row.get("H")),
                                           fragment(row.get("G")), fragment(row.get("E")), others))
    valid = {}
    for (tag, dive), samples in blocks.items():
        if [row[0] for row in samples] == list(range(1, len(samples) + 1)):
            valid[(tag, dive)] = samples
        else:
            invalid.append([tag, dive, "nonconsecutive minute indices", len(samples)])
    return valid, sum(map(len, blocks.values())), invalid


def table(dives, with_exclusions, rotated=None):
    early, wide, rejected = [], [], []
    for (tag, dive), samples in dives.items():
        depth = [row[1] for row in samples]
        pause = [row[2] for row in samples]
        level = [row[3] for row in samples]
        h = [row[4] for row in samples]
        if rotated and (offset := rotated[tag, dive]):
            h = h[-offset:] + h[:-offset]
        steps = [float("nan")] + [b - a for a, b in zip(depth, depth[1:])]
        for i, _ in enumerate(samples):
            case = (tag, dive, i + 1)
            date = tag[:8]
            t = i + 1
            if i == 0:
                rejected.append((*case, "detectability", "no previous minute"))
            elif with_exclusions:
                prev = [t, t * t, h[i - 1], depth[i - 1], steps[i], pause[i - 1], level[i - 1]]
                here = prev + [pause[i] - pause[i - 1], level[i] - level[i - 1]]
                if all(map(isfinite, [*here, h[i]])):
                    wide.append((case, date, h[i], [prev, here]))
                else:
                    rejected.append((*case, "detectability", "missing required field"))
            if i < 2:
                rejected.append((*case, "primary", "fewer than two preceding minutes"))
            if i + 2 >= len(samples):
                message = "requires t+2" if i + 1 < len(samples) else "missing target minute"
                rejected.append((*case, "primary", message))
            if i < 2 or i + 2 >= len(samples):
                continue
            history = [t, t * t, h[i - 1], depth[i], steps[i - 1], steps[i],
                       abs(steps[i]), abs(steps[i] - steps[i - 1])]
            acoustic = history + [pause[i - 1], pause[i], level[i - 1], level[i]]
            target = abs(steps[i + 1] - steps[i])
            if not all(map(isfinite, [target, *acoustic, *h[i:i + 3]])):
                rejected.append((*case, "primary", "missing required field"))
                continue
            g = max(h[i] - h[i - 1], 0)
            g_future = max(h[i + 2] - h[i + 1], 0)
            early.append((case, date, target,
                          [history, history + [g], acoustic, acoustic + [g], acoustic + [g_future]]))
    return early, wide, rejected


def fit(matrix, target, test):
    matrix = np.asarray(matrix, dtype=float)
    test = np.asarray(test, dtype=float)
    center = matrix.mean(axis=0)
    centered = matrix - center
    spread = np.sqrt(np.mean(centered ** 2, axis=0))
    spread[spread == 0] = 1
    standardized = centered / spread
    size = matrix.shape[1]
    augmented = np.vstack([np.column_stack((np.ones(len(matrix)), standardized)),
                           np.column_stack((np.zeros(size), np.identity(size)))])
    weights, *_ = np.linalg.lstsq(augmented, np.r_[target, np.zeros(size)], rcond=None)
    fitted = np.maximum(0, weights[0] + ((test - center) / spread) @ weights[1:])
    return fitted, weights[1:] / spread


def estimate(rows, model_names, skip=None):
    grouped = defaultdict(list)
    for case in rows:
        if case[1] != skip:
            grouped[case[1]].append(case)
    counts = {day: len(samples) for day, samples in grouped.items()}
    fitted, mae = {}, {}
    slope = {name: {} for name in model_names}
    for day, test in sorted(grouped.items()):
        train = [sample for group, entries in grouped.items() if group != day for sample in entries]
        day_predictions = []
        for column, name in enumerate(model_names):
            prediction, weights = fit(
                [sample[3][column] for sample in train], [sample[2] for sample in train],
                [sample[3][column] for sample in test],
            )
            day_predictions.append(prediction)
            slope[name][day] = weights.tolist()
        matrix = np.array(day_predictions).T
        mae[day] = np.mean(np.abs(matrix - np.array([item[2] for item in test])[:, None]), axis=0)
        fitted.update((row[0], estimates) for row, estimates in zip(test, matrix))
    return np.mean(list(mae.values()), axis=0), fitted, mae, slope, counts


def decision(rows):
    total = Counter(row[1] for row in rows)
    if len(total) < 2:
        return "coverage", None, None, None, None
    gains = Counter(row[1] for row in rows if row[3][3][-1])
    dates_with_variation = sum(0 < gains[date] < total[date] for date in total)
    busiest = sorted(total, key=lambda date: (-gains[date], date))[0]
    full = estimate(rows, P)
    reduced = estimate(rows, P, busiest) if len(total) >= 3 else None
    history, actual, future = full[0][2:]
    slope = np.mean([c[-1] for c in full[3]["forecast"].values()])
    enough = dates_with_variation >= 6
    larger_gain = history > 0 and 1 - actual / history >= 0.05 and actual < future
    reduced_gain = reduced is not None and reduced[0][3] < min(reduced[0][2], reduced[0][4])
    verdict = ("candidate" if slope > 0 and larger_gain and reduced_gain else "fails") if enough else "coverage"
    return verdict, full, reduced, dates_with_variation, busiest


def calibrate(dives):
    rng = random.Random(281451)
    counts = {str(effect): Counter(candidate=0, fails=0, coverage=0) for effect in (0, 10, 5)}
    for _ in range(200):
        shifts = {key: rng.randint(1, len(rows) - 1) if len(rows) > 1 else 0
                  for key, rows in dives.items()}
        outcomes, _, _ = table(dives, False, shifts)
        for effect, tally in counts.items():
            planted = [(key, date, y + int(effect) * model[3][-1], model)
                       for key, date, y, model in outcomes]
            tally[decision(planted)[0]] += 1
    return counts


def require(condition, message):
    if not condition:
        raise ValueError(message)


def near(actual, expected):
    np.testing.assert_allclose(actual, expected, atol=1e-8, rtol=1e-8)


def compare_models(estimate_result, recorded, counts):
    averaged, _, days, slopes, _ = estimate_result
    near(averaged, recorded["mae"])
    require(set(days) == set(recorded["dates"]), "date membership differs")
    for date, result in recorded["dates"].items():
        near(days[date], result["mae"])
        require(counts[date] == result["n"], "case count by date differs")
        for name, coeff in slopes.items():
            near(coeff[date], recorded["slopes"][name][date])


def compare_ledger(saved, data, primary, detect, rejected, invalid, estimates, simulations, verdict, smaller):
    registered = data["primary"]
    require(registered["verdict"] == verdict, "verdict differs")
    require(len(primary) == data["primary_n"] and len(detect) == data["detectability_n"], "coverage differs")
    require(saved["excluded"] == [list(r) for r in rejected] and saved["missing"] == invalid, "exclusion ledger differs")
    require(data["calibration"] == simulations, "calibration tally differs")
    for sample, estimate_result, result, key in (
        (primary, estimates[0], registered["full"], "primary"),
        (detect, estimates[1], data["detectability"], "detectability"),
    ):
        by_date = Counter(row[1] for row in sample)
        compare_models(estimate_result, result, by_date)
        predictions = estimate_result[1]
        require(len(saved[key]) == len(sample), f"{key} ledger length differs")
        for row, recorded in zip(sample, saved[key]):
            case, date, target, features = row
            require(list(case) == recorded["case"] and date == recorded["date"], "case locator differs")
            near(target, recorded["target"])
            near(predictions[case], recorded["predictions"])
            if key == "primary":
                near(features[3][-1], recorded["gain"])
                near(features[4][-1], recorded["late"])
                errors = abs(predictions[case] - target)
                for comparator, column in (("acoustic", 2), ("late", 4)):
                    if abs(errors[3] - errors[column]) > 1e-8:
                        require((errors[3] >= errors[column]) == (comparator in recorded["ties_or_loses"]),
                                "case comparison differs")
    reduced_counts = Counter(row[1] for row in primary if row[1] != registered["largest_date"])
    compare_models(smaller, registered["without_largest"], reduced_counts)
    support = Counter(row[1] for row in primary if row[3][3][-1] > 0)
    for date, item in registered["full"]["dates"].items():
        require(support[date] == item["positive"], "positive support differs")
    require(sum(0 < support[d] < n for d, n in estimates[0][4].items()) == registered["supported_dates"],
            "number of variable dates differs")
    for name, comparator in (("acoustic", 2), ("late", 4)):
        differences = [mae[comparator] - mae[3] for mae in estimates[0][2].values()]
        n = len(differences)
        t = {7: 2.446912, 8: 2.364624}[n]
        mean = sum(differences) / n
        half = t * sqrt(sum((value - mean) ** 2 for value in differences) / (n * (n - 1)))
        near([mean, mean - half, mean + half], registered["paired_intervals"][name])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--cases", type=Path, help="verify the private prediction and exclusion ledger")
    args = parser.parse_args()
    dives, n, invalid = input_dives(args.input)
    simulations = calibrate(dives)
    primary, wide, rejected = table(dives, True)
    verdict, full, smaller, supported, removed = decision(primary)
    detection = estimate(wide, Q)
    if args.cases:
        saved = json.loads(args.cases.read_text(encoding="utf-8"))
        data = saved["report"]
        require(data["source_minutes"] == n and data["valid_dives"] == len(dives), "source counts differ")
        require(data["primary"]["largest_date"] == removed, "removed date differs")
        compare_ledger(saved, data, primary, wide, rejected, invalid, (full, detection), simulations,
                       verdict, smaller)
        print("Every case locator, prediction, exclusion and simulated tally agrees.")
    print(f"{n} source minutes, {len(dives)} dives; {len(primary)} primary windows across "
          f"{len(full[2])} dates ({supported} with both gain states). Verdict: {verdict}.")
    print("Primary MAE, history / history+gain / acoustic / forecast / late:",
          " ".join(f"{value:.6f}" for value in full[0]))
    print("Without most exposed date:", " ".join(f"{value:.6f}" for value in smaller[0]))
    print(f"Count audit ({len(wide)} pairs) MAE:", " ".join(f"{value:.6f}" for value in detection[0]))
    print(f"Calibration (200 draws each): {json.dumps(simulations, sort_keys=True)}")


if __name__ == "__main__":
    main()
