"""Recount all forecast issues and losses with scalar joins on the source cells."""
from argparse import ArgumentParser
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
import json
from math import fsum, isfinite
from pathlib import Path

from scipy.io import loadmat

PINS = (
    ("sw17_196a_echo.mat", "echo", "e1791fb944c9d9a43f5f69e8ca1170c90b968d3aaaafaff5a23a40b6cbe2ebcf"),
    ("sw17_196a_data.mat", "whale", "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004"),
    ("sw17_196a_dive.mat", "diving", "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6"),
)


def load(directory):
    for filename, key, expected in PINS:
        path = directory / filename
        digest = sha256()
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(2**20), b""):
                digest.update(chunk)
            if digest.hexdigest() != expected:
                raise ValueError(f"Unexpected SHA-256 for {filename}")
            stream.seek(0)
            table = list(loadmat(stream, variable_names=[key])[key].flat)
        if len(table) != 27:
            raise ValueError(f"Incorrect table length for {filename}")
        yield table


def row_value(row, marks, regular):
    u, d = float(row[0]), float(row[1])
    if not (isfinite(u) and isfinite(d) and d > 0):
        return "invalid time or delay", None
    index = bisect_left(marks, u - 0.001)
    if bisect_right(marks, u + 0.001) != index + 1:
        return "nonunique or unmatched emission", None
    if index + 1 == len(marks):
        return "missing cleaned successor", None
    t = marks[index]
    if t not in regular:
        return "not regular", None
    a = u + d
    if not t + 0.001 < a < marks[index + 1] - 0.001:
        return "arrival outside click interval", None
    return "", (index + 1, t, a, d)


def first_problem(reasons):
    for candidate in ("invalid time or delay", "nonunique or unmatched emission",
                      "missing cleaned successor", "not regular", "arrival outside click interval"):
        if candidate in reasons:
            return candidate
    return ""


def issues(prey, marks, regular, left, right, counts):
    proposals = []
    if prey.dtype.kind != "O":
        is_placeholder = not prey.size or (prey.size == 1 and prey.item() != prey.item())
        counts["empty or scalar-NaN field" if is_placeholder else "malformed field"] += 1
        return proposals
    for cell_index, cell in enumerate(prey.flat, 1):
        counts["native cells"] += 1
        if not cell.size or (cell.size == 1 and cell.item() != cell.item()):
            counts["empty or scalar-NaN cell"] += 1
            continue
        if cell.ndim != 2 or cell.shape[1] != 3 or cell.dtype.kind not in "fiu":
            counts["malformed cell"] += 1
            continue
        if cell.shape[0] < 3:
            counts["short cell"] += 1
            continue
        statuses, rows = zip(*(row_value(row, marks, regular) for row in cell[:3]), strict=True)
        why = first_problem(statuses)
        if why:
            counts[f"history: {why}"] += 1
            continue
        indices, times, arrivals, delays = zip(*rows, strict=True)
        older_span, newer_span = times[1] - times[0], times[2] - times[1]
        if not (0.15 <= older_span <= 3 and 0.15 <= newer_span <= 3
                and arrivals[0] < arrivals[1] < arrivals[2]):
            counts["history: gap or arrival order"] += 1
            continue
        issue = arrivals[2]
        if not left <= times[0] <= issue + 3 <= right:
            counts["history: coverage"] += 1
            continue
        proposals.append((issue, times[0], cell_index, indices, times[2], delays,
                          older_span, newer_span))
    counts["eligible histories"] += len(proposals)
    accepted = []
    blocked_through = float("-inf")
    for proposal in sorted(proposals, key=lambda item: item[:3]):
        if proposal[1] <= blocked_through:
            counts["history: overlap"] += 1
            continue
        accepted.append(proposal)
        blocked_through = proposal[0] + 3
    counts["issued"] += len(accepted)
    return accepted


def detail(number, proposal, prey, marks, regular, sample_times, pressure, counts):
    cutoff, start, trace, indices, anchor_time, delays, old_span, new_span = proposal
    old_slope = (750 * delays[1] - 750 * delays[0]) / old_span
    new_slope = (750 * delays[2] - 750 * delays[1]) / new_span
    selected = pressure[bisect_left(sample_times, start):bisect_right(sample_times, cutoff)]
    case = {
        "dive": number, "trace": trace, "clean_history": list(indices),
        "issue_s": cutoff, "initial_range_m": 750 * delays[2],
        "slopes_m_s": [new_slope, old_slope, 0.0],
        "fourth_clean": None,
        "stable_pressure": (len(selected) > 1 and all(map(isfinite, selected))
                            and max(selected) - min(selected) <= 1),
    }
    cell = prey.flat[trace - 1]
    why, fourth = ("missing fourth row", None) if len(cell) < 4 else row_value(
        cell[3], marks, regular
    )
    if fourth:
        index, t, a, delay = fourth
        case["fourth_clean"] = index
        if t <= cutoff:
            why = "fourth emission by issue"
        elif a > cutoff + 3:
            why = "fourth return after horizon"
        else:
            why = "scored"
            observed = 750 * delay
            predicted = [750 * delays[2] + slope * (t - anchor_time)
                         for slope in (new_slope, old_slope, 0.0)]
            case.update(fourth_range_m=observed, forecasts_m=predicted,
                        errors_m=[abs(value - observed) for value in predicted])
    case["status"] = why
    counts[f"target: {why}"] += 1
    return case


def collect(directory):
    echo, whale, diving = load(directory)
    counts = Counter()
    failures = []
    rows = []
    for number, (echo_dive, whale_dive, dive) in enumerate(zip(echo, whale, diving, strict=True), 1):
        if (int(echo_dive["dive_no"].item()) != number
                or int(whale_dive["dive_no"].item()) != number
                or dive["name"].item() != "sw17_196a"):
            raise ValueError(f"Inconsistent dive identities at dive {number}")
        marks = [float(x) for x in echo_dive["CLclean"].flat if isfinite(x)]
        if (marks != [float(x) for x in whale_dive["CLclean"].flat if isfinite(x)]
                or any(x >= y for x, y in zip(marks, marks[1:]))):
            raise ValueError(f"Inconsistent cleaned clocks at dive {number}")
        begin = float(dive["dive_start"].item())
        end = float(dive["dive_end"].item())
        pressure = dive["depth_data"].ravel().tolist()
        if (dive["depth_fs"].item() != 25 or not (isfinite(begin) and isfinite(end))
                or begin >= end or not pressure
                or abs(len(pressure) - (end - begin) * 25) > 1.00001):
            counts["dive coverage rejected"] += 1
            failures.append(number)
            continue
        counts["dive coverage accepted"] += 1
        sample_times = [begin + index / 25 for index in range(len(pressure))]
        regular = frozenset(float(t) for t in whale_dive["CLreg"].flat)
        prey = echo_dive["prey"]
        for proposal in issues(prey, marks, regular, begin, min(end, sample_times[-1]), counts):
            rows.append(detail(number, proposal, prey, marks, regular, sample_times, pressure, counts))
    return counts, failures, rows


def column_means(rows):
    return [fsum(column) / len(column) for column in zip(*rows)]


def stats(cases):
    by_dive = defaultdict(list)
    rows = []
    for case in cases:
        if case["status"] == "scored":
            losses = case["errors_m"]
            by_dive[case["dive"]].append(losses)
            rows.append(losses)
    if not rows:
        return {"windows": 0, "dives": 0}
    means = {dive: column_means(losses) for dive, losses in by_dive.items()}
    recent, stale, previous = column_means(list(means.values()))
    deletions = []
    for exclude in means if len(means) > 1 else ():
        new, old, flat = column_means([m for dive, m in means.items() if dive != exclude])
        deletions.append([exclude, old - new, flat - new])
    return {
        "windows": len(rows), "dives": len(by_dive),
        "equal_dive_mae_m": [recent, stale, previous],
        "pooled_mae_m": column_means(rows),
        "gain_m": [stale - recent, previous - recent],
        "recent_worse": [sum(row[0] > row[i] for row in rows) for i in (1, 2)],
        "recent_better": [sum(row[0] < row[i] for row in rows) for i in (1, 2)],
        "leave_one_dive_gain_m": deletions,
        "deletion_range_m": [[reducer(row[i] for row in deletions) for i in (1, 2)]
                             for reducer in (min, max)] if deletions else None,
        "by_dive": {dive: [len(by_dive[dive]), *mean] for dive, mean in means.items()},
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("--cases", type=Path, help="write case and miss list privately")
    args = parser.parse_args()
    counts, failures, cases = collect(args.input_dir)
    primary = stats(cases)
    stable = stats([case for case in cases if case["stable_pressure"]])
    verdict = "unresolved coverage"
    if primary["windows"] >= 40 and primary["dives"] >= 8:
        verdict = "meets gate" if (
            all(gain >= 0.5 for gain in primary["gain_m"])
            and all(value > 0 for value in primary["deletion_range_m"][0])
        ) else "gain gate failed"
    if args.cases:
        args.cases.write_text(json.dumps(cases, indent=2, allow_nan=False) + "\n",
                              encoding="utf-8")
    print(json.dumps({
        "counts": dict(counts), "coverage_rejected_dives": failures, "primary": primary,
        "stable_pressure": stable, "verdict": verdict,
    }, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
