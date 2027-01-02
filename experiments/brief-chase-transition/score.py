"""Frozen T-396 three-outcome comparison on reused Norwegian tag lists."""

import argparse
from collections import Counter
from contextlib import redirect_stdout
import csv
from functools import cache
import gzip
import hashlib
import io
from pathlib import Path
from math import fsum
from statistics import mean
import subprocess
from types import ModuleType

BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
ROOT = Path(__file__).resolve().parents[2]
PARENT = "experiments/brief-chase/"
CLASSES = ("continue", "buzz transition", "other marked end")
MODELS = ("shared", "buzz", "other", "stale")


@cache
def source(path, digest):
    local = ROOT / path
    data = (
        local.read_bytes()
        if local.is_file()
        else subprocess.check_output(["git", "show", f"{BASE}:{path}"], cwd=ROOT)
    )
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"unexpected SHA-256 for {path}")
    return data


def records(path, digest):
    data = source(f"experiments/{path}", digest)
    return csv.DictReader(io.StringIO(gzip.decompress(data).decode("utf-8")))


def parent_module(name, digest):
    """Use the reviewed, pinned parent replay even in a sparse checkout."""
    path = PARENT + name
    module = ModuleType(name.removesuffix(".py"))
    module.__file__ = str(ROOT / path)
    exec(compile(source(path, digest), path, "exec"), module.__dict__)
    return module


def read_data():
    parent = parent_module(
        "score.py", "905c80e60c3385a0db90965cb2ea1c6b0b504934b832540426e4752611b5e8e4"
    )
    parent.read = records
    with redirect_stdout(io.StringIO()) as report:
        data = parent.load()
    return parent, data, report.getvalue()


def shift_device(data, tag, delta):
    runs, minutes = data
    corrected_runs = {
        key: [row._replace(start=row.start + delta, end=row.end + delta) for row in seq]
        if key[0] == tag else seq
        for key, seq in runs.items()
    }
    corrected_minutes = dict(minutes)
    corrected_minutes[tag] = {end + delta: values for end, values in minutes[tag].items()}
    return corrected_runs, corrected_minutes


def target(case):
    return 1 if case.transition else 2 if case.ended else 0


def nearby(case, train):
    return sorted(
        train,
        key=lambda other: fsum(abs(a - b) for a, b in zip(case.features, other.features)),
    )[:25]


def forecast(case, neighbors):
    counts = Counter(map(target, neighbors))
    shared = tuple((counts[label] + 1) / 28 for label in range(3))
    short = 0.1 * (case.short - mean(other.short for other in neighbors))
    stale = 0.1 * (case.stale - mean(other.stale for other in neighbors))

    def shifted(label, amount):
        transfer = min(shared[0], max(-shared[label], amount))
        p = list(shared)
        p[0] -= transfer
        p[label] += transfer
        return tuple(p)

    return shared, shifted(1, short), shifted(2, short), shifted(1, stale)


def predictions(cases):
    cases = sorted(cases)
    result = {}
    for case in cases:
        train = [other for other in cases if other.group != case.group]
        if len(train) >= 25:
            result[case] = forecast(case, nearby(case, train))
    return result


def losses(case, estimates):
    observed = target(case)
    return tuple(fsum((value - (i == observed)) ** 2 for i, value in enumerate(p))
                 for p in estimates)


def combine(result):
    groups = sorted({case.group for case in result})
    if not groups:
        return (), {}
    by_group = {
        group: tuple(map(mean, zip(*(losses(case, p) for case, p in result.items()
                                     if case.group == group))))
        for group in groups
    }
    return tuple(map(mean, zip(*by_group.values()))), by_group


def summarize(name, result, groups):
    overall, by_group = combine(result)
    if not overall:
        print(name, "no forecasts")
        return None
    print(name, "cases", len(result), "groups", len(by_group))
    print("group n short continue transition other shared buzz other stale")
    for i, values in by_group.items():
        cases = [case for case in result if case.group == i]
        class_counts = Counter(map(target, cases))
        print(groups[i][:3], len(cases), sum(c.short for c in cases),
              *(class_counts[label] for label in range(3)),
              *(f"{value:.8f}" for value in values))
    print("average", *(f"{value:.8f}" for value in overall))
    print("gain", *(f"{overall[0] - value:+.8f}" for value in overall[1:]))
    print("wins", *(sum(v[0] > v[i] for v in by_group.values()) for i in range(1, 4)))
    return overall[0] - overall[1]


def edge_counts(result, data):
    runs, minutes = data
    horizon, coverage = 0, 0
    for case in result:
        if not case.transition:
            continue
        rc_end = next(rc.end for rc in runs[case.b, "RC"] if rc.row == case.rows[2])
        starts = [row.start for row in runs[case.b, "BUZZ"] if abs(row.start - rc_end) <= 1000]
        if min(starts) > case.time + 15000:
            horizon += 1
        if max(minutes[case.b]) < rc_end + 1000:
            coverage += 1
    return horizon, coverage


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    parent, data, input_report = read_data()
    print(input_report, end="")
    nominal = None
    guards = {}
    for scenario, offset, inputs in (
        ("nominal", 0, data),
        ("A -5 s", -5000, data),
        ("A +5 s", 5000, data),
        ("A -60 s", -60000, data),
        ("259a +150 s", 0, shift_device(data, "259a", 150000)),
    ):
        print("selection", scenario)
        cases = list(parent.issues(inputs, offset))
        result = predictions(cases)
        print("training abstentions", len(cases) - len(result))
        gain = summarize(scenario, result, parent.GROUPS)
        if scenario == "nominal":
            nominal = result
            margins = (len(result), sum(c.short for c in result),
                       sum(c.ended for c in result), sum(c.transition for c in result))
            if margins != (398, 63, 129, 74):
                raise ValueError(f"parent margins differ: {margins}")
            print("parent margins", *margins)
        else:
            guards[scenario] = gain

    overall, per_group = combine(nominal)
    print("transition beyond horizon / incomplete extra second", *edge_counts(nominal, data))
    print("multiclass errors", *(sum(max(range(3), key=p[i].__getitem__) != target(case)
                                    for case, p in nominal.items()) for i in range(4)))
    omissions = []
    for group in per_group:
        part = {c: p for c, p in nominal.items() if c.group != group}
        losses_without, _ = combine(part)
        gain = tuple(losses_without[0] - v for v in losses_without[1:])
        omissions.append(gain[0])
        print("omit", parent.GROUPS[group][:3], *(f"{v:+.8f}" for v in gain))
    no_sonar = {c: p for c, p in nominal.items() if not (c.features[5] or c.features[10])}
    guards["no latest sonar"] = summarize("no latest sonar", no_sonar, parent.GROUPS)
    groups_supported = sum(
        sum(c.group == g for c in nominal) >= 10
        and sum(c.group == g and c.short for c in nominal) >= 2
        for g in per_group
    )
    gain = overall[0] - overall[1]
    enough = groups_supported >= 5 and {1, 2}.issubset({target(c) for c in nominal})
    candidate = (
        gain >= 0.01 * overall[0]
        and overall[1] < min(overall[2:])
        and sum(p[1] < p[0] for p in per_group.values()) >= 5
    )
    beats_lead = guards["A -60 s"] is not None and gain > guards["A -60 s"]
    positive_guards = all(
        value is not None and value > 0
        for name, value in guards.items() if name != "A -60 s"
    ) and all(value > 0 for value in omissions)
    print("support groups", groups_supported, "nominal candidate", candidate,
          "positive guards", positive_guards, "better than earlier B", beats_lead)
    verdict = (
        "under-supported" if not enough else
        "candidate" if candidate and beats_lead and positive_guards else
        "specificity unresolved"
    )
    print("verdict", verdict)
    if args.cases:
        for case, p in nominal.items():
            print("case", parent.GROUPS[case.group][:3], case.b, *case.rows,
                  int(case.short), int(case.stale), target(case),
                  *(" ".join(f"{x:.12f}" for x in m) for m in p),
                  *("X" if max(range(3), key=m.__getitem__) != target(case) else "."
                    for m in p))


if __name__ == "__main__":
    main()
