"""Offset the higher indexed track. Compare available and common starts."""
import csv
from collections import defaultdict
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
score = runpy.run_path(str(HERE.parent / "recheck-company-identity/score.py"))
OFFSETS = (-60, -30, 0, 30, 60)


def panel():
    cohorts = defaultdict(list)
    for group, station, prefix in score["GROUPS"]:
        witnesses = score["audit"](group, station, prefix)[2]
        if not witnesses:
            continue
        tracks = defaultdict(dict)
        for r in score["rows"](f"experiments/aeon/{prefix}tracks.csv.gz"):
            if r["station_day"][:-8] != station or r["tilt"] != "0":
                continue
            key = (r["recording"], int(r["whale"]))
            t = int(r["second"])
            if t in tracks[key]:
                raise ValueError("Repeated zero-tilt track time")
            tracks[key][t] = float(r["bearing"])
        for a, b, control in witnesses:
            i, j = sorted((int(a.whale), int(b.whale)))
            assert i < j and a.recording == b.recording
            x, y = tracks[a.recording, i], tracks[a.recording, j]
            assert x and y
            pair = (group, a.recording, i, j)
            cohorts["dev" if group == "2022" else "test"].append((pair, control, x, y))
    assert {k: len(v) for k, v in cohorts.items()} == {"dev": 29, "test": 21}
    return cohorts


def triples(x, y, d):
    times = {t for t in x if t + d in y}
    return {t: all(abs((x[s] - y[s + d] + 180) % 360 - 180) >= 15
                   for s in (t, t + 30, t + 60))
            for t in times if t + 30 in times and t + 60 in times}


def summarize(cohort, cases, d, unit):
    sets = defaultdict(set)
    for pair, control, x, y in cases:
        key = {"recording": pair[:2], "pair": pair, "witness": (pair, control)}[unit]
        sets["total"].add(key)
        zero, shift = triples(x, y, 0), triples(x, y, d)
        common = zero.keys() & shift.keys()
        for name, trial in (("zero", zero), ("shift", shift)):
            if trial:
                sets["available_" + name].add(key)
            if any(trial.values()):
                sets["pass_" + name].add(key)
            if any(trial[t] for t in common):
                sets["matched_" + name].add(key)
        if common:
            sets["common"].add(key)
    out = dict(cohort=cohort, unit=unit, seconds=d, total=len(sets["total"]),
               common=len(sets["common"]))
    for label in ("available", "pass", "matched"):
        a, b = sets[label + "_zero"], sets[label + "_shift"]
        for col, value in zip(("zero", "shift", "lost", "gained"), (a, b, a - b, b - a)):
            out[label + "_" + col] = len(value)
    return out


if __name__ == "__main__":
    rows = [summarize(k, v, d, u) for k, v in panel().items()
            for u in ("pair", "witness", "recording") for d in OFFSETS]
    with (HERE / "shift.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
