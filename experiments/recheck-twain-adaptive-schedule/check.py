"""Rebuild risk sets, operator diagnostics and forecast scores independently."""

import argparse
import hashlib
import json
import math
import re
import runpy
from bisect import bisect_left, bisect_right
from collections import defaultdict
from pathlib import Path


def plain_columns(pdf, expected_digest):
    from pypdf import PdfReader

    if hashlib.sha256(pdf.read_bytes()).hexdigest() != expected_digest:
        raise ValueError("Unexpected input version")
    table = [page.extract_text().splitlines() for page in PdfReader(pdf).pages]

    def second(stamp):
        minutes, seconds = stamp.rsplit(":", 1)
        return int(minutes) * 60 + int(seconds)

    wall = [line.split() for page in table[:2] for line in page
            if re.fullmatch(r"11:\d\d(?::\d\d)?(?: [ET]\d+ [YN])?", line.strip())]
    elapsed = [second(line.split()[-1]) for page in table[2:] for line in page
               if re.fullmatch(r"(?:(?:B\d|Head Lunge)\s*)?\d+:\d\d", line.strip())]
    if len(wall) != 82 or len(elapsed) != 82:
        raise ValueError("Unpaired view of the original table")
    events = {}
    for line, hydrophone in zip(wall, elapsed, strict=True):
        if len(line) == 3:
            clock, label, _ = line
            stamp = second(clock[3:]) - 16 * 60 if clock.count(":") == 2 else hydrophone
            events[label] = stamp, hydrophone
    return events


def times(events, clock):
    origin = events["E1"][clock]
    end = events["E38"][clock] - origin
    broadcasts, calls = [], []
    outside = {"E": 0, "T": 0}
    for label, pair in events.items():
        elapsed = pair[clock] - origin
        if 0 <= elapsed <= end:
            (broadcasts if label.startswith("E") else calls).append(elapsed)
        else:
            outside[label[0]] += 1
    return tuple(sorted(set(broadcasts))), tuple(sorted(set(calls))), end, outside


def context(second, broadcasts, calls, recent_min=2):
    own_index = bisect_left(calls, second)
    e_index = bisect_left(broadcasts, second)
    current_e = broadcasts[e_index - 1] if e_index else None
    older_index = bisect_right(broadcasts, second - recent_min - 5)
    older = broadcasts[older_index - 1] if older_index else None
    if own_index < 2:
        return None
    if current_e is not None and second - current_e < recent_min:
        return None
    last_call = calls[own_index - 1]
    own_gap = last_call - calls[own_index - 2]
    is_exposed = current_e is not None and second - current_e <= recent_min + 4
    return own_gap, last_call, current_e, older, is_exposed


def block_forecasts(broadcasts, actual, start, end):
    return actual[:bisect_left(actual, start)] + broadcasts[bisect_left(broadcasts, start):bisect_left(broadcasts, end)]


def risk_recount(broadcasts, calls, end, actual=None, extra_exclusions=(), low=2, omit_block=None):
    bins = defaultdict(lambda: ([], []))
    call_set = set(calls)
    exclusions = set(extra_exclusions)
    scorable = 0
    for start in range(240, end + 1, 240):
        if start // 240 == omit_block:
            continue
        stop = min(start + 240, end + 1)
        schedule = broadcasts if actual is None else block_forecasts(broadcasts, actual, start, stop)
        for second in range(start, stop):
            if second in exclusions:
                continue
            item = context(second, schedule, calls, recent_min=low)
            if item is None:
                continue
            scorable += 1
            gap, last_call, preceding_e, older, exposed = item
            older_age = math.inf if older is None else second - older
            stratum = (start, bisect_left((3, 7, 15), second - last_call),
                       gap >= 12, bisect_left((15, 30), older_age))
            bins[stratum][int(exposed)].append((second in call_set, preceding_e, last_call))
    strata = [trials for trials in bins.values() if min(map(len, trials)) >= 2]
    n, y = [0, 0], [0, 0]
    expected = 0
    used_broadcasts, used_intervals, used_blocks = set(), set(), set()
    for stratum, (controls, exposed) in bins.items():
        n0, n1 = map(len, (controls, exposed))
        if min(n0, n1) < 2:
            continue
        y0, y1 = [sum(case[0] for case in group) for group in (controls, exposed)]
        n[0] += n0
        n[1] += n1
        y[0] += y0
        y[1] += y1
        expected += y0 * n1 / n0
        used_broadcasts.update(case[1] for case in exposed)
        used_intervals.update(case[2] for case in exposed)
        used_blocks.add(stratum[0])
    return {
        "seconds": n[::-1], "starts": y[::-1], "strata": len(strata),
        "broadcasts": len(used_broadcasts), "listener_intervals": len(used_intervals), "blocks": len(used_blocks),
        "scorable_seconds_before_matching": scorable,
        "contrast_pp": (y[1] - expected) * 100 / n[1] if n[1] else None,
        "supported": len(used_broadcasts) >= 12 and len(used_intervals) >= 8 and sum(y) >= 10
        and len(used_blocks) >= (1 if omit_block is not None else 2),
    }


def wide_design(broadcasts, calls, first, last):
    design, target = [], []
    call_set = set(calls)

    def transform(age):
        return math.log1p(min(120, age)) / math.log(121)

    for second in range(first, last):
        item = context(second, broadcasts, calls)
        if item is None:
            continue
        gap, last_call, _, older, exposed = item
        older_age = 120 if older is None else second - older
        count = bisect_right(broadcasts, second - 7) - bisect_left(broadcasts, second - 30)
        design.append((1, second / 1200, transform(second - last_call), 0,
                       transform(gap), 0, transform(older_age), int(older is None), count / 24, int(exposed)))
        target.append(second in call_set)
    return design, target


def solver(matrix, targets):
    import numpy as np

    coef = np.zeros(matrix.shape[1])
    penalty = np.diag([0] + [2] * (matrix.shape[1] - 1))

    def loss(vector):
        pred = matrix @ vector
        return np.sum(np.logaddexp(0, pred) - targets * pred) + np.sum(vector[1:] ** 2)

    for _ in range(100):
        pred = matrix @ coef
        prob = 1 / (1 + np.exp(-pred))
        grad = matrix.T @ (prob - targets) + penalty @ coef
        if np.max(np.abs(grad)) <= 1e-8:
            return coef
        hess = matrix.T @ (matrix * (prob * (1 - prob))[:, None]) + penalty
        step = np.linalg.solve(hess, grad)
        while loss(coef - step) > loss(coef) + 1e-12:
            step *= 0.5
        coef -= step
    raise ValueError("Independent Newton solver did not converge")


def wide_replay(broadcasts, calls, end, simulated_broadcasts):
    import numpy as np

    gains = np.zeros(1 + len(simulated_broadcasts))
    row_sizes = []
    for start in range(240, end + 1, 240):
        stop = min(start + 240, end + 1)
        x_train, y_train = wide_design(broadcasts, calls, 0, start)
        training = np.asarray(x_train)
        targets = np.asarray(y_train)
        base = solver(training[:, :-1], targets)
        recent = solver(training, targets)
        for index, scenario in enumerate([broadcasts, *simulated_broadcasts]):
            timeline = block_forecasts(scenario, broadcasts, start, stop)
            x_test, y_test = wide_design(timeline, calls, start, stop)
            design = np.asarray(x_test)
            test = np.asarray(y_test)
            if index == 0:
                row_sizes.append((len(test), int(sum(test))))
            p0 = np.clip(1 / (1 + np.exp(-design[:, :-1] @ base)), 1e-6, 1 - 1e-6)
            p1 = np.clip(1 / (1 + np.exp(-design @ recent)), 1e-6, 1 - 1e-6)
            gains[index] += sum(np.where(test, np.log(p1 / p0), np.log((1 - p1) / (1 - p0))))
    return gains, row_sizes


def check(pdf, case_file):
    score = runpy.run_path(str(Path(__file__).with_name("score.py")))
    import numpy as np

    events = plain_columns(pdf, score["DIGEST"])
    assert events == score["rows"](pdf), "Cue or response reconstruction disagrees"
    e, y, end, outside = times(events, 0)
    primary = risk_recount(e, y, end)
    actual, e_stream, y_stream, _ = score["event_bins"](events, 0)
    computed = score["calc"](events)
    for key, point in primary.items():
        other = computed["primary"][key]
        if key == 'contrast_pp':
            assert abs(point - other) < 1e-10, (key, point, other)
        else:
            assert point == other, (key, point, other)
    elapsed_e, elapsed_y, elapsed_end, _ = times(events, 1)
    alternatives = {
        "elapsed": risk_recount(elapsed_e, elapsed_y, elapsed_end),
        "age_3_to_7": risk_recount(e, y, end, low=3),
        "without_simultaneous_outcomes": risk_recount(e, y, end, extra_exclusions=set(e) & set(y)),
    }
    for label, outcome in alternatives.items():
        assert abs(computed["sensitivities"][label]["contrast_pp"] - outcome["contrast_pp"]) < 1e-10
        assert computed["sensitivities"][label]["seconds"] == outcome["seconds"]
    for index, omit in enumerate(computed["omissions"], 1):
        assert abs(omit["contrast_pp"] - risk_recount(e, y, end, omit_block=index)["contrast_pp"]) < 1e-10

    # Regenerate the registered schedules. The bin enumeration, support,
    # tail count and predictive optimization below use separate code.
    schedules, _ = score["simulated_playbacks"](actual, e_stream, y_stream)
    simulations = [tuple(map(int, np.flatnonzero(schedule))) for schedule in schedules]
    matches = [risk_recount(schedule, y, end, actual=e) for schedule in simulations]
    supported = [row["contrast_pp"] for row in matches if row["supported"]]
    upper = (1 + sum(point >= primary["contrast_pp"] for point in supported)) / (1 + len(supported))
    assert computed["supported_simulations"] == len(supported)
    assert abs(computed["primary_model_tail"] - upper) < 1e-12
    gain, per_block = wide_replay(e, y, end, simulations[:199])
    assert abs(gain[0] - computed["wide"]["gain"]) < 1e-5
    assert int(sum(gain[1:] < gain[0])) == computed["wide"]["sham_worse"]
    assert per_block == [(row["seconds"], row["starts"]) for row in computed["wide"]["blocks"]]
    if case_file:
        lines = case_file.read_text(encoding="utf-8").splitlines()
        seen = set()
        for row in lines[1:]:
            time, _, exposed, call = row.split("\t")
            second = int(time)
            assert second not in seen and 0 <= second <= end
            current = bisect_left(e, second)
            assert int(exposed) == int(current > 0 and second - e[current - 1] <= 6)
            assert int(call) == int(second in y)
            seen.add(second)
        correct_count = end + 1 - (primary["starts"][0] + primary["seconds"][1] - primary["starts"][1])
        assert len(seen) == correct_count, (len(seen), correct_count)
    return {
        "wall_clock_marks_outside_span": outside,
        "recounted_primary": primary, "supported_sham_schedules": len(supported), "upper_tail": upper,
        "wider_seconds_starts": per_block, "wider_gain": float(gain[0]), "wider_sham_worse": int(sum(gain[1:] < gain[0])),
        "private_case_file_checked": bool(case_file),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--misses", type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.pdf, args.misses), indent=2))
