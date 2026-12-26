"""Independent source-locator and probability check for T-3014."""

import os

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import csv
from hashlib import sha256
from math import fsum, isfinite, log, sqrt
from pathlib import Path
from statistics import mean
import sys

import rdata


PIN = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
ENCOUNTERS = {"241": ("241a", "241b"), "244": ("244a", "245a"),
              "255": ("255b", "255c"), "259": ("259a", "259b")}
ORDER = "PDTN"


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def extract(path):
    require(sha256(path.read_bytes()).hexdigest() == PIN, "input digest")
    data = rdata.read_rda(path)
    traces = {}
    sessions = {}
    names = {name for pair in ENCOUNTERS.values() for name in pair}
    for locator, entry in enumerate(data["mtab"].itertuples(index=False), 1):
        name = entry.ind[5:]
        if name not in names:
            continue
        stamp = round(entry.datetime)
        trace = traces.setdefault(name, {})
        require(stamp not in trace, "duplicate UTC minute")
        baseline = data["fitBool_baseline"][locator-1] == 1 and entry.TS == 0
        trace[stamp] = (float(entry.depth_first), float(entry.fluken),
                        float(entry.BUZZ_pres), baseline, locator)
        if entry.SEL_max_incr > 0 or entry.NS == 1:
            sessions[name] = min(sessions.get(name, stamp), stamp)
    return traces, sessions


def usable(row):
    return row[3] and isfinite(row[1]) and row[1] >= 0 and row[2] in (0, 1)


def past(trace, end, stop):
    times = range(end-300, end+1, 60)
    if end >= stop or any(t not in trace for t in times):
        return None
    window = [trace[t] for t in times]
    if (not all(isfinite(row[0]) for row in window) or not window[-1][3]
            or not all(usable(row) for row in window[:-1])):
        return None
    return tuple(zip(*window))


def earlier_floor(history):
    if history is None:
        return None
    depth, strokes, *_ = history
    floor, last = strokes[-3:-1]
    return floor if depth[-1] >= 100 and 0 < floor <= last else None


def finish(trace, start, stop, floor):
    times = (start, start+60)
    if start+120 > stop or any(t not in trace or not usable(trace[t]) for t in times):
        return ""
    pursuits = [t for t in times if trace[t][2] == 1]
    drops = [t for t in times if trace[t][1] < floor]
    if not pursuits and not drops:
        return "N"
    first_pursuit = min(pursuits, default=float("inf"))
    first_drop = min(drops, default=float("inf"))
    if first_pursuit == first_drop:
        return "T"
    return "P" if first_pursuit < first_drop else "D"


def steps(sequence):
    return [sequence[i+1] - sequence[i] for i in range(5)]


def rebuild(traces, sessions):
    decisions = []
    for group, pair in ENCOUNTERS.items():
        stop = min(sessions.get(name, float("inf")) for name in pair)
        for sender, receiver in (pair, pair[::-1]):
            a, b = traces[sender], traces[receiver]
            for t in sorted(b):
                b_history = past(b, t, stop)
                floor = earlier_floor(b_history)
                if floor is None:
                    continue
                latest = [u for u in range(t-89, t-29) if u in a]
                if not latest:
                    continue
                u = max(latest)
                a_history = past(a, u, stop)
                if a_history is None:
                    continue
                az, ast, ab, _, ai = a_history
                if az[-1] < 100 or ab[-4] != 0 or ab[-3] != 0:
                    continue
                bz, bst, bb, _, bi = b_history
                s = max((stamp for stamp in b if stamp <= u-180), default=None)
                lead = ""
                if s is not None:
                    old_floor = earlier_floor(past(b, s, stop))
                    if old_floor is not None:
                        lead = finish(b, s, stop, old_floor)
                key = (group, sender, receiver, int(ai[-2]), int(bi[-1]))
                fields = (int(ab[-2]), finish(b, t, stop, floor), lead)
                features = (*bst[:-1], *ast[:-1], *bb[:-1], *ab[:-2], bz[-1], az[-1],
                            *steps(bz), *steps(az), az[-1] - bz[-1], t - u)
                decisions.append((key, fields, features, t))
    return decisions


def verify(path, case_path):
    with case_path.open(newline="", encoding="utf-8") as stream:
        reported = {}
        for row in csv.DictReader(stream):
            key = (row["group"], row["sender"], row["receiver"],
                   int(row["cue_row"]), int(row["issue_row"]))
            require(key not in reported, "duplicate scorer case")
            reported[key] = row
    traces, sessions = extract(path)
    cases = rebuild(traces, sessions)
    require(len(cases) == len(reported), "issued count differs")
    biggest_difference = 0.0
    for group in ENCOUNTERS:
        held = [case for case in cases if case[0][0] == group]
        train = [case for case in cases if case[0][0] != group and case[1][1]]
        columns = list(zip(*(case[2] for case in train)))
        centers = [mean(col) for col in columns]
        scales = [sqrt(mean((x-center)**2 for x in col)) or 1
                  for col, center in zip(columns, centers)]
        bank = {g: [case for case in train if case[0][0] == g] for g in ENCOUNTERS if g != group}
        loss = []
        by_cue = [0, 0]
        for key, fields, features, _ in held:
            cue, label, lead = fields
            row = reported.pop(key)
            require((int(row["cue"]), row["label"], row["lead"]) == fields,
                    "source labels or coverage disagree")
            parts = []
            for rows in bank.values():
                neighbors = sorted(rows, key=lambda r: (
                    fsum(((x-y)/sd)**2 for x, y, sd in zip(features, r[2], scales)),
                    r[0][2], r[3], r[0][4]))[:40]
                counts = [sum(item[1][1] == code for item in neighbors) for code in ORDER]
                probs = [(count+0.5)/(len(neighbors)+2) for count in counts]
                expected_cue = (sum(item[1][0] for item in neighbors)+0.5)/(len(neighbors)+1)
                parts.append((*probs, expected_cue))
            p, d, tie, neither, q = map(mean, zip(*parts))
            base = (p, d, tie, neither)
            tilt = 1.25 ** (cue-q)
            weights = (p*tilt, d/tilt, tie, neither)
            updated = [weight / fsum(weights) for weight in weights]
            for name, values in (("C", base), ("F", updated)):
                for code, value in zip(ORDER, values):
                    difference = abs(float(row[f"{name}_{code}"]) - value)
                    biggest_difference = max(biggest_difference, difference)
            if label:
                category = ORDER.index(label)
                expect_miss = int(updated[category] < base[category])
                require(int(row["loss_increased"]) == expect_miss, "loss direction disagrees")
                by_cue[cue] += 1
                loss.append(log(updated[category] / base[category]))
        print(group, "cue counts", by_cue, "saving", f"{mean(loss):+.9f}")
    require(not reported, "some scorer rows were not verified")
    require(biggest_difference < 1e-10, "probability mismatch")
    print(f"Independent check: {len(cases)} issued opportunities, max probability difference {biggest_difference:.3g}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: check.py Supplementary_data.Rdata private-cases.csv")
    verify(Path(sys.argv[1]), Path(sys.argv[2]))
