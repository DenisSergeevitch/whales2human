"""Frozen T-2251 coda projection audit. All event locators stay in the optional private report."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import file_digest
import io
import json
import math
import os
from pathlib import Path
import random
import subprocess

for var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[var] = "1"

import numpy as np
from scipy.io import loadmat

BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"
ROOT = Path(__file__).resolve().parents[2]
TAGS = {
    "sw106a": ("2014-04-16", "sw14_106aprh10.mat"),
    "sw114b": ("2014-04-24", "sw14_114bprh10.mat"),
    "sw119b": ("2014-04-29", "sw14_119bprh10.mat"),
    "sw061b": ("2015-03-02", "sw15_061bprh10.mat"),
    "sw078a": ("2015-03-19", "sw15_078aprh10.mat"),
    "sw085a": ("2015-03-26", "sw15_085aprh10.mat"),
    "sw090b": ("2015-03-31", "sw15_090bprh10.mat"),
    "sw097a": ("2015-04-07", "sw15_097aprh10.mat"),
    "sw100b": ("2015-04-10", "sw15_100bprh10.mat"),
    "sw103a": ("2016-04-12", "sw16_103aprh10.mat"),
    "sw134a": ("2016-05-13", "sw16_134aprh13.mat"),
}
EXCLUDED_TYPES = {"", "unknown", "na", "nan", "unclassified"}
ROWS = ("post", "pre", "post-pre")
COLS = ("total", "pitch", "roll")
MIN_EFFECT = 0.012


def read_pinned(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT).decode("utf-8-sig")


def source_csv(path):
    return csv.DictReader(io.StringIO(read_pinned(path)))


def verify_inputs(directory):
    lines = read_pinned("experiments/same-call/inputs.sha256").splitlines()
    expected = {Path(path).name: digest for digest, path in (line.split() for line in lines)}
    aliases = {"retag.csv": "dswp-2014-2016-retagged-maor-2025.csv"}
    for _, filename in TAGS.values():
        aliases[filename] = filename
    for filename, key in aliases.items():
        with (directory / filename).open("rb") as stream:
            actual = file_digest(stream, "sha256").hexdigest()
        if actual != expected[key]:
            raise ValueError(f"checksum mismatch: {filename}")


def number(value):
    try:
        return float(value)
    except (ValueError, TypeError):
        return math.nan


def whole(value):
    n = number(value)
    return int(n) if n.is_integer() else -1


@dataclass(frozen=True)
class Mark:
    line: int
    start: float
    end: float
    group: tuple[int, int]
    target: bool
    eligibility: str


def read_marks(path):
    tags = defaultdict(list)
    skipped_clock = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            tag = row["Tag"]
            if tag not in TAGS:
                continue
            start = number(row["TsTo"])
            kind = row["guy_coda_type"].strip()
            target = kind == "1+1+3"
            if not math.isfinite(start) or start < 0:
                skipped_clock[tag, target] += 1
                continue
            count = whole(row["nClicks"])
            intervals = [number(row[f"ICI{i}"]) for i in range(1, count)] if 2 <= count <= 41 else []
            valid = bool(intervals) and all(math.isfinite(x) and x > 0 for x in intervals)
            duration = sum(intervals) if valid else number(row["Duration"])
            duration = duration if math.isfinite(duration) and duration > 0 else 0
            role, bout = whole(row["Whale"]), whole(row["Bout"])
            eligibility = "eligible"
            if count != 5 or kind.casefold() in EXCLUDED_TYPES or not valid:
                eligibility = "clicks_or_type"
            elif number(row["Focal"]) != 0 or role < 2 or bout < 0:
                eligibility = "role_or_bout"
            tags[tag].append(Mark(line, start, start + duration, (bout, role), target, eligibility))
    return tags, skipped_clock


def decompose(lower, upper):
    p0, r0 = lower.T
    p1, r1 = upper.T
    return np.array([
        np.mean(p1 * r1 - p0 * r0),
        np.mean((p1 - p0) * (r1 + r0) / 2),
        np.mean((r1 - r0) * (p1 + p0) / 2),
    ])


def window_indices(fs, start, end):
    size = math.floor(5 * fs)
    q = math.ceil((start - .2) * fs)
    r = math.ceil((end + .2) * fs)
    b = q - size
    a = b - (r - b)
    return a, b, r, size


def movement(angles, fs, start, end, attached):
    a, b, r, size = window_indices(fs, start, end)
    stop = r + size
    if a < 0 or a / fs < attached[0]:
        return "early", None
    if stop > len(angles) or (stop - 1) / fs >= attached[1]:
        return "late", None
    if not np.isfinite(angles[a:stop]).all():
        if not np.isfinite(angles[a:r]).all():
            return "nonfinite_before", None
        return "nonfinite_after", None
    before, near, after = (np.cos(angles[i:i + size]) for i in (a, b, r))
    pre, post = decompose(before, near), decompose(near, after)
    return "eligible", np.array([post, pre, post - pre])


def metadata():
    attached = {
        r["tag"]: (float(r["on_whale_s"]), float(r["off_whale_s"]))
        for r in source_csv("experiments/behaviour-labels/deployments.csv")
    }
    corners = defaultdict(set)
    for row in source_csv("experiments/nose-axis/corners.csv"):
        corners[row["tag"]].add(tuple(float(row[k]) for k in ("pitch", "roll", "heading")))
    return attached, corners


def record(directory, filename):
    raw = loadmat(directory / filename, squeeze_me=True, variable_names=["fs", "pitch", "roll"])
    fs = float(raw["fs"])
    p = np.asarray(raw["pitch"], dtype=float)
    r = np.asarray(raw["roll"], dtype=float)
    if fs not in (10, 12.5) or p.ndim != 1 or r.ndim != 1 or p.shape != r.shape:
        raise ValueError(f"unexpected sample rate or angle shape: {filename}")
    return fs, np.column_stack([p, r])


def audit(directory):
    verify_inputs(directory)
    marked, bad_clock = read_marks(directory / "retag.csv")
    attached, corners = metadata()
    dates, rows, cells = {}, [], []
    for tag, (date, filename) in TAGS.items():
        name = filename.split("prh")[0]
        status = "stable"
        if tag in {"sw114b", "sw119b"}:
            status = "mirrored"
        elif len(corners[name]) != 1:
            status = "varying" if corners[name] else "unknown"
        counts = Counter({("bad_clock", c): bad_clock[tag, c] for c in (False, True)})
        groups = defaultdict(lambda: [[], []])
        fs, angles = record(directory, filename)
        marks = marked[tag]
        for mark in marks:
            reason = mark.eligibility
            value = None
            if reason == "eligible":
                overlaps = any(
                    other.line != mark.line and other.start <= mark.end + .01
                    and other.end >= mark.start - .01 for other in marks
                )
                if overlaps:
                    reason = "overlap"
                else:
                    reason, value = movement(angles, fs, mark.start, mark.end, attached[name])
            if reason == "eligible":
                groups[mark.group][mark.target].append((mark.line, value))
            else:
                counts[reason, mark.target] += 1
                rows.append({"line": mark.line, "reason": reason})
        weight_sum = 0
        contrasts = np.zeros((3, 3))
        weights = Counter()
        for group, (controls, targets) in sorted(groups.items()):
            weight = min(len(controls), len(targets))
            cells.append({"date": date, "bout_role": group, "control": len(controls),
                          "target": len(targets), "weight": weight})
            if weight == 0:
                for label, observations in ((False, controls), (True, targets)):
                    counts["unsupported", label] += len(observations)
                    rows.extend({"line": line, "reason": "unsupported"} for line, _ in observations)
                continue
            target_mean = np.mean([v for _, v in targets], axis=0)
            control_mean = np.mean([v for _, v in controls], axis=0)
            contrasts += weight * (target_mean - control_mean)
            weight_sum += weight
            weights[weight] += 1
            for line, value in targets:
                counts["scored", True] += 1
                miss = bool(value[2, 2] <= 0)
                counts["target_without_roll_excess", True] += miss
                rows.append({"line": line, "reason": "scored", "miss": miss})
            for line, value in controls:
                counts["scored", False] += 1
                miss = bool(value[2, 2] > target_mean[2, 2])
                counts["control_above_target", False] += miss
                rows.append({"line": line, "reason": "scored", "miss": miss})
        dates[date] = {
            "frame": status, "weights": dict(sorted(weights.items())), "sum_weight": weight_sum,
            "counts": {f"{reason}/{int(label)}": count for (reason, label), count in sorted(counts.items())},
            "contrast": (contrasts / weight_sum).tolist() if weight_sum else None,
        }
    return dates, rows, cells


def panel(dates, stable=False):
    chosen = {d: dates[d]["contrast"] for d in sorted(dates)
              if dates[d]["contrast"] is not None and (not stable or dates[d]["frame"] == "stable")}
    if not chosen:
        return {"n_dates": 0, "days": []}
    vectors = np.array(list(chosen.values()))
    n = len(chosen)
    rng = random.Random(2251)
    samples = np.array([rng.choices(range(n), k=n) for _ in range(9999)])
    boot = vectors[samples].mean(axis=1)
    mean = vectors.mean(axis=0)
    lower, upper = np.percentile(boot, [2.5, 97.5], axis=0)
    leave_out = {d: ((vectors.sum(axis=0) - vectors[i]) / (n - 1)).tolist()
                 for i, d in enumerate(chosen)} if n > 1 else {}
    return {
        "n_dates": n, "days": list(chosen), "counts": {
            str(i): sum(dates[d]["counts"].get(f"scored/{i}", 0) for d in chosen) for i in (0, 1)
        },
        "mean": mean.tolist(), "lower": lower.tolist(), "upper": upper.tolist(),
        "omit": leave_out,
    }


def decide(full, stable):
    labels = []

    def positive(panel, row, col, threshold):
        return (panel["n_dates"] >= 4 and panel["mean"][row][col] >= threshold
                and panel["lower"][row][col] > 0
                and all(v[row][col] > 0 for v in panel["omit"].values()))

    def stable_positive(row, col):
        return (stable["n_dates"] >= 4 and stable["mean"][row][col] > 0
                and all(v[row][col] > 0 for v in stable["omit"].values()))

    def small(row, col):
        return (full["n_dates"] >= 4 and -MIN_EFFECT < full["lower"][row][col]
                and full["upper"][row][col] < MIN_EFFECT)

    if positive(full, 0, 0, MIN_EFFECT):
        if (positive(full, 2, 2, MIN_EFFECT) and small(1, 2)
                and full["mean"][2][2] >= full["mean"][0][0] / 2
                and stable_positive(0, 0) and stable_positive(2, 2)):
            labels.append("roll-compatible")
        if positive(full, 2, 1, MIN_EFFECT) and small(2, 2):
            labels.append("pitch-compatible")
    if positive(full, 1, 2, MIN_EFFECT) and small(2, 2):
        labels.append("prior-roll-compatible")
    return labels or ["unresolved"]


def self_test():
    p = np.array([[.5, .8]])
    assert np.allclose(decompose(p, p), [0, 0, 0])
    assert np.allclose(decompose(p, np.array([[.75, .8]])), [.2, .2, 0])
    assert np.allclose(decompose(p, np.array([[.5, .6]])), [-.1, 0, -.1])
    d = decompose(p, np.array([[.75, .6]]))
    assert math.isclose(d[0], d[1] + d[2], abs_tol=1e-14)
    for fs in (10, 12.5):
        a, b, r, n = window_indices(fs, 20, 21)
        assert b - a == r - b and n == int(fs * 5)
        angles = np.column_stack([np.arccos(.9 - .0001 * np.arange(400)), np.zeros(400)])
        assert np.allclose(movement(angles, fs, 20, 21, (0, 40))[1][2], 0, atol=1e-14)
        assert movement(angles, fs, 0, 1, (0, 40))[0] == "early"
        assert movement(angles, fs, 20, 21, (0, (r + n - 1) / fs))[0] == "late"
    print("SELF_TEST PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--inputs", type=Path)
    parser.add_argument("--private-report", type=Path)
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if args.inputs is None:
        parser.error("--inputs is required for scoring")
    dates, rows, cells = audit(args.inputs)
    full, stable = panel(dates), panel(dates, stable=True)
    report = {"window_order": ROWS, "term_order": COLS, "dates": dates, "full": full, "stable": stable,
              "verdict": decide(full, stable)}
    if args.private_report:
        destination = args.private_report.resolve()
        if ROOT == destination or ROOT in destination.parents:
            parser.error("--private-report must be outside the checkout")
        destination.write_text(json.dumps({**report, "rows": rows, "strata": cells}, indent=2) + "\n",
                               encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
