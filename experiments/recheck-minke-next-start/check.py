"""Recount from the pinned inputs with exhaustive joins and coordinate fitting."""
from ast import Assign, literal_eval, parse
from collections import Counter
from csv import DictReader
from datetime import datetime
from fractions import Fraction
from hashlib import sha1
from itertools import combinations
import json
from math import isclose, sqrt
from pathlib import Path
from statistics import fmean, median
from subprocess import check_output
import sys

REVISION = "8f90e2d502a94403471a2b97830e937c86f29dc1"
LIMIT = 30000


def read_blob(filename, expected):
    content = check_output(["git", "cat-file", "blob", f"{REVISION}:experiments/lunge-step/{filename}"])
    header = ("blob %d\0" % len(content)).encode()
    if sha1(header + content).hexdigest() != expected:
        raise ValueError(filename)
    return content.decode("utf-8")


def read_inputs():
    data = read_blob("dives.csv", "94480e269911179ad7ebdf7aed3b5aa806d99cb5")
    provenance = read_blob("rows.py", "1f5285c8fe4b0dfc1b36696b3461fe3b47a647c0")
    records = {}
    for row in DictReader(data.splitlines()[1:]):
        origin = int(Fraction(row["record_start"]) * 86400000 + Fraction(1, 2))
        edges = tuple(origin + int(Fraction(row[key]) * 1000 + Fraction(1, 2))
                      for key in ("start_s", "end_s"))
        records.setdefault(row["tag"], []).append(edges)
    fields = {}
    for node in parse(provenance).body:
        if isinstance(node, Assign):
            name = getattr(node.targets[0], "id", None)
            if name == "EVENTS":
                fields[name] = literal_eval(node.value)
            if name == "GROUP":
                fields[name] = dict((pair.arg, literal_eval(pair.value)) for pair in node.value.keywords)
    events = []
    for label, date, minutes, keys in fields["EVENTS"]:
        timestamp = datetime.fromisoformat(date)
        epoch = datetime.fromordinal(1)
        begin = (367 * 86400 + int((timestamp - epoch).total_seconds())) * 1000
        events.append((begin, label, begin + 60000 * minutes, fields["GROUP"][label],
                       sorted(keys.split())))
    return records, sorted(events)


def histories(timeline, index, begin):
    recent = timeline[max(index - 3, 0):index + 1]
    if len(recent) != 4 or recent[0][0] < begin:
        return None
    return tuple(median(recent[k + 1][0] - recent[k][edge] for k in range(3)) for edge in (0, 1))


def reconstruct(records, events, offset):
    samples = {g: [] for g in "123456"}
    tallies, dedup = {}, set()
    for begin, label, end, group, whales in events:
        tallies[label] = c = Counter()
        offered, issued, retained = set(), set(), set()
        for a, b in combinations(whales, 2):
            pair = a, b
            tagged = [records[a], [(s + offset, e + offset) for s, e in records[b]]]
            window = [{i: edges for i, edges in enumerate(track) if begin <= edges[0] <= end}
                      for track in tagged]
            graph = [(i, j) for i, (s, _) in window[0].items()
                     for j, (u, _) in window[1].items() if abs(u - s) <= LIMIT]
            degrees = [Counter(ij[k] for ij in graph) for k in (0, 1)]
            valid = []
            for i, j in graph:
                si, ei = window[0][i]
                sj, ej = window[1][j]
                tm = max(ei, ej)
                row_key = (group, a, b, i, j)
                c["candidate"] += 1
                offered.add(pair)
                follow = [track[index + 1][0] if index + 1 < len(track) else float("inf")
                          for track, index in zip(tagged, (i, j))]
                if max(si, sj) + LIMIT > tm:
                    c["matching_window_open"] += 1
                elif degrees[0][i] != 1 or degrees[1][j] != 1:
                    c["nonunique"] += 1
                elif tm > end:
                    c["outside_event"] += 1
                elif min(follow) <= tm:
                    c["already_started"] += 1
                else:
                    valid.append((si, sj, ei, ej, row_key, follow))
            for si, sj, ei, ej, row_key, follow in valid:
                lags = [(v - u, z - w) for u, v, w, z, _, _ in valid if max(w, z) < min(si, sj)]
                if row_key in dedup:
                    c["duplicate"] += 1
                    continue
                dedup.add(row_key)
                hi = histories(tagged[0], row_key[-2], begin)
                hj = histories(tagged[1], row_key[-1], begin)
                if len(lags) < 3 or hi is None or hj is None:
                    c["history"] += 1
                    continue
                c["issued"] += 1
                issued.add(pair)
                tm = max(ei, ej)
                deadline = tm + 300000
                off_event = deadline > end
                off_tag = any(deadline > track[-1][1] for track in tagged)
                if off_event or off_tag:
                    c["censored"] += 1
                    c["censored_event"] += off_event
                    c["censored_tag"] += off_tag
                    continue
                c["retained"] += 1
                retained.add(pair)
                target = int(max(follow) <= deadline and abs(follow[1] - follow[0]) <= LIMIT)
                c["positive" if target else "negative"] += 1
                start_phase, end_phase = map(median, zip(*lags[-3:]))
                start_delta, end_delta = (sj - si) - start_phase, (ej - ei) - end_phase
                cue = int((start_delta > 0 and end_delta > 0) or (start_delta < 0 and end_delta < 0))
                xi = (*hi, ei - si, tm - ei)
                xj = (*hj, ej - sj, tm - ej)
                gap = abs((ei + hi[1]) - (ej + hj[1]))
                covariates = (*xi, *xj, start_phase, end_phase, abs(start_delta), abs(end_delta), gap)
                samples[group].append((tuple(v / 1000 for v in covariates), cue, target))
        c.update(candidate_pairs=len(offered), issued_pairs=len(issued), retained_pairs=len(retained))
    return samples, tallies


def coordinate_fit(rows, weights):
    features, targets = zip(*rows)
    means, scales, units = [], [], []
    for values in zip(*features):
        center = sum(v * w for v, w in zip(values, weights))
        scale = sqrt(sum(w * (v - center) ** 2 for v, w in zip(values, weights)))
        scale = scale if len(set(values)) > 1 else 0.0
        means.append(center)
        scales.append(scale)
        units.append([(value - center) / scale if scale else 0.0 for value in values])
    intercept = sum(t * w for t, w in zip(targets, weights))
    residual = [t - intercept for t in targets]
    slopes = [0.0] * len(units)
    for _ in range(10000):
        max_step = 0.0
        for k, col in enumerate(units):
            slope = slopes[k]
            step = (sum(w * x * r for w, x, r in zip(weights, col, residual)) - 0.1 * slope) / (
                0.1 + sum(w * x * x for w, x in zip(weights, col))
            )
            slopes[k] += step
            residual = [r - step * x for r, x in zip(residual, col)]
            max_step = max(max_step, abs(step))
        if max_step < 1e-13:
            break
    else:
        raise RuntimeError("Coordinate fit did not converge")

    def forecast(x):
        pred = intercept
        for value, center, scale, slope in zip(x, means, scales, slopes):
            if scale:
                pred += slope * (value - center) / scale
        return max(0.0, min(1.0, pred))

    return forecast, slopes[-1]


def verify_scores(samples, posted):
    checked = []
    for group, cases in samples.items():
        record = posted["groups"][group]
        states = Counter((s, y) for _, s, y in cases)
        if record["support"] != [[states[s, y] for y in (0, 1)] for s in (0, 1)]:
            raise ValueError(f"Support mismatch in group {group}")
        train = [obs for g, obs in samples.items() if g != group and obs]
        pooled = [row for obs in train for row in obs]
        if not cases or len({y for _, _, y in pooled}) != 2:
            if record["baseline_brier"] is not None:
                raise ValueError(f"Unexpected score on group {group}")
            continue
        weights = [1.0 / len(train) / len(obs) for obs in train for _ in obs]
        p, _ = coordinate_fit([(x, y) for x, _, y in pooled], weights)
        q, slope = coordinate_fit([(x + (s,), y) for x, s, y in pooled], weights)
        err_a = [abs(p(x) - y) for x, _, y in cases]
        err_b = [abs(q(x + (s,)) - y) if slope > 0 else error
                 for (x, s, y), error in zip(cases, err_a)]
        vals = {"baseline_brier": fmean(a ** 2 for a in err_a),
                "order_brier": fmean(b ** 2 for b in err_b),
                "baseline_mae": fmean(err_a), "order_mae": fmean(err_b),
                "cue_coefficient": slope}
        if any(not isclose(value, record[key], rel_tol=0, abs_tol=1e-9) for key, value in vals.items()):
            raise ValueError(f"Scores disagree on group {group}: {vals} vs {record}")
        checked.append((group, vals["baseline_brier"], vals["order_brier"]))
    return checked


def main():
    records, events = read_inputs()
    reconstructed = {shift: reconstruct(records, events, shift * 1000) for shift in (0, -30, -15, 15, 30)}
    report = json.loads(check_output([sys.executable, "-I", str(Path(__file__).with_name("score.py"))]))
    for shift, (samples, counts) in reconstructed.items():
        cell = report["offsets_s"][str(shift)]
        if any(counts[event] != Counter(claimed) for event, claimed in cell["events"].items()):
            raise ValueError(f"Attrition disagrees at offset {shift}: {counts}")
        scores = verify_scores(samples, cell)
        if scores:
            brier_a = fmean(x for _, x, _ in scores)
            brier_b = fmean(y for _, _, y in scores)
            if not all(isclose(cell[k], exp, rel_tol=0, abs_tol=1e-9)
                       for k, exp in (("baseline_brier", brier_a), ("order_brier", brier_b),
                                      ("gain", brier_a - brier_b))):
                raise ValueError(f"Aggregate score mismatch at offset {shift}")
        print(f"{shift:+d} s: {sum(len(v) for v in samples.values())} retained, "
              f"{len(scores)} groups scored; attrition and scores agree")


if __name__ == "__main__":
    main()
