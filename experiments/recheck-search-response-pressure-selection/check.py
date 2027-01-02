"""Recount pressure forecasts and acoustic screen membership independently."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from hashlib import file_digest
import json
from math import fsum, isfinite
import os
from pathlib import Path
from runpy import run_path

for setting in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[setting] = "1"
import numpy as np


REFERENCE = Path(__file__).resolve().parents[1]
NS = 1_000_000_000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def usable(times, depths, removed):
    if len(times) - len(removed) < 8:
        return False
    if any(i not in removed and not isfinite(value) for i, value in enumerate(depths)):
        return False
    good = sum(i not in removed and i + 1 not in removed and .25 <= b - a <= 2.50
               for i, (a, b) in enumerate(zip(times, times[1:])))
    return good >= 6


def collisions(a, b):
    """Monotone scan of original positions, retaining the indices of collisions."""
    left = 0
    removed = set()
    for i, stamp in enumerate(a):
        while left < len(b) and b[left] < stamp - 150_000_000:
            left += 1
        if left < len(b) and b[left] <= stamp + 150_000_000:
            removed.add(i)
    return removed


def label(a, b, start, length):
    nanosec_a = [round((t - start) * NS) for t in a[0]]
    nanosec_b = [round((t - start) * NS) for t in b[0]]
    flags = [usable(*b, set()), usable(*b, collisions(nanosec_b, nanosec_a)),
             usable(*a, set()), usable(*a, collisions(nanosec_a, nanosec_b))]
    period = round(length * NS)
    for phase in (1, 2, 3):
        shifted = sorted((t + phase * period // 4) % period for t in nanosec_a)
        flags.append(usable(*b, collisions(nanosec_b, shifted)))
    return flags


def crop(track, start, end):
    times, depths = track
    lo, hi = bisect_left(times, start), bisect_left(times, end)
    return times[lo:hi], depths[lo:hi]


def support(times):
    return [len(times), sum(.25 <= b - a <= 2.50 for a, b in zip(times, times[1:]))]


def verify_pins(root, reference, needed):
    pins = (reference / "search-braking.sha256").read_text().splitlines()
    for line in pins:
        expected, name = line.split()
        if name not in needed:
            continue
        with (root / name).open("rb") as file:
            require(file_digest(file, "sha256").hexdigest() == expected,
                    f"Unexpected input {name}")
        needed.remove(name)
    require(not needed, f"Missing published pins for {sorted(needed)}")


def pressure_rows(root, reference):
    independent = run_path(str(reference / "check_search_braking.py"))
    offsets = dict(list(independent["PAIRS"].items())[:4])
    groups = dict.fromkeys(offsets)
    names = {f"sw{p[:-2]}{role}".encode() for p in offsets for role in p[-2:]}
    filenames = {f"S06/{name.decode()}prh10.mat" for name in names}
    verify_pins(root, reference, filenames | {"clall.txt"})
    records = defaultdict(list)
    with (root / "clall.txt").open("rb") as source:
        next(source)
        for line, text in enumerate(source, 2):
            _, time, tag, depth = text.split()
            tag = tag.strip(b'"')
            if tag in names:
                records[tag.decode()].append((time.decode(), float(depth), line))

    entries = []
    for group, expected in zip(groups, [394, 418, 520, 571], strict=True):
        group_cases = list(independent["rebuild"](root, records, group))
        require(len(group_cases) == expected, f"Pressure count differs for {group}")
        groups[group] = group_cases
        pair = [f"sw{group[:-2]}{role}" for role in group[-2:]]
        offset = float(offsets[group])
        tracks = [([round(float(t) * NS) / NS for t, _, _ in records[pair[0]]],
                   [z for _, z, _ in records[pair[0]]]),
                  ([(round(float(t) * NS) + round(offset * NS)) / NS
                    for t, _, _ in records[pair[1]]], [z for _, z, _ in records[pair[1]]])]
        for case, _ in group_cases:
            _, recipient, t, _, _ = case
            b = int(recipient == group[-1])
            a = 1 - b
            a_window, b_window = (crop(tracks[i], t, t + 20) for i in (a, b))
            a_times = tracks[a][0]
            count_a = bisect_right(a_times, t - 5) - bisect_right(a_times, t - 25)
            entries.append({
                "group": group, "series": f"{group}:{recipient}",
                "locator": list(case), "flags": label(a_window, b_window, t, 20),
                "activity": count_a, "support": support(b_window[0]),
                "before_078c_break": group != "15_078ac" or t + 20 - offset < 16346.25,
            })
    cursor = 0
    for group, rows in groups.items():
        train = [(other, x, y) for other, pool in groups.items() if other != group
                 for _, (x, y) in pool]
        x = np.array([r[1] for r in train])
        y = np.array([r[2] for r in train])
        day = [r[0] for r in train]
        expected = np.array([p[1][1] for p in rows])
        test = np.array([p[1][0] for p in rows])
        errors = [(independent["solve"](x[:, :n], y, day, test[:, :n]) - expected)**2
                  for n in (23, 24)]
        for a, b in zip(*errors, strict=True):
            entries[cursor]["errors"] = [float(a), float(b)]
            cursor += 1
    return entries


def acoustic_rows(root, reference):
    archived = run_path(str(reference / "recheck-next-rhythm-availability/check.py"))
    sightings = archived["read_tags"](root / "clall.txt")
    entries = []
    for group, left, right, addition in archived["PAIRS"]:
        tracks = (archived["series"](sightings, left, right),
                  archived["series"](sightings, right, left, float(addition)))
        c0, c1 = [track[0] for track in tracks]
        origin = max(archived["first_clear"](c0, c1), archived["first_clear"](c1, c0))
        prefix = left[:-1] + left[-1] + right[-1]
        for k in range(int((min(c0[-1], c1[-1]) - origin) // 30) + 1):
            low, up, end = [origin + 30 * n for n in (k, k + 1, k + 2)]
            histories = [crop(track, low, up) for track in tracks]
            if not all(usable(*history, set()) for history in histories):
                continue
            start = up + .15
            future = [crop(track, start, end) for track in tracks]
            for b in (0, 1):
                a = 1 - b
                missing = archived["stats"](future[b])[0]
                reason = next((i + 1 for i, failed in enumerate(missing) if failed), 0)
                role = (left, right)[b][-1]
                entries.append({
                    "group": group, "series": f"{prefix}:{role}",
                    "locator": [prefix, role, k],
                    "flags": label(future[a], future[b], start, 29.85),
                    "activity": len(histories[a][0]), "support": support(future[b][0]),
                    "original_reason": reason,
                })
    require(len(entries) == 7990, "Acoustic release count differs")
    require(sum(r["flags"][0] for r in entries) == 7802, "Known target count differs")
    return entries


def categories(record):
    original, screened, a_original, a_screened, *phases = record["flags"]
    codes = {0}
    if original:
        codes.add(1)
        a_valid = a_original and a_screened
        if screened:
            codes.add(2)
        if a_valid:
            codes.update({3, 4} if screened else {4})
        for phase, passed in enumerate(phases):
            if passed:
                codes.add(5 + phase)
                if a_valid:
                    codes.add(8 + phase)
    return codes


def counts(records):
    pooled = Counter(index for row in records for index in categories(row))
    return [pooled[index] for index in range(11)]


def effects(records):
    groups = defaultdict(list)
    for row in records:
        groups[row["group"]].append(row)
    equal_date = []
    for stage in range(11):
        group_means = []
        for rows in groups.values():
            errors = [r["errors"] for r in rows if stage in categories(r)]
            group_means.append([fsum(row[j] for row in errors) / len(errors) for j in (0, 1)])
        equal_date.append([fsum(row[j] for row in group_means) / len(groups) for j in (0, 1)])
    all_base, all_augmented = equal_date[0]
    contrasts = [100 * ((base - augmented) - (all_base - all_augmented)) / all_base
                 for base, augmented in equal_date]
    return counts(records), equal_date, contrasts


def verify_cases(actual, supplied):
    expected = {tuple(row["locator"]): row for row in supplied}
    require(len(actual) == len(expected) == len(supplied), "Number of cases differs")
    pools = defaultdict(list)
    for row in actual:
        pools[row["series"]].append(row)
    for rows in pools.values():
        for rank, row in enumerate(sorted(rows, key=lambda r: (r["activity"], r["locator"][2]))):
            row["activity_quartile"] = 4 * rank // len(rows)
    for row in actual:
        old = expected.pop(tuple(row["locator"]))
        for key, item in row.items():
            if key == "errors":
                np.testing.assert_allclose(item, old[key], atol=1e-6, rtol=0)
            else:
                require(item == old[key], f"Case {row['locator']} differs at {key}: {item} vs {old[key]}")
    require(not expected, "Unmatched cases remain")


def verify_effect(actual, expected):
    included, mse, inflation = effects(actual)
    require(included == expected["counts"], "Pressure stage counts differ")
    np.testing.assert_allclose(mse, expected["errors"], atol=1e-6, rtol=0)
    np.testing.assert_allclose(inflation, expected["inflation_pp"], atol=1e-6, rtol=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("--references", type=Path, default=REFERENCE)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    stamps = [2 + .7 * n for n in range(12)]
    planted = (stamps, [300.] * len(stamps))
    control = label(planted, planted, 0., 20.)
    require(control[0] and not control[1] and control[5], "Independent control failed")
    pressure = pressure_rows(args.inputs, args.references)
    acoustic = acoustic_rows(args.inputs, args.references)
    pressure_counts, risk, inflation = effects(pressure)
    np.testing.assert_allclose(risk[0], [35.546832, 35.580636], atol=1e-6, rtol=0)
    if args.cases:
        manifest = json.loads(args.cases.read_text(encoding="utf-8"))
        verify_cases(pressure, manifest["pressure"])
        verify_cases(acoustic, manifest["acoustic"])
        summary = manifest["summary"]
        verify_effect(pressure, summary["pressure"])
        verify_effect([r for r in pressure if r["before_078c_break"]],
                      summary["pressure_before_break"])
        for group in sorted({row["group"] for row in pressure}):
            verify_effect([r for r in pressure if r["group"] == group],
                          summary["pressure_dates"][group])
            verify_effect([r for r in pressure if r["group"] != group],
                          summary["pressure_omissions"][group])
        require(counts(acoustic) == summary["acoustic"], "Acoustic stage counts differ")
        for group in sorted({row["group"] for row in acoustic}):
            require(counts([r for r in acoustic if r["group"] == group])
                    == summary["acoustic_dates"][group], f"Acoustic group {group} differs")
        print("Independent case membership, losses and date omissions agree.")
    print(f"Pressure: {pressure_counts}; base {risk[0]}; inflation {inflation[3]:+.6f} pp")
    print(f"Acoustic: {counts(acoustic)}")


if __name__ == "__main__":
    main()
