"""Independent S299R recount using direct clipping of gap and phase intervals."""
import argparse
from collections import defaultdict
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path
from statistics import mean


SHA256 = "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
NEAR = {
    "sw16_126a", "sw16_130a", "sw16_134b", "sw16_135a", "sw16_136a",
    "sw17_180a", "sw17_182b", "sw17_184a", "sw17_186b", "sw17_188a", "sw17_191a",
}


def extract(file):
    if hashlib.sha256(file.read_bytes()).hexdigest() != SHA256:
        raise ValueError("input digest mismatch")
    tag_marks = defaultdict(dict)
    tag_runs = defaultdict(lambda: defaultdict(list))
    with file.open(encoding="utf-8", newline="") as source:
        rows = csv.reader(source)
        header = next(rows)
        cols = [header.index(name) for name in
                ("ind", "sfromtot", "duration", "label", "ExposureType", "ExposureTime")]
        for row in rows:
            tag, stamp, length, label, mode, exposure_time = [row[i] for i in cols]
            if tag not in NEAR:
                continue
            t = Decimal(stamp)
            if mode != "BP":
                session_start = int((t - Decimal(exposure_time) * 60).to_integral_value())
                tag_runs[tag][session_start, mode].append(t)
            duration = Decimal(length) if length not in {"", "NA"} else Decimal("NaN")
            if duration.is_finite() and duration >= 0:
                is_buzz = label.startswith("BUZZ")
                tag_marks[tag][t, is_buzz] = duration
    return tag_runs, tag_marks


def holes(marks):
    components = []
    for (start, buzz), duration in sorted(marks.items()):
        terminal = start + duration
        train = not buzz and duration >= 1
        if not components or start > components[-1][1]:
            components.append([start, terminal, train])
        else:
            component = components[-1]
            component[1] = max(component[1], terminal)
            if start == component[0]:
                component[2] |= train
    return [(old[1], new[0], new[2]) for old, new in zip(components, components[1:])]


def window_ends(offset):
    pulses = [launch + max(abs(7400 - 4.1 * launch), 300) / 1480 + offset
              for launch in range(0, 2401, 20)]
    return ([(p, p + 5) for p in pulses], [(p - 5, p) for p in pulses])


def intersection(start, end, windows):
    return sum(max(0, min(end, b) - max(start, a)) for a, b in windows)


def bracketed_runs(tag_runs, tag_marks):
    for tag in sorted(tag_runs):
        whole_tag = holes(tag_marks[tag])
        for (begin, mode), times in sorted(tag_runs[tag].items()):
            if mode not in {"HPS", "MPS", "NS"}:
                continue
            if any(other != (begin, mode) and abs(begin - other[0]) < 2400
                   for other in tag_runs[tag]):
                continue
            low = max(25, min(times) - begin)
            high = min(2375, max(times) - begin)
            if tag == "sw17_182b" and mode == "HPS":
                high = min(high, 1846)
            if high > low:
                yield tag, mode, low, high, [(end - begin, restart - begin, train)
                                             for end, restart, train in whole_tag]


def recount(runs, phase_windows):
    result = defaultdict(lambda: defaultdict(float))
    for tag, mode, low, high, gaps in runs:
        arm = "silent" if mode == "NS" else "active"
        date = f"{tag[2:8]}/{arm}"
        for left, right in zip(range(0, 2400, 600), range(600, 2401, 600)):
            for young, old in ((5, 10), (10, 20), (20, 60)):
                all_time = 0.0
                all_events = 0
                in_phase_time = [0.0, 0.0]
                in_phase_events = [0, 0]
                for end, restart, train in gaps:
                    start = max(left, low, end + young)
                    stop = min(right, high, end + old, restart)
                    if stop > start:
                        s, t = float(start), float(stop)
                        all_time += t - s
                        for j, windows in enumerate(phase_windows):
                            in_phase_time[j] += intersection(s, t, windows)
                    if train and left <= restart < right and low <= restart < high:
                        if young <= restart - end < old:
                            all_events += 1
                            for j, windows in enumerate(phase_windows):
                                in_phase_events[j] += any(a <= float(restart) < b for a, b in windows)
                if all_time > 0:
                    item = result[date]
                    item["starts"] += all_events
                    item["time"] += all_time
                    for j, phase in enumerate(("forward", "pre")):
                        item[phase + "_starts"] += in_phase_events[j]
                        item[phase + "_time"] += in_phase_time[j]
                        item[phase + "_expected"] += all_events * in_phase_time[j] / all_time
    return result


def effects(rows):
    by_arm = defaultdict(dict)
    for key, row in rows.items():
        if row["starts"]:
            date, arm = key.split("/")
            forward = row["forward_starts"] - row["forward_expected"]
            pre = row["pre_starts"] - row["pre_expected"]
            by_arm[arm][date] = (forward - pre) / row["starts"]
    active, silent = by_arm["active"], by_arm["silent"]
    paired = active.keys() & silent.keys()
    return {
        "active": mean(active.values()) if active else None,
        "silent": mean(silent.values()) if silent else None,
        "paired": mean(active[d] - silent[d] for d in paired) if paired else None,
        "omit": {date: mean(v for d, v in active.items() if date != d)
                 for date in sorted(active)} if len(active) > 1 else {},
    }


def check(path, reference=None):
    runs = list(bracketed_runs(*extract(path)))
    worst = 0.0
    for offset in (0, -2, -1, 1, 2):
        rows = recount(runs, window_ends(offset))
        effect = effects(rows)
        if reference is not None:
            expected = reference["offsets"][str(offset)]
            if rows.keys() != expected["dates"].keys():
                raise AssertionError(f"date set differs for offset {offset}")
            for date, actual in rows.items():
                for key, value in actual.items():
                    error = abs(value - expected["dates"][date][key])
                    if error > 1e-8:
                        raise AssertionError(f"mismatch: {offset} {date} {key} {value} {error}")
                    worst = max(worst, error)
            expected_summary = expected["summary"]
            for key in ("active", "silent", "paired"):
                if abs(effect[key] - expected_summary[key]) > 1e-10:
                    raise AssertionError(f"summary mismatch: {offset} {key}")
            for date, estimate in effect["omit"].items():
                if abs(estimate - expected_summary["omit"][date]) > 1e-10:
                    raise AssertionError(f"leave-one-date-out mismatch: {offset} {date}")
        print(json.dumps({"offset": offset, "dates": rows, "effect": effect}, sort_keys=True))
    if reference is not None:
        print(f"INDEPENDENT_CHECK PASS max_abs_diff={worst:.3g}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path)
    cli.add_argument("--against", type=Path)
    args = cli.parse_args()
    prior = json.loads(args.against.read_text(encoding="utf-8-sig")) if args.against else None
    check(args.input, prior)
