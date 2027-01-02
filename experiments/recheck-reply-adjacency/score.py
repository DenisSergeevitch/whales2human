"""Replay the T-124 parent and compare paired onset-adjacency counts."""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
import hashlib
import math
import os
from pathlib import Path
import random
import subprocess
import sys
from types import ModuleType


BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"
TABLE_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DRAWS = 1000
REPO = Path(__file__).resolve().parents[2]
DOMINANT = "2015-03-02"


def import_parent():
    modules = dict(sys.modules)
    git_env = os.environ | {"GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": ""}
    search_path = list(sys.path)
    try:
        for name in ("ipi_roles", "reply_direction"):
            filename = f"experiments/{name}.py"
            content = subprocess.check_output(
                ["git", "--no-replace-objects", "show", f"{BASE}:{filename}"],
                cwd=REPO, env=git_env,
            )
            module = ModuleType(name)
            module.__file__ = str(REPO / filename)
            sys.modules[name] = module
            exec(compile(content, module.__file__, "exec"), module.__dict__)
        return module
    finally:
        sys.path[:] = search_path
        for name in ("ipi_roles", "reply_direction"):
            sys.modules.pop(name, None)
            if name in modules:
                sys.modules[name] = modules[name]


def prepare(parent, source):
    if hashlib.sha256(source.read_bytes()).hexdigest() != TABLE_SHA:
        raise ValueError("Unexpected S19A checksum")
    tags, screens, blank = parent.prepare(source)
    for tag, codas in tags.items():
        if any(
            not math.isfinite(c["s"]) or not math.isfinite(c["d"]) or c["d"] < 0
            for c in codas
        ):
            raise ValueError(f"Nonfinite start or invalid duration on {tag}")
        if len({c["date"] for c in codas}) != 1:
            raise ValueError(f"Non-unique date on {tag}")
    return tags, screens, blank


def in_window(cue, time):
    return cue["spk"] == "O" and 0.25 <= time - (cue["s"] + cue["d"]) <= 2.0


def edges(bout):
    """Yield target, chosen cue, strict status, and diagnostic category."""
    starts = [c["s"] for c in bout]
    max_duration = max(c["d"] for c in bout)
    for j, target in enumerate(bout):
        if target["spk"] != "W":
            continue
        time = starts[j]
        if (j and starts[j - 1] == time) or (j + 1 < len(bout) and starts[j + 1] == time):
            yield target, None, False, "tied target"
            continue
        # Widen the search bound for rounding, then apply the exact window.
        first = bisect_left(starts, time - max_duration - 3.0, 0, j)
        candidates = [
            i for i in range(first, j) if in_window(bout[i], time)
        ]
        if not candidates:
            yield target, None, False, "no eligible cue"
            continue
        key = lambda i: (starts[i] + bout[i]["d"], starts[i])
        best = max(candidates, key=key)
        cue = bout[best]
        strict = (
            j > 0 and in_window(bout[j - 1], time)
            and (j == 1 or starts[j - 2] != starts[j - 1])
        )
        if strict:
            yield target, cue, True, "strict"
            continue
        # Use the first onset strictly after the cue and before the target.
        between = [i for i in range(best + 1, j) if starts[i] > starts[best]]
        i = between[0] if between else None
        if (
            any(i != best and key(i) == key(best) for i in candidates)
            or (best > 0 and starts[best - 1] == starts[best])
            or (best + 1 < j and starts[best + 1] == starts[best])
            or (i is not None and i + 1 < j and starts[i] == starts[i + 1])
        ):
            category = "ambiguous"
        else:
            if i is None:
                raise AssertionError("Unique adjacent eligible cue dropped")
            position = "by end" if starts[i] <= key(best)[0] else "after end"
            category = f"{position}, {bout[i]['spk']}"
        yield target, cue, False, category


def count(bout):
    tally = Counter()
    for _, cue, strict, category in edges(bout):
        tally["targets"] += 1
        tally["R"] += cue is not None
        tally["A"] += strict
        tally[category] += 1
    return tally


def calculate(parent, tags, counter=count):
    """The parent owns the role screen, bouts and shared surrogate schedules."""
    random_stream = random.Random(0)
    parent_obs = defaultdict(Counter)
    parent_null = defaultdict(int)
    paired = {}
    for tag, codas in sorted(tags.items()):
        date = codas[0]["date"]
        observed_parent = parent.classify(codas)
        for role in ("W", "N"):
            parent_obs[date][role] += sum(observed_parent[role])
        parent_obs[date]["W turns"] += observed_parent["W"][0]
        bouts = parent.bouts(codas)
        observed = Counter()
        expected = Counter()
        for bout in bouts:
            observed.update(counter(bout))
        for _ in range(DRAWS):
            for bout in bouts:
                surrogate = parent.shuffle_bout(bout, random_stream)
                parent_null[date] += parent.classify(surrogate)["W"][0]
                expected.update(counter(surrogate))
        paired[tag] = (date, observed, expected)
    dates = sorted(
        date for date, totals in parent_obs.items()
        if totals["W"] >= 10 and totals["N"] >= 10
    )
    old_obs = sum(parent_obs[date]["W turns"] for date in dates)
    old_exp = sum(parent_null[date] for date in dates) / DRAWS
    return paired, dates, old_obs, old_exp


def combine(rows):
    observed = Counter()
    expected = Counter()
    for _, real, shuffled in rows:
        observed.update(real)
        expected.update(shuffled)
    return observed, expected


def metrics(observed, expected):
    if not expected["A"] or not expected["R"]:
        return None
    strict = observed["A"] * DRAWS / expected["A"]
    relaxed = observed["R"] * DRAWS / expected["R"]
    gain = relaxed - strict
    fraction = gain / (1 - strict) if strict < 1 else None
    return strict, relaxed, gain, fraction


def report_metrics(label, observed, expected):
    value = metrics(observed, expected)
    print(f"{label}: A {observed['A']}/{expected['A'] / DRAWS:.3f}; "
          f"R {observed['R']}/{expected['R'] / DRAWS:.3f}", end="")
    if value is None:
        print("; undefined ratios")
    else:
        strict, relaxed, gain, fraction = value
        fraction_text = f"{fraction:.6f}" if fraction is not None else "undefined"
        print(f"; q_A={strict:.6f}, q_R={relaxed:.6f}, difference={gain:+.6f}, "
              f"fraction={fraction_text}")
    return value


def report(paired, dates, old_obs, old_exp):
    replay_ok = len(dates) == 10 and old_obs == 144 and f"{old_exp:.1f}" == "291.8"
    print(f"Parent W 0–2 s: {old_obs}/{old_exp:.6f}, {len(dates)} dates; match={replay_ok}")
    by_date = {}
    for day in dates:
        by_date[day] = combine(row for row in paired.values() if row[0] == day)
        report_metrics(day, *by_date[day])
    excluded_dates = sorted({row[0] for row in paired.values()} - set(dates))
    print(f"Dates failing parent support: {', '.join(excluded_dates)}")
    eligible = [row for row in paired.values() if row[0] in dates]
    observed, expected = combine(eligible)
    main = report_metrics("Pooled", observed, expected)
    for key in (
        "targets", "tied target", "no eligible cue", "ambiguous",
        "by end, W", "by end, O", "after end, W", "after end, O",
    ):
        print(f"{key}: {observed[key]} vs {expected[key] / DRAWS:.3f}")
    if observed["R"] and expected["R"]:
        print(f"Retention: {observed['A'] / observed['R']:.6f} observed vs "
              f"{expected['A'] / expected['R']:.6f} surrogate")
    leave = {}
    for day in dates:
        leave[day] = report_metrics(
            f"Without {day}", *combine(row for row in eligible if row[0] != day)
        )
    first_tags = {}
    for tag, row in sorted(paired.items()):
        if row[0] in dates:
            first_tags.setdefault(row[0], tag)
    report_metrics("First tag per date", *combine(paired[t] for t in first_tags.values()))

    rng = random.Random(1)
    gains = []
    for _ in range(2000):
        chosen = [by_date[rng.choice(dates)] for _ in dates]
        value = metrics(
            sum_counters(observed for observed, _ in chosen),
            sum_counters(expected for _, expected in chosen),
        )
        if value is not None:
            gains.append(value[2])
    gains.sort()
    if gains:
        low, high = (gains[math.floor(p * len(gains))] for p in (0.025, 0.975))
        print(f"Date bootstrap difference: [{low:+.6f}, {high:+.6f}], "
              f"{len(gains)}/2000 valid")
    supported_dates = sum(expect["R"] > 0 for _, expect in by_date.values())
    leave_dominant = leave.get(DOMINANT)
    if (
        not replay_ok or main is None or main[3] is None or supported_dates < 5
        or len(gains) < 1980 or leave_dominant is None or leave_dominant[3] is None
    ):
        verdict = "INCONCLUSIVE"
    elif main[3] >= 0.5 and low > 0 and leave_dominant[3] >= 0.5:
        verdict = "MATERIAL ADJACENCY CONTRIBUTION"
    elif high < (1 - main[0]) / 2 and leave_dominant[3] < 0.5:
        verdict = "ADJACENCY IS NOT A MAJOR CONTRIBUTION"
    else:
        verdict = "INCONCLUSIVE"
    print(f"Verdict: {verdict}")


def sum_counters(items):
    result = Counter()
    for item in items:
        result.update(item)
    return result


def write_private(path, source, parent, tags, dates):
    locators = defaultdict(list)
    with source.open(encoding="utf-8", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), start=2):
            key = (
                row["Tag"], float(row["TsTo"]), float(row["Duration"]),
                "W" if row["Focal"] == "1.0" else "O",
            )
            locators[key].append(str(line))

    def lines(tag, coda):
        if coda is None:
            return ""
        return ",".join(locators[tag, coda["s"], coda["d"], coda["spk"]])

    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(("date", "tag", "target source rows", "cue source rows", "strict", "category"))
        for tag, codas in sorted(tags.items()):
            date = codas[0]["date"]
            if date in dates:
                for bout in parent.bouts(codas):
                    for target, cue, strict, category in edges(bout):
                        writer.writerow((date, tag, lines(tag, target), lines(tag, cue), strict, category))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("--private-ledger", type=Path)
    args = parser.parse_args()
    parent = import_parent()
    tags, screens, blank = prepare(parent, args.retag)
    print(f"Retained {len(tags)} tags, {sum(map(len, tags.values()))} codas.")
    print(f"No wearer labels: {', '.join(sorted(blank))}")
    for key, number in sorted(sum_counters(screens.values()).items()):
        print(f"Screen {key}: {number}")
    paired, dates, old_obs, old_exp = calculate(parent, tags)
    report(paired, dates, old_obs, old_exp)
    if args.private_ledger:
        write_private(args.private_ledger, args.retag, parent, tags, dates)


if __name__ == "__main__":
    main()
