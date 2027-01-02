"""Re-read the archive and verify each case with an augmented least-squares fit."""

import argparse
import ast
from collections import defaultdict
import csv
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import io
import math
import os
from pathlib import Path
import zipfile

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np


DEPLOYMENTS = {"199": ("sw05_199a", "sw05_199b", "sw05_199c"),
               "182": ("sw17_182a", "sw17_182b"),
               "186": ("sw17_186a", "sw17_186b")}


def seconds(value):
    try:
        num = Decimal(value)
    except InvalidOperation:
        return None
    return num.quantize(Decimal("0.000001")) if num.is_finite() else None


def val(value):
    try:
        return float(value)
    except ValueError:
        return math.nan


def positive(value):
    return value is not None and value > 0


def features(mark):
    raw = mark["row"]
    if raw["buzztype"].strip() in {"NA", ""}:
        return None
    depth = val(raw["depth_mean"])
    vertical = val(raw["vspeed_mean"])
    tilt = val(raw["pitch_var"])
    effort = val(raw["odba_rms"])
    rate = val(raw["rMax"])
    if not all(map(math.isfinite, (depth, vertical, tilt, effort, rate))) or min(tilt, effort) < 0 or rate <= 0:
        return None
    return [math.log1p(effort), math.log(float(mark["length"])), depth, depth * depth,
            vertical, abs(vertical), math.sqrt(tilt), math.log(rate)]


def replay_tag(marks):
    if any(m["at"] is None for m in marks):
        for mark in marks:
            yield mark, {"reason": "tag_start_unknown"}
        return
    at_time = defaultdict(list)
    for mark in marks:
        at_time[mark["at"]].append(mark)
    sort = sorted(marks, key=lambda m: (m["at"], m["id"]))
    older_end = -math.inf
    for i, a in enumerate(sort):
        p = sort[i - 1] if i else None
        b = sort[i + 1] if i + 1 < len(sort) else None
        metadata = {"previous": p["id"] if p else None, "successor": b["id"] if b else None}
        if p is None:
            reason = "no_previous"
        else:
            if len(at_time[p["at"]]) > 1 or len(at_time[a["at"]]) > 1:
                reason = "history_start_tie"
            elif not positive(p["length"]) or not positive(a["length"]):
                reason = "history_duration"
            elif not 0 < a["at"] - p["end"] <= 600:
                reason = "history_gap"
            elif older_end > p["at"]:
                reason = "earlier_overlap_unknown"
            elif any(m["row"]["buzztype"].strip() in {"NA", ""} for m in (p, a)):
                reason = "history_class"
            else:
                pf, af = features(p), features(a)
                reason = "history_values" if pf is None or af is None else "issued"
            end = p["end"] if positive(p["length"]) else math.inf
            older_end = max(older_end, end)
        if reason != "issued":
            yield a, metadata | {"reason": reason}
            continue
        metadata.update(
            start=int(a["at"] * 1_000_000), issue=int(a["end"] * 1_000_000),
            features=pf[:7] + af[:7] + [pf[7], math.log(float(a["at"] - p["end"]))],
            cue=af[7], depth=af[2], repeat=af[0],
            fine=all(m["row"]["filtBool1"] == "TRUE" for m in (p, a)),
        )
        if b is None:
            reason = "no_successor"
        elif len(at_time[b["at"]]) > 1:
            reason = "target_start_tie"
        elif not 0 < b["at"] - a["end"] <= 600:
            reason = "target_gap"
        elif not positive(b["length"]) or b["row"]["buzztype"].strip() in {"NA", ""}:
            reason = "target_mark"
        else:
            outcome = val(b["row"]["odba_rms"])
            if not math.isfinite(outcome) or outcome < 0:
                reason = "target_effort"
            else:
                reason = "scored"
                metadata.update(target=math.log1p(outcome), lead=int((b["at"] - a["end"]) * 1_000_000))
        yield a, metadata | {"reason": reason}


def reconstruct(path):
    if sha256(path.read_bytes()).hexdigest() != "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5":
        raise ValueError("Unexpected archive")
    with zipfile.ZipFile(path) as archive:
        payload = archive.read("IsojunnoMiller_2018_btab.csv")
    if sha256(payload).hexdigest() != "23bf8dd42abd08d3535e000504d25b77a7b0f4cd8f226d878baa098356c44c57":
        raise ValueError("Unexpected table")
    tag_groups = {tag: group for group, tags in DEPLOYMENTS.items() for tag in tags}
    records = {tag: [] for tag in tag_groups}
    for row_id, row in enumerate(csv.DictReader(io.StringIO(payload.decode("utf-8-sig"))), 1):
        tag = row["ind"]
        if tag not in records:
            continue
        at, length = seconds(row["sfromtot"]), seconds(row["duration"])
        end = at + length if at is not None and length is not None else None
        records[tag].append(dict(id=row_id, at=at, length=length, end=end, row=row))
    result = {}
    for tag, tag_marks in records.items():
        for mark, metadata in replay_tag(tag_marks):
            result[mark["id"]] = metadata | {"tag": tag, "group": tag_groups[tag], "issued": "issue" in metadata}
    return result


def fit(train, test, columns, response):
    matrix = np.array([row["features"] + [row["cue"]] for row in train])[:, :columns]
    y = np.array([row[response] for row in train])
    sizes = {group: sum(row["group"] == group for row in train) for group in DEPLOYMENTS}
    n_groups = sum(n > 0 for n in sizes.values())
    weights = np.array([len(train) / (n_groups * sizes[row["group"]]) for row in train])
    means = (weights @ matrix) / len(train)
    sd = np.sqrt((weights @ ((matrix - means)**2)) / len(train))
    sd[np.ptp(matrix, axis=0) == 0] = 1
    normal = (matrix - means) / sd
    design = np.column_stack((np.ones(len(train)), normal))
    regularizer = np.column_stack((np.zeros(columns), np.eye(columns))) * math.sqrt(10)
    weighted = np.sqrt(weights)
    x = np.concatenate((design * weighted[:, None], regularizer))
    rhs = np.concatenate((y * weighted, np.zeros(columns)))
    coefs = np.linalg.lstsq(x, rhs, rcond=None)[0]
    trial = np.array([row["features"] + [row["cue"]] for row in test])[:, :columns]
    return coefs[0] + (trial - means) / sd @ coefs[1:], coefs[-1] / sd[-1]


def verify(path, case_path):
    expected = reconstruct(path)
    with case_path.open(encoding="utf-8", newline="") as source:
        stored = list(csv.DictReader(source))
    if len(stored) != len(expected) or {int(r["anchor"]) for r in stored} != set(expected):
        raise ValueError("Case coverage differs")
    actual = {int(row["anchor"]): row for row in stored}
    max_error = 0.0
    for anchor, checked in expected.items():
        row = actual[anchor]
        for field in ("tag", "group", "reason", "issued", "previous", "successor", "start", "issue", "fine", "lead"):
            value = checked.get(field)
            if str(value if value is not None else "") != row[field]:
                raise ValueError(f"Row {anchor}: {field} differs")
        for field in ("cue", "depth", "repeat", "target", "features"):
            if field in checked:
                observed = ast.literal_eval(row[field])
                max_error = max(max_error, float(np.max(np.abs(np.array(observed) - checked[field]))))
            elif row[field]:
                raise ValueError(f"Row {anchor}: unexpected {field}")
    scored = sorted(a for a in expected if expected[a]["reason"] == "scored")
    for group in sorted(DEPLOYMENTS):
        train = [expected[a] for a in scored if expected[a]["group"] != group]
        keys = [a for a in scored if expected[a]["group"] == group]
        test = [expected[a] for a in keys]
        history, _ = fit(train, test, 16, "target")
        peak, slope = fit(train, test, 17, "target")
        cue, _ = fit(train, test, 16, "cue")
        y = np.array([row["target"] for row in test])
        h, f = np.maximum(history, 0), np.maximum(peak, 0)
        delta = (h - y)**2 - (f - y)**2
        for a, h_i, f_i, raw, cue_fit, saving in zip(keys, h, f, peak, cue, delta):
            row = actual[a]
            fields = {"history": h_i, "peak": f_i, "raw_peak": raw,
                      "residual": expected[a]["cue"] - cue_fit, "loss_delta": saving}
            for field, value in fields.items():
                max_error = max(max_error, abs(float(row[field]) - value))
        print(f"{group} scored {len(keys)}; history MSE {np.mean((h-y)**2):.9f}; "
              f"peak MSE {np.mean((f-y)**2):.9f}; cue slope {slope:+.9f}")
    if not math.isfinite(max_error) or max_error > 1e-9:
        raise ValueError(f"Numerical disagreement: {max_error:g}")
    print(f"Verified {len(expected)} opportunities, {len(scored)} scored, max difference {max_error:.3g}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("cases", type=Path)
    args = parser.parse_args()
    verify(args.archive, args.cases)
