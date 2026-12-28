"""Independently reconstruct minute histories and solve the registered forecasts."""
import argparse
from bisect import bisect_right
from collections import defaultdict
import json
from math import isfinite
from pathlib import Path
import runpy

support = runpy.run_path(str(Path(__file__).with_name("input_support.py")))
np = support["np"]
PAIRS = support["PAIRS"]
MINUTE = 60000


class Ledger:
    def __init__(self, rows):
        self.by_index = tuple(zip(rows.time, rows.row, rows.depth, rows.strokes, rows.buzz, rows.mask))
        self.clocks = [r[0] for r in self.by_index]
        self.by_clock = {r[0]: j for j, r in enumerate(self.by_index)}

    def window(self, end, length):
        begin = end - length
        if begin < 0 or end >= len(self.by_index):
            return None
        block = self.by_index[begin:end + 1]
        if any(abs(b[0] - a[0] - MINUTE) > 1 for a, b in zip(block, block[1:])):
            return None
        return block

    def prior(self, end, length):
        rows = self.window(end, length)
        if rows is None or not isfinite(rows[-1][2]):
            return None
        if any(not mask or not isfinite(depth) or not isfinite(strokes) or strokes < 0 or buzz not in (0, 1)
               for _, _, depth, strokes, buzz, mask in rows[:-1]):
            return None
        return rows

    def observed(self, start):
        rows = self.window(start + 2, 2)
        if rows and all(mask and isfinite(strokes) and strokes >= 0 for _, _, _, strokes, _, mask in rows[:-1]):
            return (rows[0][3] + rows[1][3]) / 2
        return None

    def features(self, end, rows):
        depth = rows[-1][2]
        phase = 1
        for j in reversed(range(max(end - 9, 0), end)):
            current, next_row = self.by_index[j:j + 2]
            if not current[5] or not current[2] >= 100 or abs(next_row[0] - current[0] - MINUTE) > 1:
                break
            phase += 1
        return (
            [depth, phase] + [right[2] - left[2] for left, right in zip(rows, rows[1:])]
            + [row[3] for row in rows[:-1]]
        )


def reconstruct(a, b, j):
    b_rows = b.prior(j, 5)
    if b_rows is None or b_rows[-1][2] < 100:
        return None
    t = b_rows[-1][0]
    e = bisect_right(a.clocks, t - MINUTE) - 1
    if e < 7 or not t - 2 * MINUTE < a.clocks[e]:
        return None
    a_rows = a.prior(e, 7)
    if a_rows is None or a_rows[-1][2] < 100:
        return None
    status = [row[4] for row in a_rows[:-1]]
    change = int(status[4] + status[5] - status[2] - status[3])
    own = b.features(j, b_rows) + [row[4] for row in b_rows[:-1]]
    context = own + a.features(e, a_rows[2:]) + [
        sum(status[:2]), sum(status[2:]), status[-1], a_rows[-1][2] - b_rows[-1][2], (t - a.clocks[e]) / 1000,
    ]
    identifiers = [int(row[1]) for row in a_rows[:-1]]
    return identifiers, own, context, change, bool(change and sum(status[2:6]) >= 2)


def collect(series):
    dataset = {name: Ledger(rows) for name, rows in series.items()}
    issued, main, large, placebo = [], [], [], []
    late = set()
    for group, pair in enumerate(PAIRS):
        for tag_a, tag_b in (pair, pair[::-1]):
            a, b = dataset[tag_a], dataset[tag_b]
            for j, row in enumerate(b.by_index):
                recovered = reconstruct(a, b, j)
                if recovered is None:
                    continue
                identifiers, own, context, s, informative = recovered
                y = b.observed(j)
                b_id = int(row[1])
                issued.append([tag_b, b_id, tag_a, identifiers, s, informative, y])
                if y is None:
                    continue
                entry = (group, tag_a, tag_b, b_id, identifiers, own, context, s, y)
                large.append(entry)
                if not informative:
                    continue
                main.append(entry)
                k = b.by_clock.get(row[0] - 600000)
                if k is None:
                    continue
                old = reconstruct(a, b, k)
                old_y = b.observed(k)
                if old is not None and old_y is not None:
                    late.add((tag_b, b_id))
                    placebo.append((group, tag_a, tag_b, int(b.by_index[k][1]), *old[:3], s, old_y))
    return issued, main, large, late, placebo


def predict(train, test, column):
    design = np.array([row[column] for row in train])
    values = np.array([row[-1] for row in train])
    mean = np.mean(design, axis=0)
    deviation = np.sqrt(np.mean((design - mean) ** 2, axis=0))
    deviation[deviation == 0] = 1
    normalized = (design - mean) / deviation
    penalty = np.sqrt(10) * np.eye(design.shape[1])
    penalties = np.column_stack((np.zeros(len(penalty)), penalty))
    rows = np.vstack((np.column_stack((np.ones(len(normalized)), normalized)), penalties))
    coefficients = np.linalg.lstsq(rows, np.r_[values, np.zeros(len(penalty))], rcond=None)[0]
    targets = (np.asarray([row[column] for row in test]) - mean) / deviation
    return np.clip(np.column_stack((np.ones(len(test)), targets)) @ coefficients, 0, None)


def verify_scores(cases, expected):
    estimates = {}
    for group in sorted({c[0] for c in cases}):
        train = [row for row in cases if row[0] != group]
        test = [row for row in cases if row[0] == group]
        if not train:
            continue
        for row, own, joint in zip(test, predict(train, test, 5), predict(train, test, 6)):
            estimates[row[2], row[3]] = row, [own, joint, max(0, joint + row[-2]), max(0, joint - row[-2])]
    if len(estimates) != len(expected):
        raise AssertionError("Forecast denominators disagree")
    maximum = 0.0
    for record in expected:
        row, predictions = estimates.pop((record["recipient"], record["target"]))
        if not (
            row[0] == record["group"] and row[1] == record["donor"] and row[4] == record["a_history"]
            and row[-2] == record["cue"] and row[-1] == record["observed"]
        ):
            raise AssertionError("Forecast inputs disagree")
        maximum = max(maximum, float(np.max(np.abs(np.asarray(predictions) - record["predicted"]))))
        np.testing.assert_allclose(record["absolute_errors"], np.abs(np.asarray(predictions) - row[-1]), atol=1e-9, rtol=0)
    if maximum > 1e-9:
        raise AssertionError(f"Forecast error exceeds tolerance: {maximum}")
    return maximum


def verify_means(cases, summary):
    subsets = defaultdict(list)
    for actual in cases:
        subsets[actual["group"], actual["recipient"]].append(actual["absolute_errors"])
    if summary["n"] != sum(len(values) for values in subsets.values()):
        raise AssertionError("Unequal scored windows")
    means = []
    for group, statistics in summary["by_group"].items():
        levels = [rows for (g, _), rows in subsets.items() if g == int(group)]
        mean = sum(np.mean(rows, axis=0) for rows in levels) / len(levels)
        np.testing.assert_allclose(mean, statistics["mae"], atol=1e-12, rtol=0)
        means.append(mean)
    if means:
        np.testing.assert_allclose(sum(means) / len(means), summary["mae"], atol=1e-12, rtol=0)
    elif summary["mae"] is not None:
        raise AssertionError("Unsupported loss was reported")


def verify_drop(series, versions, dropped):
    expected_minutes = 0
    for tag, values in dropped.items():
        if len(set(values)) != len(values):
            raise AssertionError("Duplicated exclusion")
        data = series[tag]
        modified = versions["drop"][tag]
        mask_loss = data.mask & ~modified.mask
        expected_minutes += mask_loss.sum()
        if set(data.row[mask_loss]) != set(values) & set(data.row[data.mask]):
            raise AssertionError("Drop mask and published circled dive ranges disagree")
    if expected_minutes != 487:
        raise AssertionError(f"Published drop removed 487 baseline minutes, found {expected_minutes}")


def verify_repair(original, variant, result):
    by_key = lambda data: {(r[0], r[1]): (r[-3], r[-2] and r[-1] is not None) for r in data}
    lo, hi = by_key(original), by_key(variant)
    common = lo.keys() & hi.keys()
    counts = {
        "common_issued": len(common),
        "lost_issued": sum(k not in hi for k in lo),
        "gained_issued": sum(k not in lo for k in hi),
        "lost_primary": sum(v[1] and not hi.get(k, (0, False))[1] for k, v in lo.items()),
        "gained_primary": sum(v[1] and not lo.get(k, (0, False))[1] for k, v in hi.items()),
        "changed_cue": sum(lo[k][0] != hi[k][0] for k in common),
        "flipped_cue_sign": sum(lo[k][0] * hi[k][0] < 0 for k in common),
    }
    if any(result[name] != count for name, count in counts.items()):
        raise AssertionError("Repair comparison disagrees")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path, nargs="?")
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--repair", type=Path)
    arguments = parser.parse_args()
    path = arguments.cases or arguments.output
    if path is None:
        parser.error("supply the local --cases file")
    recorded = json.loads(path.read_text(encoding="utf-8"))
    minute = support["minute_series"](support["read_source"](arguments.input))
    versions, dropped = support["make_versions"](minute, arguments.repair)
    if set(versions) != set(recorded["versions"]):
        raise AssertionError("Replay inputs differ from score inputs")
    verify_drop(minute, versions, dropped)
    if dropped != recorded["excluded_dive_rows"]:
        raise AssertionError("Recorded dive omissions disagree")
    issued_by_mode = {}
    for name, series in versions.items():
        issued, main, large, late, early = collect(series)
        issued_by_mode[name] = issued
        expected = recorded["versions"][name]
        if issued != expected["issued"]:
            raise AssertionError("Issue ledger differs")
        discrepancies = [
            verify_scores(main, expected["primary_cases"]),
            verify_scores(large, expected["all_cases"]),
            verify_scores(early, expected["timing_before_cases"]),
        ]
        if late != {(row["recipient"], row["target"]) for row in expected["timing_after_cases"]}:
            raise AssertionError("Matched timing-control opportunities differ")
        for rows, stat in [
            ("primary_cases", "primary"), ("all_cases", "all_windows"),
            ("timing_before_cases", "timing_common_before"), ("timing_after_cases", "timing_common_after"),
        ]:
            verify_means(expected[rows], expected["summary"][stat])
        print(f"{name}: {len(issued)} issued, {len(main)} principal, {len(large)} broad, "
              f"{len(early)} timing pairs, max forecast discrepancy {max(discrepancies):.3g}")
    for mode, comparison in recorded["comparisons"].items():
        verify_repair(issued_by_mode["original"], issued_by_mode[mode], comparison)
    print("Published drop and repair counterchecks agree.")
