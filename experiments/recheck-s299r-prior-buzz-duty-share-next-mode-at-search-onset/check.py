"""Reconstruct private S299R opportunities and independently refit held-date models."""

import argparse
import csv
import hashlib
import json
import math
import os
from collections import Counter
from fractions import Fraction
from pathlib import Path
from statistics import median

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

DIGEST = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"


def verify_equal(actual, expected, description):
    if actual != expected:
        raise ValueError(f"Disagreement in {description}")


def rational(text):
    try:
        return Fraction(text)
    except (ValueError, ZeroDivisionError):
        return None


def recover(file):
    verify_equal(hashlib.sha256(file.read_bytes()).hexdigest(), DIGEST, "source digest")
    all_marks = {}
    active = {}
    stats = Counter()
    with file.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream)
        header = next(reader)
        for line, values in enumerate(reader, 2):
            data = dict(zip(header, values))
            tag, label, exposure = (data[k] for k in ("ind", "label", "ExposureType"))
            tag_marks = all_marks.setdefault(tag, {})
            start, duration, count = map(rational, (data["sfromtot"], data["duration"], data["ClickN"]))
            stats["rows"] += 1
            if exposure in ("CAS", "HPS", "MPS"):
                active.setdefault(tag, []).append(start)
            if duration is not None and 0 <= duration <= Fraction(1, 10**9) and count == 0:
                stats["empty"] += 1
                continue
            tag_marks.setdefault((start, duration, label, exposure, count), []).append((line, data))
    ledger = {}
    for tag, mapping in all_marks.items():
        stats["copies"] += sum(len(value) - 1 for value in mapping.values())
        output = {}
        for key, value in mapping.items():
            start, duration, label, exposure, _ = key
            row = value[0][0]
            if label == "RC":
                ledger[row] = output[row] = {
                    "reason": "mark_or_time", "primary_reason": None, "row": row,
                    "copies": [pair[0] for pair in value], "tag": tag, "date": tag[:-1], "segment": None}
        exposures = active.get(tag, [])
        if any(s is None or s < 0 for s in exposures) or any(
                key[0] is None or key[0] < 0 for key in mapping):
            continue
        cutoff = min(exposures, default=math.inf)
        by_start = sorted(mapping, key=lambda key: (key[0], mapping[key][0][0]))
        terminal = next((key[0] for key in by_start if key[1] is None or key[1] <= 0), math.inf)
        if terminal != math.inf:
            stats["invalid_end"] += 1
        original_columns = {}
        for key, aliases in mapping.items():
            column_map = {}
            for name in ("depth_first", "pitch_first", "ICI_med", "Lat_whale", "Lon_whale"):
                numbers = [rational(data[name]) for _, data in aliases]
                column_map[name] = numbers[0] if all(value == numbers[0] for value in numbers) else None
            original_columns[key] = column_map
        blocks = []
        valid = [key for key in by_start if key[0] < terminal]
        buffer = set()
        for i, key in enumerate(valid):
            start, length, label, exposure, _ = key
            end = start + length
            if end > terminal:
                # The unresolved mark censors its entire open overlap component.
                buffer.update(valid[j] for j in range(i) if valid[j][0] + valid[j][1] > start)
                buffer.add(key)
            for earlier in reversed(valid[:i]):
                if earlier[0] == start or earlier[0] + earlier[1] > start:
                    buffer.update((key, earlier))
        previous = None
        current_block = []
        for key in valid:
            start, length, label, exposure, _ = key
            if key in buffer or exposure != "BP" or label not in ("RC", "BUZZ") or start >= cutoff or start + length > cutoff:
                previous = None
                continue
            if previous is None or start - previous[0] - previous[1] > 300:
                current_block = []
                blocks.append(current_block)
            current_block.append(key)
            previous = key
        earlier_rc = []
        for block_index, block in enumerate(blocks):
            for i, key in enumerate(block):
                t, _, label, _, _ = key
                if label != "RC":
                    continue
                row = mapping[key][0][0]
                item = output[row]
                item.update(segment=block_index, reason="successor_or_predecessor")
                columns = original_columns[key]
                depth, pitch = columns["depth_first"], columns["pitch_first"]
                if i > 0 and i < len(block) - 1:
                    predecessor, subsequent = block[i - 1:i + 2:2]
                    outcome = subsequent[2]
                    item.update(target=int(outcome == "BUZZ"), discordant=any(
                        data["nextLabel"] != outcome for _, data in mapping[key]))
                    pd = original_columns[predecessor]["depth_first"]
                    item["reason"] = "timing" if subsequent[0] - t < 1 else "context"
                    if item["reason"] == "context" and None not in (depth, pitch, pd) and earlier_rc:
                        age = math.log1p(float(t - predecessor[0] - predecessor[1]))
                        prior_buzz = int(predecessor[2] == "BUZZ")
                        item.update(reason="included", primary_reason="short_segment",
                                    shared=[float(depth), float(pitch), float((depth - pd) / (t - predecessor[0])),
                                            math.log1p(float(t - block[0][0])), math.log1p(float(t)),
                                            math.log(float(median(earlier_rc[-10:])))],
                                    broad=[prior_buzz, age])
                        if t - block[0][0] >= 60:
                            portions = {
                                mode: [max(0, start + duration - max(t - 60, start))
                                       for start, duration, label, *_ in block[:i] if mode == label]
                                for mode in ("RC", "BUZZ")}
                            regular, buzz = map(sum, portions.values())
                            item["primary_reason"] = "one_mode_window"
                            if regular > 0 and buzz > 0:
                                item["primary_reason"] = "place"
                                lat, lon = columns["Lat_whale"], columns["Lon_whale"]
                                if lat is not None and lon is not None and abs(lat) <= 90 and abs(lon) <= 180:
                                    last_buzz = max(start + length for start, length, label, *_ in block[:i]
                                                    if label == "BUZZ")
                                    item.update(primary_reason="included",
                                                history=[sum(v > 0 for v in portions["RC"]),
                                                         sum(v > 0 for v in portions["BUZZ"]), prior_buzz,
                                                         math.log1p(float(t - last_buzz)), age,
                                                         math.log1p(float(regular + buzz))],
                                                place=[round(20 * lat) / 20, round(20 * lon) / 20],
                                                share=float(buzz / (regular + buzz)))
                ici = columns["ICI_med"]
                if ici is not None and Fraction(1, 5) <= ici <= Fraction(5, 2):
                    earlier_rc.append(ici)
    return ledger, stats


def logit_model(train, y):
    def objective(coef):
        linear = train @ coef
        penalty = coef.copy()
        penalty[0] = 0
        return (np.logaddexp(0, linear).sum() - y @ linear + penalty @ penalty / 2,
                train.T @ (expit(linear) - y) + penalty)

    solution = minimize(objective, np.zeros(train.shape[1]), jac=True, method="L-BFGS-B",
                        options={"ftol": 1e-15, "gtol": 1e-9, "maxiter": 3000})
    if not solution.success and max(abs(solution.jac)) > 1e-4:
        raise ArithmeticError("independent logistic fit did not converge")
    return solution.x


def check_predictions(cases, report):
    checked = 0
    max_error = 0.
    for mode, model in report["models"].items():
        broad = mode == "broad"
        included = [r for r in cases if r["reason"] == "included"
                    and (broad or r["primary_reason"] == "included")]
        verify_equal(len(included), model["rows"], mode + " row count")
        group_counts = {group: [sum(r["target"] == y for r in included if r["date"] == group)
                                for y in (0, 1)] for group in sorted({r["date"] for r in included})}
        verify_equal(group_counts, model["groups"], mode + " by-date counts")
        if model["status"] in ("insufficient group support", "unresolved fold"):
            continue
        target = np.array([r["target"] for r in included])
        features = np.array([r["shared"] + ([] if broad else r["history"])
                             + (r["place"] if mode == "primary" else []) for r in included])
        additions = np.array([r["broad"] if broad else [r["share"]] for r in included])
        baseline_losses, augmented_losses, contrasts = [], [], []
        for group in group_counts:
            is_test = np.array([r["date"] == group for r in included])
            train = ~is_test
            center = features[train].mean(axis=0)
            spread = features[train].std(axis=0)
            columns = [np.ones(len(features))]
            quadratic = []
            for index, values in enumerate(features.T):
                if spread[index] > 1e-12:
                    standardized = (values - center[index]) / spread[index]
                    columns.append(standardized)
                    if broad or index not in {6, 7, 8}:
                        quadratic.append(standardized ** 2)
            base = np.column_stack(columns + quadratic)
            first = logit_model(base[train], target[train])
            # Build low and high feature rows directly with the fold's training scale.
            contrasts_at = (0., 1.) if broad else np.percentile(additions[train, 0], [25, 75])
            center, spread = additions[train].mean(axis=0), additions[train].std(axis=0)
            keep = spread > 1e-12

            def full_design(baseline, cue):
                return np.column_stack((baseline, (cue[:, keep] - center[keep]) / spread[keep]))

            second = logit_model(full_design(base[train], additions[train]), target[train])
            predictions = [expit(base[is_test] @ first),
                           expit(full_design(base[is_test], additions[is_test]) @ second)]
            for position in contrasts_at:
                alternate = additions[is_test].copy()
                alternate[:, 0] = position
                predictions.append(expit(full_design(base[is_test], alternate) @ second))
            stored = np.array([r["predictions"][mode] for r, take in zip(included, is_test) if take])
            max_error = max(max_error, float(np.max(abs(stored - np.array(predictions).T))))
            checked += len(stored)
            for estimates, target_list in zip(predictions, (baseline_losses, augmented_losses)):
                estimates = np.clip(estimates, 1e-6, 1 - 1e-6)
                observed = target[is_test]
                target_list.append(float(-np.mean(np.log(np.where(observed, estimates, 1 - estimates)))))
            contrasts.append(float(np.mean(predictions[3] - predictions[2])))
        reference = model["equal_loss"]
        np.testing.assert_allclose([np.mean(baseline_losses), np.mean(augmented_losses)], reference,
                                   atol=2e-6, rtol=0)
        np.testing.assert_allclose(np.mean(contrasts), model["contrast"], atol=2e-6, rtol=0)
        np.testing.assert_allclose(np.subtract(baseline_losses, augmented_losses),
                                   list(model["date_gain"].values()), atol=2e-6, rtol=0)
    if max_error > 2e-5:
        raise ValueError(f"Forecast disagreement, probability max abs difference {max_error:.8g}")
    return checked, max_error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("ledger", nargs="?", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    case_file = args.cases or args.ledger
    if case_file is None:
        parser.error("supply the private ledger produced by score.py")
    saved = json.loads(case_file.read_text(encoding="utf-8"))
    recovered, stats = recover(args.input)
    for item in saved["cases"]:
        expected = {key: value for key, value in item.items() if key not in {"predictions", "errors"}}
        verify_equal(recovered.pop(item["row"]), expected, f"source line {item['row']}")
        for mode, errors in item.get("errors", {}).items():
            verify_equal(errors, [(p >= .5) != item["target"] for p in item["predictions"][mode][:2]],
                         "private error flag")
    verify_equal(len(recovered), 0, "unexpected opportunities")
    for key in ("rows", "empty", "copies", "invalid_end"):
        verify_equal(stats[key], saved["report"]["input"].get(key, 0), key)
    forecasts, error = check_predictions(saved["cases"], saved["report"])
    print(f"INDEPENDENT_CHECK PASS: {len(saved['cases'])} RC candidates, "
          f"{forecasts} held-date predictions, max absolute probability difference {error:.8g}")


if __name__ == "__main__":
    main()
