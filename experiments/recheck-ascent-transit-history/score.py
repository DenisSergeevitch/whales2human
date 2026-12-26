"""Replay the T-3210 pressure-only forecast."""
import argparse
import ast
import csv
from hashlib import sha256
from io import StringIO
import json
from math import ceil
import os
from pathlib import Path
import subprocess

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.io import loadmat
from scipy.ndimage import median_filter

BASE = "b03d103cabc09ad190b9404eef9f31bd250adbb5"
COMPONENTS = {
    "A": ("sw14_106a", "sw15_061b", "sw16_115b"),
    "B": ("sw14_114b", "sw15_100b", "sw16_134a"),
    "C": ("sw14_119b", "sw15_097a"),
    "D": ("sw15_078a", "sw15_085a", "sw15_090b"),
    "E": ("sw16_103a",),
}
ROOT = Path(__file__).resolve().parents[2]


def pinned(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)


def inputs(directory):
    manifest = dict(line.split()[::-1] for line in
                    pinned("experiments/inputs.sha256").decode().splitlines()
                    if len(line.split()) == 2 and line.split()[1].startswith("S06/"))
    wear_bytes = pinned("experiments/behaviour-labels/deployments.csv")
    if sha256(wear_bytes).hexdigest() != "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee":
        raise ValueError("wear table digest mismatch")
    wear = {line["tag"]: (float(line["on_whale_s"]), float(line["off_whale_s"]))
            for line in csv.DictReader(StringIO(wear_bytes.decode()))}
    repair = {
        node.targets[0].id: ast.literal_eval(node.value)
        for node in ast.parse(pinned("tools/s06.py")).body
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id in {"FAULTS", "END"}
    }
    for component, tags in COMPONENTS.items():
        for tag in tags:
            suffix = "prh13.mat" if tag == "sw16_134a" else "prh10.mat"
            path = directory / (tag + suffix)
            with path.open("rb") as f:
                if sha256(f.read()).hexdigest() != manifest["S06/" + path.name]:
                    raise ValueError(f"pressure file digest mismatch: {path.name}")
                f.seek(0)
                data = loadmat(f, variable_names=("p", "fs"))
            rate = float(data["fs"].item())
            if rate != (12.5 if suffix == "prh13.mat" else 10):
                raise ValueError(f"unexpected sample rate: {path.name}")
            on, off = wear[tag]
            yield (tag, component, rate, np.asarray(data["p"], dtype=float).ravel(),
                   on, min(off, repair["END"][tag]), repair["FAULTS"].get(tag, ()))


def runs(mask):
    edges = np.flatnonzero(np.diff(np.r_[False, mask, False]))
    return zip(edges[::2], edges[1::2])


def first(mask):
    matches = np.flatnonzero(mask)
    return int(matches[0]) if len(matches) else None


def marker(depth, start, end, rate, offset):
    path = depth[start:end]
    deep = first(path >= 300)
    if deep is None:
        return None
    d100, d200 = first(path >= 100), first(path >= 200)
    rise = first(path[deep + 1:] <= 200)
    row = {"start": int(start + offset), "feature": None, "issue": None,
           "finish": None, "target": None, "descent": None, "d100": None, "d200": None}
    if d100 is None or d200 is None or d100 >= d200 or rise is None:
        return row
    issue = start + deep + 1 + rise
    ticks30, ticks60 = round(30 * rate), round(60 * rate)
    if issue - start < ticks60:
        return row
    row.update(issue=int(issue + offset), d100=int(start + d100 + offset),
               d200=int(start + d200 + offset), descent=(d200 - d100) / rate)
    row["feature"] = [
        (depth[issue - ticks30] - depth[issue]) * rate / ticks30,
        (depth[issue - ticks60] - depth[issue]) * rate / ticks60,
        (issue - start) / rate, float(max(depth[start:issue + 1])),
    ]
    horizon = ceil(300 * rate)
    # Outcome can continue beyond the smoothed shallow marker for this excursion.
    finish = first(depth[issue:min(issue + horizon + 1, len(depth))] <= 100)
    if finish is not None and finish / rate <= 300:
        row.update(finish=int(issue + finish + offset), target=finish / rate)
    elif issue + horizon < len(depth):
        row["target"] = 300.0
    return row


def panel(directory):
    rows = []
    for tag, component, rate, raw, on, off, faults in inputs(directory):
        clock = np.arange(len(raw)) / rate
        finite = np.isfinite(raw) & (raw >= -5) & (raw <= 2000) & (clock >= on) & (clock < off)
        for start, stop in faults:
            finite &= (clock < start - 1) | (clock > stop + 1)
        skipped_first = False
        for low, high in runs(finite):
            if high - low < 5:
                continue
            offset = low + 4
            depth = median_filter(raw[low:high], size=5, origin=2)[4:]
            shallow = [(start, end) for start, end in runs(depth <= 10) if end - start >= ceil(5 * rate)]
            previous = earlier = None
            for i, (_, start) in enumerate(shallow):
                end = shallow[i + 1][0] if i + 1 < len(shallow) else len(depth)
                row = marker(depth, start, end, rate, offset)
                if row is None:
                    continue
                row.update(tag=tag, date=tag[:-1], component=component, earlier=None,
                           features=None, status="no_issue", complete=i + 1 < len(shallow))
                if not skipped_first:
                    skipped_first = True
                    row["status"] = "first"
                    rows.append(row)
                    continue
                if row["issue"] is not None:
                    row["status"] = "no_history"
                    if previous is not None and previous["complete"] and previous["finish"] is not None:
                        row["features"] = row["feature"] + [previous["descent"], previous["target"],
                                                           row["descent"] - previous["descent"]]
                        row["status"] = "censored" if row["target"] is None else "scored"
                        if earlier is not None and earlier["complete"] and earlier["finish"] is not None:
                            row["earlier"] = previous["descent"] - earlier["descent"]
                rows.append(row)
                earlier, previous = previous, row
    return rows


def forecasts(rows, displaced=False):
    feature_column = [0, 1, 2, 3, 4, 5]
    features = np.asarray([row["features"] + ([row["earlier"]] if displaced else []) for row in rows])
    target = np.asarray([row["target"] for row in rows])
    labels = np.asarray([row["component"] for row in rows])
    components = sorted(set(labels))
    if len(components) < 2:
        return None, {}
    models = [feature_column, feature_column + [6]]
    if displaced:
        models.append(feature_column + [7])
    predicted = np.empty((len(rows), len(models)))
    slopes = {}
    for component in components:
        test = labels == component
        train = ~test
        for i, columns in enumerate(models):
            x = features[:, columns]
            mean, scale = x[train].mean(axis=0), x[train].std(axis=0)
            scale = np.where(scale > 0, scale, 1)
            design = (x[train] - mean) / scale
            intercept = target[train].mean()
            beta = np.linalg.solve(design.T @ design + np.eye(len(columns)),
                                   design.T @ (target[train] - intercept))
            predicted[test, i] = np.clip(intercept + (x[test] - mean) / scale @ beta, 0, 300)
            if i == 1:
                slopes[component] = float(beta[-1] / scale[-1])
    return predicted, slopes


def summarize(rows, predictions, slopes):
    if predictions is None:
        return None
    targets = np.asarray([row["target"] for row in rows])
    errors = np.abs(predictions - targets[:, None])
    dates = sorted({row["date"] for row in rows})
    by_date, components = {}, {}
    for date in dates:
        mask = np.asarray([row["date"] == date for row in rows])
        by_date[date] = {"n": int(sum(mask)), "mae": errors[mask].mean(axis=0).tolist()}
        components[date] = next(row["component"] for row in rows if row["date"] == date)
    by_component = {}
    for component in sorted(slopes):
        values = [entry["mae"] for d, entry in by_date.items() if components[d] == component]
        remaining = [entry["mae"] for d, entry in by_date.items() if components[d] != component]
        by_component[component] = {
            "n": sum(entry["n"] for d, entry in by_date.items() if components[d] == component),
            "mae": np.mean(values, axis=0).tolist(),
            "omitted_gain": float(np.mean([pair[0] - pair[1] for pair in remaining])),
        }
    return {"n": len(rows), "mae": np.mean([entry["mae"] for entry in by_date.values()], axis=0).tolist(),
            "by_date": by_date, "by_component": by_component, "slopes": slopes,
            "better_tied_worse": [int(sum(errors[:, 1] < errors[:, 0])),
                                 int(sum(errors[:, 1] == errors[:, 0])),
                                 int(sum(errors[:, 1] > errors[:, 0]))]}


def evaluate(rows):
    scored = [row for row in rows if row["status"] == "scored"]
    common = [row for row in scored if row["earlier"] is not None]
    primary, secondary = forecasts(scored), forecasts(common, displaced=True)
    return scored, common, primary, secondary


def report(rows, scored, common, primary, secondary):
    estimates = summarize(scored, *primary)
    sensitivity = summarize(common, *secondary)
    support = estimates and (len(scored) >= 30 and len(estimates["by_date"]) >= 6
                             and len(estimates["by_component"]) >= 4)
    meets_rule = support and (estimates["mae"][0] - estimates["mae"][1] >= 2
                              and min(estimates["slopes"].values()) > 0
                              and all(x["omitted_gain"] > 0 for x in estimates["by_component"].values()))
    counts = {status: sum(row["status"] == status for row in rows)
              for status in ("first", "no_issue", "no_history", "censored", "scored")}
    counts.update(candidates=len(rows), issued=counts["scored"] + counts["censored"],
                  clipped=sum(row["finish"] is None for row in scored))
    return {"coverage": counts, "primary": estimates, "displaced": sensitivity,
            "verdict": ("candidate" if meets_rule else "challenged") if support else "inconclusive"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s06_dir", type=Path)
    parser.add_argument("--cases", type=Path, help="write full event pointers privately")
    args = parser.parse_args()
    rows = panel(args.s06_dir)
    scored, common, primary, secondary = evaluate(rows)
    print(json.dumps(report(rows, scored, common, primary, secondary), indent=2))
    if args.cases:
        for selected, result, key in [(scored, primary, "primary"), (common, secondary, "displaced")]:
            if result[0] is not None:
                for row, predictions in zip(selected, result[0]):
                    row[key] = predictions.tolist()
        args.cases.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
