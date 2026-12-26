"""Independent sample-window and circular-loss recount on the same pinned files."""
from collections import Counter, defaultdict
import itertools
import json
import math
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score
import numpy as np

WINDOWS = ((-240, -120), (-120, 0), (-250, -130), (-130, -10),
           (0, 120), (130, 250), (250, 370))
DATES = {
    "2015-03-02": ("061a", ("061b", 4986), ("061c", 8818)),
    "2015-03-31": ("090c", ("090a", -4789), ("090b", -3340)),
}


def close(a, b):
    return math.isclose(a, b, abs_tol=1e-9, rel_tol=0)


def angular(x):
    """Keep the circular error in [−180°, 180°)."""
    return x - 360.0 * math.floor((x + 180.0) / 360.0)


def block_coverage(tag, origin, cut, first, last, mode):
    left, right = cut + first - origin, cut + last - origin
    if left < 0 or right * 10 > tag.depth.size:
        return "record_edge"
    if np.logical_and(left < np.array(tag.edges), np.array(tag.edges) < right).any():
        return "frame_edge"
    section = slice(left * 10, right * 10)
    depth = tag.depth[section]
    pitch, heading = [array[section] for array in tag.angles[mode]]
    if not (np.isfinite(depth).all() and np.isfinite(pitch).all() and np.isfinite(heading).all()):
        return "nonfinite"
    return "ok" if np.min(depth) > 100 else "shallow"


def measures(tag, local_cut, indices, mode):
    pitch, bearing = tag.angles[mode]
    result = []
    for index in indices:
        a, b = WINDOWS[index]
        samples = slice((local_cut + a) * 10, (local_cut + b) * 10)
        projected = np.cos(pitch[samples])
        x = float(np.dot(projected, np.cos(bearing[samples]))) / 1200
        y = float(np.dot(projected, np.sin(bearing[samples]))) / 1200
        if math.hypot(x, y) < 0.2:
            return None
        result.append(math.degrees(math.atan2(y, x)))
    return result


def strata(records, day, mode, clock):
    focal, first, second = DATES[day]
    origins = {focal: 0, first[0]: first[1] + clock[0], second[0]: second[1] + clock[1]}
    for partner, third in ((first[0], second[0]), (second[0], first[0])):
        for t in range(250, (records[focal].depth.size + 9) // 10, 620):
            yield t, focal, partner, third, origins


def evaluate(records, t, a, b, c, starts, mode):
    def scan(names, end, indices):
        result = {}
        for name in names:
            raw = records[name]
            start = starts[name]
            coverage = block_coverage(raw, start, t, -250, end, mode)
            if coverage != "ok":
                return coverage, {}
            x = measures(raw, t - start, indices, mode)
            if x is None:
                return "resultant", {}
            result[name] = x
        return None, result

    issue, prior = scan((a, b), 0, (0, 1, 2, 3))
    if issue:
        return f"issue_{issue}", {}
    recovery, response = scan((a, b), 120, (4,))
    if recovery:
        return f"outcome_{recovery}", {}
    gap, mirror = scan((a, b), 370, (5, 6))
    extra, third = scan((c,), 0, (2, 3)) if not gap else (None, {})
    losses = {}
    for source, target in ((a, b), (b, a)):
        b0, b1, _, _ = prior[target]
        _, _, a0, a1 = prior[source]
        target_change = angular(response[target][0] - b1)
        own = angular(b1 - b0) / 2
        baseline = own + angular(a0 - b0) / 4
        past = angular(a1 - a0)
        predictions = {"zero": 0, "own": own, "baseline": baseline, "past": baseline + past / 2}
        if not gap:
            m0, m1 = mirror[source]
            late = angular(m1 - m0)
            predictions["mirror"] = baseline + late / 2
            if not extra:
                c0, c1 = third[c]
                shared = angular(c1 - c0)
                common = predictions["common"] = baseline + shared / 2
                predictions["common_past"] = common + angular(past - shared) / 2
                predictions["common_mirror"] = common + angular(late - shared) / 2
        losses[source, target] = {name: abs(angular(target_change - forecast))
                                  for name, forecast in predictions.items()}
    if gap:
        return f"mirror_{gap}", losses
    return (f"third_{extra}" if extra else "trio_eligible"), losses


def replay(records, mode, clock):
    cases, status = {}, {}
    for day in DATES:
        for t, a, b, c, starts in strata(records, day, mode, clock):
            reason, errors = evaluate(records, t, a, b, c, starts, mode)
            status[(day, t, b)] = reason
            for (source, target), values in errors.items():
                cases[day, t, source, target] = values
    return cases, status


def compare_rows(cases, status, primary):
    assert status == primary.status
    assert cases.keys() == primary.cases.keys()
    for key in cases:
        actual = primary.cases[key]["errors"]
        assert actual.keys() == cases[key].keys(), key
        assert all(close(actual[method], error) for method, error in cases[key].items()), key
    reasons = defaultdict(Counter)
    for (day, _, b), reason in status.items():
        reasons[day, b][reason] += 1
    assert reasons == primary.coverage


def verify_table(cases, report, panel="matched", allowed=None):
    columns = {
        "outcome": ("baseline", "past", None),
        "matched": ("baseline", "past", "mirror"),
        "trio": ("common", "common_past", "common_mirror"),
    }
    baseline, active, later = columns[panel]
    for day, row in report["dates"].items():
        deltas = []
        supported = True
        count = 0
        for direction, pair in row["directed"].items():
            a, b = direction.split("->")
            sample = [loss for key, loss in cases.items() if key[0] == day and key[2:] == (a, b)
                      and (allowed is None or key in allowed) and (later is None or later in loss)]
            assert len(sample) == pair["count"], (panel, day, direction)
            count += len(sample)
            supported &= len(sample) >= 2
            if sample:
                earlier_gain = mean(v[baseline] - v[active] for v in sample)
                timed_gain = mean(v[later] - v[active] for v in sample) if later else None
                for name, value in (("gain_over_baseline", earlier_gain), ("gain_over_mirror", timed_gain)):
                    assert pair[name] is None if value is None else close(value, pair[name]), (day, name)
                deltas.append((earlier_gain, timed_gain))
        assert (row["count"], row["supported"]) == (count, supported)
        if len(deltas) == 4:
            assert close(row["equal_direction"]["gain_over_baseline"], mean(x[0] for x in deltas))
            if later:
                assert close(row["equal_direction"]["gain_over_mirror"], mean(x[1] for x in deltas))
        else:
            assert row["equal_direction"] is None


def old_dive_controls(records):
    """Recreate T-2868's numbered one-minute 061a runs without the scorer."""
    a = records["061a"]
    p, h = a.angles["raw"]
    minute_origin = 4986
    end = min(a.depth.size // 10, minute_origin + records["061b"].depth.size // 10)
    good_minutes = []
    for second in range(minute_origin, end - 59, 60):
        sl = slice(second * 10, second * 10 + 600)
        if (np.isfinite(np.sin(h[sl]) * np.cos(p[sl])).all()
                and np.all(a.depth[sl].reshape(60, 10).mean(1) > 100)):
            good_minutes.append(second)
    chunks = []
    for point in good_minutes:
        if chunks and chunks[-1][-1] + 60 == point:
            chunks[-1].append(point)
        else:
            chunks.append([point])
    return [(part[0], 60 + part[-1]) for part in chunks[1:3]]


def confirm_saved(path, result):
    def same(actual, expected):
        if isinstance(actual, dict):
            return actual.keys() == expected.keys() and all(
                same(value, expected[key]) for key, value in actual.items()
            )
        if isinstance(actual, list):
            return len(actual) == len(expected) and all(map(same, actual, expected))
        return close(actual, expected) if isinstance(actual, float) else actual == expected

    with path.open(encoding="utf-8") as stream:
        saved = json.load(stream)
    assert same(score.stored_summary(result), saved), "committed aggregate differs from replay"


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: python -I check.py S06_DIRECTORY")
    records = score.load_records(Path(sys.argv[1]))
    all_offsets = list(itertools.product((-5, 0, 5), repeat=2))
    programs, direct = {}, {}
    for shift in all_offsets:
        programs[shift] = score.run(records, clock=shift)
        direct[shift], status = replay(records, "raw", shift)
        compare_rows(direct[shift], status, programs[shift])
    repaired = score.run(records, "repaired")
    repaired_direct, repaired_status = replay(records, "repaired", (0, 0))
    compare_rows(repaired_direct, repaired_status, repaired)

    raw = direct[0, 0]
    report = score.public_result(records, programs[0, 0], repaired, programs)
    verify_table(raw, report["primary"])
    verify_table(raw, report["outcome_covered"], "outcome")
    verify_table(raw, report["trio"], "trio")
    mirror_keys = {k for k, v in raw.items() if "mirror" in v}
    frame_keys = mirror_keys & {k for k, v in repaired_direct.items() if "mirror" in v}
    clock_keys = set.intersection(*({k for k, v in panel.items() if "mirror" in v}
                                    for panel in direct.values()))
    for shift in all_offsets:
        verify_table(direct[shift], report["clock_common"][str(shift)], allowed=clock_keys)
    verify_table(raw, report["frame_raw"], allowed=frame_keys)
    verify_table(repaired_direct, report["frame_repaired"], allowed=frame_keys)
    windows = old_dive_controls(records)
    assert windows == score.removed_061_minutes(records)
    keep = {k for k in mirror_keys if k[0] != "2015-03-02"
            or not any(a < k[1] + 370 and k[1] - 250 < b for a, b in windows)}
    verify_table(raw, report["remove_061_dives"], allowed=keep)
    for day, (focal, *_) in DATES.items():
        depth = records[focal].depth
        flags = np.r_[0, np.isfinite(depth) & (depth > 100), 0]
        edges = np.flatnonzero(np.diff(flags))
        matched = [(a / 10, b / 10) for a, b in zip(edges[::2], edges[1::2])
                   if any(k[0] == day and a <= (k[1] - 250) * 10 and (k[1] + 370) * 10 <= b
                          for k in mirror_keys)]
        assert len(matched) == len(report["leave_out_bout"][day])
        for (begin, end), bout in zip(matched, report["leave_out_bout"][day]):
            keys = {k for k in mirror_keys if k[0] != day or k[1] + 370 <= begin or end <= k[1] - 250}
            other = next(d for d in DATES if d != day)
            verify_table(raw, {"dates": {day: bout, other: report["primary"]["dates"][other]}},
                         allowed=keys)
    primary = report["primary"]["dates"]
    assert all(row["equal_direction"]["gain_over_baseline"] < 0 for row in primary.values())
    assert report["verdict"] == "directional_signature_not_established"
    confirm_saved(Path(__file__).with_name("result.json"), report)
    print(f"Verified {len(raw)} outcome-covered forecasts, {len(mirror_keys)} matched forecasts, "
          f"{sum('common_mirror' in v for v in raw.values())} trio forecasts, "
          "and all clock, frame and dive exclusions on the six inputs.")


if __name__ == "__main__":
    main()
