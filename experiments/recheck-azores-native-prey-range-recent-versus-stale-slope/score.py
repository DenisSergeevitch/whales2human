"""Score the preplanned, label-conditional forecast of the fourth echo range."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
from scipy.io import loadmat

TAG = "sw17_196a"
FILES = (
    ("data", "whale", "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"),
    ("dive", "diving", "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6"),
    ("echo", "echo", "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf"),
)
MARGIN = 0.001
HORIZON = 3


def read_inputs(directory):
    inputs = []
    for suffix, name, digest in FILES:
        path = directory / f"{TAG}_{suffix}.mat"
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected SHA-256 for {path.name}")
        contents = loadmat(path, variable_names=[name])[name].ravel()
        if contents.size != 27:
            raise ValueError(f"Expected 27 records in {path.name}")
        inputs.append(contents)
    return zip(*inputs, strict=True)


def finite_clock(record):
    values = record["CLclean"].ravel()
    return values[np.isfinite(values)]


def joins(rows, clock, regular):
    emission, delay = rows[:, :2].T
    if not (np.isfinite(emission).all() and np.isfinite(delay).all() and (delay > 0).all()):
        return "invalid time or delay", None
    first = np.searchsorted(clock, emission - MARGIN, side="left")
    stop = np.searchsorted(clock, emission + MARGIN, side="right")
    if np.any(stop - first != 1):
        return "nonunique or unmatched emission", None
    if np.any(first + 1 >= clock.size):
        return "missing cleaned successor", None
    credited = clock[first]
    if not all(time in regular for time in credited):
        return "not regular", None
    arrival = emission + delay
    if np.any(arrival <= credited + MARGIN) or np.any(arrival >= clock[first + 1] - MARGIN):
        return "arrival outside click interval", None
    return None, (first, credited, arrival, 750 * delay)


def select_issues(cells, clock, regular, coverage, counts):
    candidates = []
    if cells.dtype.kind != "O":
        counts["empty or scalar-NaN field" if (
            not cells.size or (cells.size == 1 and np.isnan(cells.item()))
        ) else "malformed field"] += 1
        return candidates
    for index, cell in enumerate(cells.ravel(), 1):
        counts["native cells"] += 1
        if not cell.size or (cell.size == 1 and np.isnan(cell.item())):
            counts["empty or scalar-NaN cell"] += 1
            continue
        if cell.ndim != 2 or cell.shape[1] != 3 or cell.dtype.kind not in "fiu":
            counts["malformed cell"] += 1
            continue
        if len(cell) < 3:
            counts["short cell"] += 1
            continue
        why, history = joins(cell[:3], clock, regular)
        if why:
            counts[f"history: {why}"] += 1
            continue
        indices, times, arrivals, ranges = history
        gaps = np.diff(times)
        if np.any(gaps < 0.15) or np.any(gaps > HORIZON) or np.any(np.diff(arrivals) <= 0):
            counts["history: gap or arrival order"] += 1
            continue
        start, issue = float(times[0]), float(arrivals[-1])
        if not coverage[0] <= start <= issue + HORIZON <= coverage[1]:
            counts["history: coverage"] += 1
            continue
        old, recent = np.diff(ranges) / gaps
        candidates.append((issue, start, index, indices.tolist(), float(ranges[-1]),
                           float(recent), float(old)))
    counts["eligible histories"] += len(candidates)
    issues = []
    frontier = -np.inf
    for issue in sorted(candidates):
        decision, start = issue[:2]
        if start <= frontier:
            counts["history: overlap"] += 1
        else:
            issues.append(issue)
            frontier = decision + HORIZON
    counts["issued"] += len(issues)
    return issues


def outcome(row, issue, clock, regular):
    if row.shape[0] == 0:
        return "missing fourth row", None, None, None
    why, joined = joins(row, clock, regular)
    if why:
        return why, None, None, None
    indices, times, arrivals, ranges = joined
    index = int(indices[0]) + 1
    if times[0] <= issue:
        return "fourth emission by issue", index, None, None
    if arrivals[0] > issue + HORIZON:
        return "fourth return after horizon", index, None, None
    return "scored", index, float(times[0]), float(ranges[0])


def stable_pressure(depth, sample_times, start, issue):
    left = np.searchsorted(sample_times, start, side="left")
    right = np.searchsorted(sample_times, issue, side="right")
    values = depth[left:right]
    return bool(len(values) >= 2 and np.isfinite(values).all() and np.ptp(values) <= 1)


def collect(directory):
    counts = Counter()
    cases = []
    failures = []
    for number, (whale, dive, echo) in enumerate(read_inputs(directory), 1):
        if (whale["dive_no"].item() != number or echo["dive_no"].item() != number
                or dive["name"].item() != TAG):
            raise ValueError(f"Unexpected dive identities at {number}")
        clock = finite_clock(whale)
        if not np.array_equal(clock, finite_clock(echo)) or np.any(np.diff(clock) <= 0):
            raise ValueError(f"Inconsistent cleaned clocks at dive {number}")
        start, end = (float(dive[field].item()) for field in ("dive_start", "dive_end"))
        depth = dive["depth_data"].ravel()
        if (not np.isfinite([start, end]).all() or end <= start
                or dive["depth_fs"].item() != 25 or not depth.size
                or abs(depth.size - 25 * (end - start)) > 1.00001):
            counts["dive coverage rejected"] += 1
            failures.append(number)
            continue
        counts["dive coverage accepted"] += 1
        sample_times = start + np.arange(depth.size) / 25
        window = (start, min(end, float(sample_times[-1])))
        regular = set(whale["CLreg"].ravel())
        cells = echo["prey"]
        issued = select_issues(cells, clock, regular, window, counts)
        if cells.dtype.kind == "O":
            prefix_cells = [cell[:3] if cell.ndim else cell for cell in cells.ravel()]
            prefixes = np.empty(len(prefix_cells), dtype=object)
            prefixes[:] = prefix_cells
        else:
            prefixes = cells.copy()
        if issued != select_issues(prefixes, clock, regular, window, Counter()):
            raise AssertionError(f"Removing later rows changed the forecasts in dive {number}")
        for issue, first, trace, history, initial_range, recent, stale in issued:
            cell = cells.ravel()[trace - 1]
            why, counterpart, emission, target = outcome(cell[3:4], issue, clock, regular)
            counts[f"target: {why}"] += 1
            stable = stable_pressure(depth, sample_times, first, issue)
            case = {
                "dive": number, "trace": trace, "clean_history": [i + 1 for i in history],
                "issue_s": issue, "initial_range_m": initial_range,
                "slopes_m_s": [recent, stale, 0.0], "status": why,
                "fourth_clean": counterpart, "stable_pressure": stable,
            }
            if target is not None:
                forecasts = [initial_range + rate * (emission - clock[history[-1]])
                             for rate in (recent, stale, 0)]
                case.update(fourth_range_m=target, forecasts_m=forecasts,
                            errors_m=[abs(estimate - target) for estimate in forecasts])
            cases.append(case)
    return counts, failures, cases


def summary(cases):
    dives = defaultdict(list)
    for case in cases:
        if "errors_m" in case:
            dives[case["dive"]].append(case["errors_m"])
    arrays = {dive: np.asarray(rows) for dive, rows in sorted(dives.items())}
    if not arrays:
        return {"windows": 0, "dives": 0}
    means = np.stack([np.mean(rows, axis=0) for rows in arrays.values()])
    totals = np.mean(means, axis=0)
    pooled = np.concatenate(list(arrays.values()))
    deletions = [
        np.mean(np.delete(means, omit, axis=0), axis=0)
        for omit in range(len(means))
    ] if len(means) > 1 else []
    changes = np.array([row[1:] - row[0] for row in deletions])
    return {
        "windows": len(pooled), "dives": len(arrays),
        "equal_dive_mae_m": totals.tolist(),
        "pooled_mae_m": pooled.mean(axis=0).tolist(),
        "gain_m": (totals[1:] - totals[0]).tolist(),
        "recent_worse": (pooled[:, :1] > pooled[:, 1:]).sum(axis=0).tolist(),
        "recent_better": (pooled[:, :1] < pooled[:, 1:]).sum(axis=0).tolist(),
        "leave_one_dive_gain_m": [
            [int(dive), *delta.tolist()] for dive, delta in zip(arrays, changes)
        ],
        "deletion_range_m": [changes.min(axis=0).tolist(), changes.max(axis=0).tolist()]
        if len(deletions) else None,
        "by_dive": {dive: [len(rows), *mean.tolist()]
                    for (dive, rows), mean in zip(arrays.items(), means, strict=True)},
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("--cases", type=Path, help="write case and miss list privately")
    args = parser.parse_args()
    counts, failures, cases = collect(args.input_dir)
    report = summary(cases)
    verdict = "unresolved coverage"
    if report["windows"] >= 40 and report["dives"] >= 8:
        verdict = "meets gate" if (
            min(report["gain_m"]) >= 0.5 and min(report["deletion_range_m"][0]) > 0
        ) else "gain gate failed"
    if args.cases:
        args.cases.write_text(json.dumps(cases, indent=2, allow_nan=False) + "\n",
                              encoding="utf-8")
    print(json.dumps({
        "counts": dict(counts), "coverage_rejected_dives": failures,
        "primary": report,
        "stable_pressure": summary([case for case in cases if case["stable_pressure"]]),
        "verdict": verdict,
    }, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
