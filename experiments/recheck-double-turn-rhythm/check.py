"""Check raw-window selection and refit the frozen forecasts independently."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from itertools import pairwise
import math
import os
from pathlib import Path
import runpy
import sys

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np

GROUPS = {
    "sw106a": ("2014-04-16", 30625), "sw114b": ("2014-04-24", 23360),
    "sw119b": ("2014-04-29", 31590), "sw061b": ("2015-03-02", 26800),
    "sw078a": ("2015-03-19", 35570), "sw085a": ("2015-03-26", 34230),
    "sw090a": ("2015-03-31", math.inf),
}


def read_excerpts(path):
    expected = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError("unexpected input bytes")
    excerpts = defaultdict(list)
    unusable = set()
    with path.open(newline="", encoding="utf-8-sig") as stream:
        table = csv.reader(stream)
        heading = next(table)
        columns = {key: heading.index(key) for key in ("REC", "TsTo", "Whale", "nClicks")}
        gap_columns = [heading.index(f"ICI{i}") for i in range(1, 29)]
        for row_id, row in enumerate(table, 2):
            rec = row[columns["REC"]]
            if rec[:6] not in GROUPS:
                continue
            try:
                onset = Decimal(row[columns["TsTo"]])
            except InvalidOperation:
                onset = Decimal("NaN")
            if not onset.is_finite():
                unusable.add(rec)
                continue
            pulses = [onset]
            gaps = []
            for index in gap_columns[:max(0, int(row[columns["nClicks"]]) - 1)]:
                try:
                    value = Decimal(row[index])
                except InvalidOperation:
                    break
                if not value.is_finite() or value <= 0:
                    break
                pulses.append(pulses[-1] + value)
                gaps.append(value)
            excerpts[rec].append({"row": row_id, "onset": onset, "role": row[columns["Whale"]].strip(),
                                  "pulses": pulses, "gaps": gaps})
    return {rec: sorted(rows, key=lambda r: (r["onset"], r["row"]))
            for rec, rows in excerpts.items() if rec not in unusable}


def uncontested(prefixes, excerpt, ceiling, delta):
    for focus in prefixes:
        for other in excerpt:
            if other["row"] == focus["row"]:
                continue
            for pulse in other["pulses"]:
                if pulse > ceiling:
                    break
                if any(abs(pulse - target) <= delta for target in focus["pulses"][:5]):
                    return False
    return True


def measure(row):
    x = [math.log(x) for x in row["gaps"][:4]]
    mean = math.fsum(x) / 4
    return np.array([value - mean for value in x]), mean


def norm(vector):
    return math.hypot(*vector) / 2


def inventory(path, guard=Decimal(".002"), minimum_lead=Decimal(".25")):
    rows = {}
    for rec, excerpt in read_excerpts(path).items():
        date, release = GROUPS[rec[:6]]
        for i, a in enumerate(excerpt):
            if a["role"] != "2" or len(a["pulses"]) < 5:
                continue
            onset = a["onset"]
            cutoff = a["pulses"][4]
            before = [entry for entry in excerpt[:i] if entry["onset"] >= onset - 30]
            same = [entry for entry in before if entry["role"] == "2"]
            replies = [entry for entry in before if entry["role"] == "1"]
            if not same or len(replies) < 2:
                continue
            older, last_b, penultimate_b = same[-1], replies[-1], replies[-2]
            anchors = (a, older, last_b, penultimate_b)
            first_index = min(before.index(entry) for entry in anchors[1:])
            window = before[first_index:] + [a]
            if any(entry["role"] not in {"1", "2"} for entry in window):
                continue
            sequence = tuple(entry["role"] for entry in window)
            if sequence[-3:] not in {("1", "2", "2"), ("2", "1", "2")}:
                continue
            if any(r["onset"] - l["onset"] <= guard for l, r in pairwise(window)):
                continue
            if any(len(entry["pulses"]) < 5 or entry["pulses"][4] >= onset - guard
                   for entry in anchors[1:]):
                continue
            if any(entry["onset"] <= cutoff for entry in excerpt[i + 1:]):
                continue
            if any(entry["pulses"][4] >= release for entry in anchors):
                continue
            if not uncontested(anchors, excerpt, cutoff, guard):
                continue

            ordinary = sequence[-3:] == ("2", "1", "2")
            strict = "".join(sequence) in {"12122", "1212"}
            rhythms, tempos = zip(*(measure(entry) for entry in anchors))
            al, ao, bl, bo = rhythms
            difference = (ao - al) / 4
            lead_b = float(cutoff - last_b["onset"])
            period = float(last_b["onset"] - penultimate_b["onset"])
            flags = int(not ordinary)
            recent = [row for row in before if row["onset"] < onset]
            counts = Counter(entry["role"] for entry in recent)
            x = [
                *al, *ao, *bl, *bo, *tempos,
                *(float(onset - entry["onset"]) for entry in anchors[1:]),
                lead_b, period, lead_b / period, norm(al - ao), norm(bl - bo),
                len(recent), counts["2"], counts["1"], flags,
                *(flags * bl), *(flags * bo), *(flags * (al + ao) / 2),
            ]
            row = {"row": a["row"], "date": date, "rec": rec, "strict": strict,
                   "extra": not ordinary, "suffix": sequence[-3:], "onset": onset,
                   "cutoff": cutoff, "histories": [entry["row"] for entry in anchors[1:]],
                   "update": difference, "features": x, "a_distance": norm(ao - al),
                   "distinct": norm(ao - al) >= .02}
            later = excerpt[i + 1:]
            target = later[0] if later else None
            row["target"] = target["row"] if target else None
            row["lead"] = None if target is None else float(target["onset"] - cutoff)
            row["truth"] = None
            if target is None:
                reason = "absent"
            else:
                start = target["onset"]
                lead = start - cutoff
                if lead > 8:
                    reason = "outside_horizon"
                elif lead < minimum_lead:
                    reason = "early"
                elif target["role"] != "1":
                    reason = "other_role"
                elif sum(abs(start - other["onset"]) <= guard for other in excerpt) > 1:
                    reason = "tied_target"
                elif len(target["pulses"]) < 5:
                    reason = "short_target"
                elif target["pulses"][4] >= release:
                    reason = "target_release"
                elif not uncontested([target], excerpt, target["pulses"][4], guard):
                    reason = "competing_target"
                else:
                    reason = ""
                    row["truth"] = measure(target)[0]
            row["reason"] = reason
            rows[row["row"]] = row
    return rows


def predict_independently(train, test):
    features = np.array([case["features"] for case in train])
    answers = np.array([case["truth"] for case in train])
    frequency = Counter(case["date"] for case in train)
    w = np.array([1 / (len(frequency) * frequency[case["date"]]) for case in train])
    x_mean = np.average(features, axis=0, weights=w)
    variance = np.average((features - x_mean) ** 2, axis=0, weights=w)
    variable = np.max(features, axis=0) != np.min(features, axis=0)
    x = (features[:, variable] - x_mean[variable]) / np.sqrt(variance[variable])
    intercept = np.average(answers, axis=0, weights=w)
    p = x.shape[1]
    system = np.vstack((x * np.sqrt(w[:, None]), np.eye(p) * math.sqrt(.2)))
    targets = np.vstack(((answers - intercept) * np.sqrt(w[:, None]), np.zeros((p, 4))))
    fit = np.linalg.lstsq(system, targets, rcond=None)[0]
    probes = np.array([case["features"] for case in test])[:, variable]
    return intercept + ((probes - x_mean[variable]) / np.sqrt(variance[variable])) @ fit


def mse(y, estimate):
    return math.fsum(float((a - b) ** 2) for a, b in zip(y, estimate)) / 4


def verify_issues(independent, main, label):
    scorer_rows = {case["row"]: case for case in main}
    if independent.keys() != scorer_rows.keys():
        raise AssertionError((label, "issue mismatch",
                              sorted(independent.keys() ^ scorer_rows.keys())))
    for key, case in independent.items():
        recorded = scorer_rows[key]
        for field in ("histories", "target", "strict", "extra", "reason", "distinct"):
            value = list(recorded[field]) if field == "histories" else recorded[field]
            if case[field] != value:
                raise AssertionError((label, key, field, case[field], value))
        first_lead, scorer_lead = case["lead"], recorded["lead"]
        if (first_lead is None) != (scorer_lead is None) or (
            first_lead is not None and abs(first_lead - scorer_lead) > 1e-10
        ):
            raise AssertionError((label, key, "first subsequent start lead", first_lead, scorer_lead))


def verify_rotation(rows, forecasts, result, exclude_equal, primary_cases):
    rings = defaultdict(list)
    for case in rows:
        distance = case["a_distance"]
        if case["extra"] and (distance > .02 if exclude_equal else distance >= .02):
            rings[case["rec"]].append(case)
    counts, dates, case_losses = {}, defaultdict(list), {}
    largest = 0.
    for rec, ring in sorted(rings.items()):
        if len(ring) < 2:
            continue
        ring.sort(key=lambda case: (case["onset"], case["row"]))
        counts[rec] = {"scored": sum(case["truth"] is not None for case in ring),
                       "censored": sum(case["truth"] is None for case in ring)}
        for index, case in enumerate(ring):
            if case["truth"] is None:
                continue
            base = forecasts[case["row"]]
            donors = [ring[(index + offset) % len(ring)] for offset in (0, -1, 1)]
            losses = [mse(case["truth"], base + donor["update"]) for donor in donors]
            dates[case["date"]].append(losses)
            case_losses[case["row"]] = losses
    if counts != result["by_rec"] or sum(map(len, dates.values())) != result["n"]:
        raise AssertionError(("rotation denominators", counts, result["by_rec"]))
    if dates.keys() != result["dates"].keys():
        raise AssertionError(("rotation dates", dates.keys(), result["dates"].keys()))
    for day, losses in dates.items():
        if len(losses) != result["dates"][day]["n"]:
            raise AssertionError(("rotation date denominator", day))
        largest = max(largest, np.max(np.abs(np.mean(losses, axis=0) - result["dates"][day]["loss"])))
    if dates:
        date_average = np.mean([np.mean(losses, axis=0) for losses in dates.values()], axis=0)
        largest = max(largest, np.max(np.abs(date_average - result["loss"])))
    if primary_cases is not None:
        if case_losses.keys() != primary_cases.keys():
            raise AssertionError("rotation target rows mismatch")
        for row, losses in case_losses.items():
            largest = max(largest, np.max(np.abs(np.array(losses) - primary_cases[row])))
    return largest


def verify_scores(rows, observed, report):
    largest = 0.
    for panel in ("strict", "wider"):
        members = [case for case in rows.values() if panel == "wider" or case["strict"]]
        pool = [case for case in members if case["truth"] is not None]
        errors, forecasts = defaultdict(list), {}
        for date in {case["date"] for case in pool}:
            train = [case for case in pool if case["date"] != date]
            test = [case for case in pool if case["date"] == date]
            for case, estimate in zip(test, predict_independently(train, test)):
                key = case["row"]
                forecasts[key] = estimate
                baseline = observed[key]["forecasts"][panel]
                update = case["update"]
                truth = case["truth"]
                losses = [mse(truth, v) for v in (estimate, estimate + update, estimate - update)]
                largest = max(largest, np.max(np.abs(estimate - baseline["base"])),
                              np.max(np.abs(np.array(losses) - baseline["loss"])))
                if case["extra"] and case["distinct"]:
                    errors[date].append(losses)
        result = report[panel]
        independent_loss = np.array([np.mean(group, axis=0) for group in errors.values()]).mean(axis=0)
        largest = max(largest, np.max(np.abs(independent_loss - result["main"]["loss"])))
        if sum(map(len, errors.values())) != result["main"]["n"]:
            raise AssertionError(f"{panel} main denominator")
        boundary = [case for case in members if case["extra"] and case["a_distance"] == .02]
        counts = {"scored": sum(case["truth"] is not None for case in boundary),
                  "censored": sum(case["truth"] is None for case in boundary)}
        if counts != result["boundary"]:
            raise AssertionError((panel, "boundary counts", counts, result["boundary"]))
        primary_cases = {row: case["forecasts"][panel]["rotation"]
                         for row, case in observed.items()
                         if "rotation" in case["forecasts"].get(panel, {})}
        largest = max(largest,
                      verify_rotation(members, forecasts, result["rotated"], False, primary_cases),
                      verify_rotation(members, forecasts, result["rotated_above"], True, None))
        print(f"{panel}: {len(pool)} scoreable, {sum(map(len, errors.values()))} distinguishing extra turns, "
              f"{len(errors)} dates; MSE " + " / ".join(f"{loss:.9f}" for loss in independent_loss))
        print(f"  RMS = 0.02: {counts['scored']} scored, {counts['censored']} censored extra turns")
        for name, label in (("rotated", ">="), ("rotated_above", ">")):
            rotation = result[name]
            for rec, count in rotation["by_rec"].items():
                print(f"  RMS {label} 0.02, {rec}: {count['scored']} scored, {count['censored']} censored")
        censored = [case for case in members if case["truth"] is None]
        print(f"  First marked start retained in {sum(case['target'] is not None for case in censored)}"
              f"/{len(censored)} censored issues")
    if largest > 1e-10:
        raise AssertionError(f"prediction or score mismatch: {largest}")
    print(f"maximum absolute prediction or loss discrepancy: {largest:.3g}")


def main(path):
    scorer = runpy.run_path(str(Path(__file__).with_name("score.py")))
    groups, _ = scorer["input_calls"](path)
    report, cases = scorer["evaluate"](groups)
    rows = inventory(path)
    verify_issues(rows, cases["issues"], "primary")
    verify_scores(rows, {c["row"]: c for c in cases["issues"]}, report["primary"])
    for label, guard, lead in (("4ms", ".004", ".25"), ("500ms", ".002", ".50")):
        alternate = inventory(path, Decimal(guard), Decimal(lead))
        issues, _ = scorer["opportunities"](groups, guard=float(guard), minimum_lead=float(lead))
        observed = [vars(issue) for issue in issues]
        for item, issue in zip(observed, issues):
            item["distinct"] = issue.distinct
        verify_issues(alternate, observed, label)
    print(f"PASS: {len(rows)} primary issue windows and target decisions; both timing sensitivities")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
