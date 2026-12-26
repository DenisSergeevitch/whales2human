"""Replay the preregistered depth landmark reconstruction and forecast."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
import json
import math
from pathlib import Path

import numpy as np


MANIFEST = "d261f8e68e5da7cdbdac05dbb1954bf3b6c7809cfb0085ccdbb1efb16068f17d"
HZ = 25
DROPS = (15, 10, 20)
KEY_FIELDS = ("deployment_id", "dive_id", "individual_id")


@dataclass
class Issue:
    key: str
    unit: str
    tag: str
    path: str
    now: float
    base: tuple
    cue: float
    previous: float | None
    terminal: bool


def checked(path, digest):
    with path.open("rb") as file:
        actual = sha256(file.read()).hexdigest()
    if actual != digest:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    return path


def table(path):
    with path.open(newline="", encoding="utf-8-sig") as file:
        yield from csv.DictReader(file)


def depth_departure_landmark(depth, drop):
    """Use only the positive-down trajectory, with block-end stamps."""
    if not len(depth):
        return None, "no_surface"
    deepest = int(np.argmax(depth))
    shallow = (depth[deepest + 1:] <= 15).astype(int)
    windows = np.flatnonzero(np.convolve(shallow, np.ones(10, int), "valid") == 10) if len(shallow) >= 10 else []
    if not len(windows):
        return None, "no_surface"
    surface = deepest + 1 + int(windows[0])
    candidates = np.arange(deepest, surface - 29)
    later = candidates + 30
    maxima = np.maximum.accumulate(depth[surface::-1])[::-1]
    keep = ((depth[candidates] >= 50) & (depth[candidates] - depth[later] >= drop)
            & (maxima[later] < depth[candidates] - 5))
    matches = candidates[keep]
    if not len(matches):
        return None, "no_onset"
    return int(matches[0]) + 1, "dated"


def first_trigger(clicks):
    """Find the first qualifying prefix without using an annotated ending."""
    times = sorted(clicks)
    if not times:
        return None, "invalid_clicks"
    if ([index for index, _ in times] != list(range(1, len(times) + 1))
            or any(not mark.is_finite() for _, mark in times) or times[0][1] != 0
            or any(left[1] >= right[1] for left, right in zip(times, times[1:]))):
        return None, "invalid_clicks"
    gaps = []
    for left, right in zip(times, times[1:]):
        gap = right[1] - left[1]
        gaps = gaps[-2:] + [gap] if 15 * gap <= 1 else []
        if len(gaps) == 3:
            return (right[1], math.log(1 / float(sorted(gaps)[1]))), "issue"
    return None, "no_trigger"


def collect(root):
    pins = {row["path"]: row["sha256"] for row in table(checked(root / "manifest.csv", MANIFEST))}

    def source(name):
        return checked(root / "dswp" / name, pins["data/dswp/" + name])

    index = list(table(source("trajectory_index.csv")))
    if len({row["trajectory_id"] for row in index}) != len(index):
        raise ValueError("Nonunique trajectory IDs")
    if len({tuple(row[k] for k in KEY_FIELDS[:2]) for row in index}) != len(index):
        raise ValueError("Nonunique deployment and dive in index")
    sources = {}
    depth_audit = Counter()
    onsets = {}
    for path in index:
        name = path["file"]
        local = source(name)
        key = path["trajectory_id"]
        if path["truncated"] == "True":
            depth_audit["truncated"] += 1
            continue
        if path["truncated"] != "False" or float(path["sampling_rate_hz"]) != HZ:
            raise ValueError(f"Unexpected coverage or rate for {key}")
        with np.load(local, allow_pickle=False) as archive:
            xyz = archive["xyz_m"]
            if xyz.shape != (int(path["n_samples"]), 3):
                raise ValueError(f"Unexpected dimensions for {key}")
            z = xyz[:, 2].astype(float)
        if not np.isfinite(z).all():
            depth_audit["nonfinite"] += 1
            continue
        blocks = np.median(z[:len(z) // HZ * HZ].reshape(-1, HZ), axis=1)
        results = {drop: depth_departure_landmark(blocks, drop) for drop in DROPS}
        depth_audit[results[15][1]] += 1
        sources[key] = (path, z)
        onsets[key] = {drop: result[0] for drop, result in results.items()}

    events = defaultdict(list)
    keys = set()
    for row in table(source("buzz_events.csv")):
        key = row["event_id"]
        if key in keys:
            raise ValueError(f"Duplicate event {key}")
        keys.add(key)
        dive = tuple(row[k] for k in KEY_FIELDS[:2])
        events[dive].append(row)
    clicks = defaultdict(list)
    for row in table(source("buzz_clicks.csv")):
        if row["event_id"] not in keys:
            raise ValueError("Click without event")
        clicks[row["event_id"]].append(
            (int(row["click_index"]), Decimal(row["click_time_from_buzz_start_s"]))
        )
    issues = []
    excluded = Counter()
    rejections = []
    for group in events.values():
        group.sort(key=lambda row: (Decimal(row["buzz_start_s"]), row["event_id"]))
        if len({row["buzz_start_s"] for row in group}) != len(group):
            raise ValueError("Buzz chronology tied in a dive")
        prior = None
        for count, row in enumerate(group, 1):
            key, tr = row["event_id"], row["trajectory_id"]
            start = Decimal(row["buzz_start_s"])
            history = start - Decimal(group[count - 2]["buzz_start_s"]) if count > 1 else 0
            trigger, reason = first_trigger(clicks[key])
            if trigger is None:
                rejections.append((key, reason))
                excluded[reason] += 1
                continue
            if tr not in sources:
                rejections.append((key, "unavailable_path"))
                excluded["unavailable_path"] += 1
                continue
            path, z = sources[tr]
            if any(path[k] != row[k] for k in KEY_FIELDS):
                raise ValueError(f"Path and event identity disagree for {key}")
            delta, pace = trigger
            issue = start + delta
            if issue > Decimal(row["buzz_end_s"]):
                raise ValueError(f"Trigger after listed end for {key}")
            start_index, j = int(start * HZ), int(issue * HZ)
            if start_index < 20 * HZ or j + 30 * HZ >= len(z):
                rejections.append((key, "short_window"))
                excluded["short_window"] += 1
                continue
            base = (z[j], (z[j] - z[j - 5 * HZ]) / 5, (z[j] - z[j - 20 * HZ]) / 20,
                    (z[start_index] - z[start_index - 20 * HZ]) / 20, float(start),
                    math.log(count), math.log1p(float(history)), float(count == 1), pace)
            cue = math.log(float(delta))
            previous = prior.cue if prior is not None and prior.now < float(issue) else None
            emitted = Issue(key, row["individual_id"], row["deployment_id"], tr,
                            float(issue), base, cue, previous, count == len(group))
            issues.append(emitted)
            prior = emitted
    return issues, onsets, depth_audit, excluded, rejections, len(index), len(events), len(keys)


def probability(z):
    return np.exp(-np.logaddexp(0, -z))


def fit(x, y, x_test):
    mean = x.mean(0)
    scale = x.std(0)
    scale[scale == 0] = 1
    train = np.column_stack((np.ones(len(x)), (x - mean) / scale))
    test = np.column_stack((np.ones(len(x_test)), (x_test - mean) / scale))
    penalty = np.eye(train.shape[1]) * .01
    penalty[0, 0] = 0
    beta = np.zeros(train.shape[1])

    def loss(b):
        linear = train @ b
        return np.mean(np.logaddexp(0, linear) - y * linear) + .5 * (b @ penalty @ b)

    for _ in range(100):
        p = probability(train @ beta)
        gradient = train.T @ (p - y) / len(y) + penalty @ beta
        if np.max(np.abs(gradient)) < 1e-9:
            return probability(test @ beta), float(beta[-1])
        hessian = (train.T * (p * (1 - p))) @ train / len(y) + penalty
        step = np.linalg.solve(hessian, gradient)
        before = loss(beta)
        while loss(beta - step) > before + 1e-15:
            step /= 2
        beta -= step
    raise RuntimeError("Logistic fit did not converge")


def evaluate(cases, target, cue="cue", report_rows=None):
    frame = {"n": len(cases), "positive": int(sum(target)), "losses": None}
    units = np.array([row.unit for row in cases])
    unit_ids = sorted(set(units))
    y = np.array(target, dtype=int)
    frame.update(units=len(unit_ids), positive_units=len(set(units[y == 1])),
                 deployments=len({row.tag for row in cases}), dives=len({row.path for row in cases}))
    if len(unit_ids) < 2 or any(len(set(y[units != key])) < 2 for key in unit_ids):
        return frame
    x = np.array([row.base + (getattr(row, cue),) for row in cases])
    pred = np.empty((len(y), 2))
    signs = []
    for unit in unit_ids:
        test = units == unit
        pred[test, 0], _ = fit(x[~test, :-1], y[~test], x[test, :-1])
        pred[test, 1], coefficient = fit(x[~test], y[~test], x[test])
        signs.append(coefficient > 0)
    errors = (pred - y[:, None]) ** 2
    changes = []
    frame["by_unit"] = {}
    groups = []
    for unit in unit_ids:
        selected = units == unit
        mse = errors[selected].mean(0)
        gain = float(mse[0] - mse[1])
        groups.append(mse)
        changes.append(gain)
        frame["by_unit"][unit] = [int(sum(selected)), int(sum(y[selected])), gain]
    base, acoustic = np.asarray(groups).mean(0)
    interval = np.quantile(np.random.default_rng(2660).choice(changes, (10_000, len(unit_ids))).mean(1),
                           [.025, .975])
    frame.update(losses=[float(base), float(acoustic)], gain=float(base - acoustic),
                 gain_relative=float((base - acoustic) / base), interval=interval.tolist(),
                 positive_coefficients=int(sum(signs)), misses=((pred >= .5) != y[:, None]).sum(0).tolist())
    if report_rows is not None:
        report_rows.extend({"event": row.key, "unit": row.unit, "target": int(value),
                            "baseline": float(prior), "augmented": float(added)}
                           for row, value, (prior, added) in zip(cases, y, pred)
                           if (prior >= .5) != value or (added >= .5) != value)
    return frame


def comparison(issues, onsets, drop, misses=None):
    joined = [(row, onsets[row.path][drop] - row.now) for row in issues
              if onsets[row.path][drop] is not None]
    at_risk = [(row, lead) for row, lead in joined if lead >= 1]
    terminal = [lead for row, lead in joined if row.terminal]
    ranked = defaultdict(list)
    for row, lead in at_risk:
        ranked[row.path].append(lead)
    closest = [sorted(leads)[:2] for leads in ranked.values()]
    ages = {
        str(rank + 1): {"n": len(group), "positive": sum(lead <= 30 for lead in group),
                        "median_s": float(np.median(group)) if group else None}
        for rank in (0, 1) for group in [[leads[rank] for leads in closest if len(leads) > rank]]
    }
    cases = [row for row, lead in at_risk]
    target = [lead <= 30 for row, lead in at_risk]
    primary = evaluate(cases, target, report_rows=misses)
    result = {"depth_dated_issues": len(joined), "dated_paths": sum(v[drop] is not None for v in onsets.values()),
              "latest_two_before_onset": ages, "boundary_issues": sum(0 < lead < 1 for _, lead in joined),
              "post_onset_issues": sum(lead <= 0 for _, lead in joined),
              "terminal": [len(terminal), sum(lead <= 0 for lead in terminal)], "primary": primary}
    if drop != 15:
        return result

    common = [(row, lead <= 30) for row, lead in at_risk if row.previous is not None]
    common_cases, common_y = [row for row, _ in common], [y for _, y in common]
    result["current_common"] = evaluate(common_cases, common_y)
    result["previous_common"] = evaluate(common_cases, common_y, "previous")
    all_cases = [row for row, _ in joined]
    result["all_issues"] = evaluate(all_cases, [0 < lead <= 30 for _, lead in joined])
    result["already_underway"] = evaluate(all_cases, [-30 <= lead <= 0 for _, lead in joined])
    if primary["losses"] is not None:
        dominant = min(primary["by_unit"], key=lambda u: (-primary["by_unit"][u][1], u))
        reduced = [(row, y) for row, y in zip(cases, target) if row.unit != dominant]
        result["omit_dominant"] = evaluate([row for row, _ in reduced], [y for _, y in reduced])
        result["dominant"] = dominant
    return result


def synthetic():
    profile = np.r_[np.full(30, 200.), 200 - 2 * np.arange(1, 101), np.zeros(15)]
    assert depth_departure_landmark(profile, 15) == (8, "dated")
    assert depth_departure_landmark(profile[:130], 15) == (None, "no_surface")
    assert first_trigger(list(enumerate(map(Decimal, ["0", ".08", ".14", ".20", ".26"]), 1)))[0][0] == Decimal(".26")
    assert first_trigger([(1, Decimal("0")), (3, Decimal(".03"))])[1] == "invalid_clicks"
    assert first_trigger([(1, Decimal("0")), (2, Decimal(".07"))])[1] == "no_trigger"
    print("Synthetic depth and exact click boundary checks passed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?")
    parser.add_argument("--synthetic", action="store_true")
    parser.add_argument("--misses", type=Path)
    args = parser.parse_args()
    if args.synthetic:
        synthetic()
        return
    if args.root is None:
        parser.error("provide the pinned release data directory")
    issues, onsets, audit, omitted, rejected, tracks, dives, events = collect(args.root)
    misses = []
    result = {"tracks": tracks, "dives": dives, "listed_events": events, "issues": len(issues),
              "depth_status": dict(audit), "event_coverage": dict(omitted)}
    result["comparisons"] = {drop: comparison(issues, onsets, drop, misses if drop == 15 else None)
                             for drop in DROPS}
    if args.misses:
        args.misses.write_text(json.dumps({"misses": misses, "rejected": rejected}, indent=2) + "\n",
                               encoding="utf-8")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
