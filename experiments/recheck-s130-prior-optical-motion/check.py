"""Reconstruct S130 opportunities and predictions without importing the scorer."""
import argparse
import csv
import json
import os
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from math import isclose, log
from pathlib import Path
from statistics import mean, median

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np

EXPECTED = [
    "e51427a084b2c0930e39b2c320b3764e4335f4576076e2fa39f53de5222ff879",
    "172a78b81424c36d5fe80a64fce8cf5d62e20fcbfe656530a05462d8b9d62f9f",
    "d7c86ff2832a5c3777c3b135004bed99ab81ace0bc2335252e6291b98d7edf9d",
]
RECORDINGS = ((81356, (3, 3, 4), (4, 6, 5)), (85452, (8, 8, 9), (9, 11, 10)))
D = Decimal


def table(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(enumerate(csv.DictReader(stream), 2))


def parse(paths):
    for path, digest in zip(paths, EXPECTED):
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Incorrect input version: {path.name}")
    position_rows = defaultdict(list)
    for line, row in table(paths[2]):
        position_rows[(int(row["session_id"]), D(row["T_H0_clust"]))].append((line, row))
    tracks = {}
    for file_id, (session, *scenes) in enumerate(RECORDINGS):
        marks = table(paths[file_id])
        for scene, ali, daren in scenes:
            for role, track in (("Ali", ali), ("Daren", daren)):
                selected = []
                for line, record in marks:
                    if (int(record["session_id"]) != session or record["scene_id"] != f"scene{scene}"
                            or not record["track"] or D(record["track"]) != track):
                        continue
                    t = D(record["T_H0"])
                    optical = None
                    matches = position_rows[(session, t)]
                    if len(matches) == 1:
                        view_line, view = matches[0]
                        if (view["scene_id"] == record["scene_id"] and view["final_ID"] == role
                                and view["track"] and D(view["track"]) == track
                                and view["optical_subset"] == "1"):
                            try:
                                coordinate = D(view["ref_anat_x_fov"])
                            except InvalidOperation:
                                coordinate = D("NaN")
                            if (coordinate.is_finite() and abs(coordinate) <= 59
                                    and abs(D(view["T_H0_loc"]) - t) <= D(".001")):
                                optical = (view_line, coordinate)
                    selected.append((t, line, optical))
                selected.sort()
                if any(a[0] >= b[0] for a, b in zip(selected, selected[1:])):
                    raise ValueError("Duplicate or nonincreasing acoustic clock")
                tracks[file_id, scene, role] = selected
    return tracks


def reconstruct(tracks):
    cases = []
    for (file_id, scene, role), own in tracks.items():
        other = tracks[file_id, scene, "Daren" if role == "Ali" else "Ali"]
        for index, (t, source, _) in enumerate(own):
            case = {"id": (scene, role, source), "clock": (file_id, t), "prediction": {}}
            cases.append(case)
            if index < 3:
                continue
            intervals = [own[j][0] - own[j - 1][0] for j in range(index - 2, index + 1)]
            if any(p < D(".05") or p > D(".60") for p in intervals):
                continue
            own_log = [log(float(gap)) for gap in intervals]
            partner = [mark[0] for mark in other if mark[0] < t][-2:]
            partner_vector = [0, 0, 0]
            if len(partner) == 2:
                age, gap = t - partner[-1], partner[-1] - partner[0]
                if age <= D(".60") and D(".05") <= gap <= D(".60"):
                    partner_vector = [1, float(age), log(float(gap))]
            case["vector"] = own_log + partner_vector
            points = [(time, info) for time, _, info in own if info and D(".10") <= t - time <= D("1.35")]
            endpoint = max(((time, info) for time, info in points if t - time <= D(".60")), default=None)
            case["count"] = len(points)
            case["missing"] = "no_recent_optical" if endpoint is None else "no_earlier_optical"
            if endpoint:
                u, newer = endpoint
                start = max(((time, info) for time, info in points if D(".25") <= u - time <= D(".75")),
                            default=None)
                if start:
                    v, older = start
                    case["missing"] = None
                    case["sampling"] = [len(points), float(t - u), float(u - v)]
                    case["motion"] = log(float(1 + abs(newer[1] - older[1]) / (u - v)))
                    case["pair"] = [older[0], newer[0]]
            if index + 1 < len(own):
                future_time, future_row, _ = own[index + 1]
                case["next_line"] = future_row
                if future_time - t <= D(".60"):
                    case["end"] = file_id, future_time
                    case["y"] = log(float(future_time - t))
    return cases


def predict(train, current, features):
    data = np.array([features(case) for case in train], dtype=float)
    point = np.array(features(current), dtype=float)
    y = np.array([case["y"] for case in train], dtype=float)
    mean_x = data.mean(axis=0)
    std_x = np.sqrt(np.mean(np.square(data - mean_x), axis=0))
    active = data.max(axis=0) != data.min(axis=0)
    scaled = (data[:, active] - mean_x[active]) / std_x[active]
    point = (point[active] - mean_x[active]) / std_x[active]
    penalty = np.sqrt(.1 * len(train)) * np.eye(int(active.sum()))
    target = np.r_[y - y.mean(), np.zeros(int(active.sum()))]
    fitted = np.linalg.lstsq(np.r_[scaled, penalty], target, rcond=None)[0]
    slope = float(fitted[-1]) if active[-1] else 0.0
    return float(y.mean() + point @ fitted), slope


def forecasts(cases):
    wide = [case for case in cases if "vector" in case]
    narrow = [case for case in wide if "pair" in case]
    for case in wide:
        train = [previous for previous in wide if "y" in previous and previous["end"] < case["clock"]]
        if len(train) >= 12:
            acoustic, _ = predict(train, case, lambda row: row["vector"])
            selection, _ = predict(
                train, case, lambda row: row["vector"] + [row["count"], int("pair" in row)])
            case["prediction"]["wide"] = {"acoustic": acoustic, "selection": selection}
    for case in narrow:
        train = [previous for previous in narrow if "y" in previous and previous["end"] < case["clock"]]
        p = {"last": case["vector"][2], "median": median(case["vector"][:3])}
        if len(train) >= 12:
            acoustic, _ = predict(train, case, lambda row: row["vector"])
            selection, _ = predict(train, case, lambda row: row["vector"] + row["sampling"])
            motion, slope = predict(train, case, lambda row: row["vector"] + row["sampling"] + [row["motion"]])
            p.update(acoustic=acoustic, selection=selection, motion=motion, slope=slope)
        case["prediction"]["narrow"] = p


def compare(case, observed):
    def require(condition, label):
        if not condition:
            raise ValueError(f"Independent replay differs for {case['id']}: {label}")

    require(observed["acoustic_history"] == ("vector" in case), "acoustic history")
    if "vector" not in case:
        return
    require(case.get("pair") == observed.get("pair"), "optical pair")
    require(case["missing"] == observed["optical_missing"], "optical exclusion")
    require(case["count"] == observed["optical_count"], "optical count")
    require(case.get("next_line") == observed["target_line"], "next validated mark")
    y = case.get("y")
    actual = observed["outcome"]
    require((y is None and actual is None) or
            (y is not None and actual is not None and isclose(y, actual, abs_tol=1e-12)), "target gap")
    for name, options in (("wide", ("acoustic", "selection")),
                          ("narrow", ("acoustic", "selection", "motion", "slope", "last", "median"))):
        prediction = case["prediction"].get(name, {})
        observed_prediction = observed.get(name + "_prediction", {})
        for option in options:
            expected, actual = prediction.get(option), observed_prediction.get(option)
            require((expected is None and actual is None) or
                    (expected is not None and actual is not None
                     and isclose(expected, actual, rel_tol=1e-10, abs_tol=1e-10)), f"{name} {option}")


def report(cases):
    summary = {}
    for scope in ("wide", "narrow"):
        summary[scope] = {}
        for scene in (3, 4, 8, 9):
            scored = [case for case in cases if case["id"][0] == scene and "y" in case
                      and "selection" in case["prediction"].get(scope, {})]
            summary[scope][scene] = {
                "count": len(scored),
                "roles": {role: sum(case["id"][1] == role for case in scored) for role in ("Ali", "Daren")},
                "mae": {model: mean(abs(case["prediction"][scope][model] - case["y"]) for case in scored)
                        for model in scored[0]["prediction"][scope] if model != "slope"} if scored else {},
            }
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs=3, type=Path)
    parser.add_argument("--cases", type=Path, help="Read the private scorer output and compare every case.")
    args = parser.parse_args()
    cases = reconstruct(parse(args.inputs))
    forecasts(cases)
    if args.cases:
        expected = {(row["scene"], row["role"], row["line"]): row
                    for row in json.loads(args.cases.read_text(encoding="utf-8"))}
        if len(expected) != len(cases):
            raise ValueError("Case-count mismatch")
        for case in cases:
            compare(case, expected[case["id"]])
    print(json.dumps(report(cases), indent=2))
    print(f"Reconstructed {len(cases)} acoustic anchors" + (" and matched all cases." if args.cases else "."))


if __name__ == "__main__":
    main()
