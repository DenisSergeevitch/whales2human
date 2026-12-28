"""Score the registered S01 timing contrast and write its private case ledger."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import hashlib
import io
import json
from math import factorial, log, log1p
import os
from pathlib import Path

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"
import numpy as np

DIGEST = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
TAG_DATE = dict(zip(
    "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split(),
    "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split(),
))
EXCLUDED_RECS = {"sw061b00", "sw061b002_14375", "sw085a001_1109", "sw085a002_9376"}
MARGIN = Decimal(".04")


@dataclass(frozen=True)
class Call:
    key: int
    rec: str
    start: Decimal
    end: Decimal | None
    role: int | None
    count: int | None

    def reflected(self):
        return Call(self.key, self.rec, -self.end, -self.start, self.role, self.count)


def read(path):
    payload = path.read_bytes()
    if hashlib.sha256(payload).hexdigest() != DIGEST:
        raise ValueError("S01 digest mismatch")
    recordings, excluded, invalid_recs = defaultdict(list), Counter(), set()
    for key, raw in enumerate(csv.DictReader(io.StringIO(payload.decode("utf-8-sig"))), 1):
        rec = raw["REC"]
        if rec[:6] not in TAG_DATE or rec in EXCLUDED_RECS:
            excluded["unstudied_or_noncanonical_tag" if rec[:6] not in TAG_DATE
                     else "excluded_rec"] += 1
            continue
        try:
            start = Decimal(raw["TsTo"])
            if not start.is_finite():
                raise ValueError
        except (ValueError, InvalidOperation):
            invalid_recs.add(rec)
            excluded["invalid_start"] += 1
            continue
        try:
            role, count = int(raw["Whale"]), int(raw["nClicks"])
            gaps = [Decimal(raw[f"ICI{i}"]) for i in range(1, count)]
            if role <= 0 or count < 2 or any(not g.is_finite() or g <= 0 for g in gaps):
                raise ValueError
            end = start + sum(gaps)
        except (ValueError, InvalidOperation, KeyError):
            role = count = end = None
            excluded["malformed_call"] += 1
        recordings[rec].append(Call(key, rec, start, end, role, count))
    for rec in invalid_recs:
        excluded["rows_in_invalid_start_rec"] += len(recordings.pop(rec, ()))
    return recordings, excluded


class Unusable(Exception):
    pass


def reject(condition, reason):
    if condition:
        raise Unusable(reason)


def allowance(delta, boundary, margin):
    if margin and abs(delta - boundary) <= margin:
        raise Unusable("clock_boundary")


def latest(candidates, missing, margin, *, first=False):
    reject(not candidates, missing)
    result = (min if first else max)(candidates, key=lambda c: c.start)
    for other in candidates:
        if other.key == result.key:
            continue
        reject(other.start == result.start, "tied_history")
        allowance(abs(result.start - other.start), 0, margin)
    return result


def issue(anchor, calls, margin):
    reject(anchor.end is None, "invalid_anchor")
    a = anchor.start
    decision = a + 2
    duration = anchor.end - a
    allowance(duration, 2, margin)
    reject(anchor.end >= decision, "anchor_in_progress")
    others = [c for c in calls if c.key != anchor.key]
    for c in others:
        if c.end is None:
            allowance(c.start - a, -62, margin)
            allowance(c.start - a, 2, margin)
            reject(a-62 <= c.start <= decision, "malformed_prefix")
            continue
        allowance(c.start - a, 0, margin)
        allowance(c.start - a, 2, margin)
        reject(c.start == a, "tied_anchor")
        reject(a < c.start <= decision, "started_before_decision")
        allowance(c.end - a, 0, margin)
        reject(c.start < a and c.end > a, "anchor_overlap")
    prior = [c for c in others if c.end is not None and c.start < a]
    potential = []
    references = []
    for c in prior:
        age = a - c.start
        if c.role != anchor.role:
            allowance(age, 10, margin)
        if c.role != anchor.role and age <= 10 and c.end < a:
            potential.append(c)
        if c.role == anchor.role and c.count == anchor.count:
            allowance(age, 60, margin)
            if age <= 60 and c.end < a:
                references.append(c)
    partner = latest(potential, "no_nominated_partner", margin)
    own = [c for c in prior if c.role == partner.role]
    reject(latest(own, "no_partner_history", margin) != partner, "later_partner_mark")
    reference = latest(references, "no_same_count_reference", margin)
    b_previous = []
    for c in own:
        if c.key == partner.key:
            continue
        allowance(a-c.start, 60, margin)
        if a-c.start <= 60:
            b_previous.append(c)
    previous = latest(b_previous, "no_previous", margin) if b_previous else None
    counts = [0, 0, 0]
    for c in prior:
        allowance(a-c.start, 30, margin)
        if a-c.start <= 30:
            i = 0 if c.role == anchor.role else 1 if c.role == partner.role else 2
            counts[i] += 1
    ref_duration = reference.end - reference.start
    if margin:
        reject(min(duration, ref_duration) <= margin, "unbounded_duration")
    x = [
        log(ref_duration), log(anchor.count), log(a-reference.start), log(a-partner.start),
        log1p(partner.start-previous.start) if previous else 0.0, float(previous is None),
        *(log1p(value) for value in counts), float(partner.role == 1),
        log(duration/ref_duration),
    ]
    return partner, reference, previous, x


def measure(anchor, calls, margin, issued):
    b, reference, previous, x = issued
    a = anchor.start
    candidates = []
    for c in calls:
        if c.role == b.role:
            allowance(c.start-a, 10, margin)
            if a+2 < c.start <= a+10:
                candidates.append(c)
    reject(not candidates, "no_marked_return")
    target = latest(candidates, "no_marked_return", margin, first=True)
    for c in calls:
        if c.end is None:
            allowance(c.start-target.start, 0, margin)
            reject(a+2 < c.start <= target.start, "malformed_followup")
    prior_all = [c for c in calls if c.start < a]
    after_all = [c for c in calls if c.start > a]
    in_strict = False
    try:
        prior_edge = latest(prior_all, "no_left_edge", margin)
        after_edge = latest(after_all, "no_right_edge", margin, first=True)
        in_strict = prior_edge.key == b.key and after_edge.key == target.key
    except Unusable:
        pass
    case = {
        "a": anchor.key, "rec": anchor.rec, "date": TAG_DATE[anchor.rec[:6]],
        "b": b.role, "prior": b.key, "target": target.key, "reference": reference.key,
        "previous": previous.key if previous else None, "strict": in_strict,
        "x": x, "y": log(target.start-a), "lag": float(target.start-a),
        "duration": float(anchor.end-a), "ref_duration": float(reference.end-reference.start),
    }
    return case


def collect(recordings, margin):
    rejected = defaultdict(list)
    panels = {"forward": {}, "reflected": {}}
    issued_counts = {direction: Counter() for direction in panels}
    for rec, rows in sorted(recordings.items()):
        for direction in panels:
            if direction == "reflected" and any(c.end is None for c in rows):
                rejected[f"{direction}/malformed_rec"].extend(c.key for c in rows)
                continue
            calls = rows if direction == "forward" else [c.reflected() for c in rows]
            for anchor in calls:
                try:
                    issued = issue(anchor, calls, margin)
                    issued_counts[direction][TAG_DATE[rec[:6]]] += 1
                    if direction == "forward":
                        # Removing all later marks preserves even forecasts without a target.
                        pruned = [row for row in calls if row.start <= anchor.start+2]
                        assert issue(anchor, pruned, margin) == issued
                    case = measure(anchor, calls, margin, issued)
                except Unusable as exc:
                    rejected[f"{direction}/{exc}"].append(anchor.key)
                    continue
                panels[direction][anchor.key] = case
                if not case["strict"]:
                    rejected[f"{direction}/strict_adjacency"].append(anchor.key)
    forward, reflected = panels["forward"], panels["reflected"]
    common = []
    for key, f in forward.items():
        if not f["strict"]:
            continue
        r = reflected.get(key)
        if not r or not r["strict"] or (f["b"], f["prior"], f["target"]) != (
            r["b"], r["target"], r["prior"]
        ):
            rejected["paired/no_mirror"].append(key)
            continue
        common.append(key)
    return panels, sorted(common), rejected, issued_counts


def evaluate(cases, omit=None):
    groups = Counter(c["date"] for c in cases if c["date"] != omit)
    keep = {date for date, n in groups.items() if n >= 5}
    rows = sorted((c for c in cases if c["date"] in keep), key=lambda c: c["a"])
    counts = dict(sorted(groups.items()))
    result = {"counts_before_min": counts, "eligible_dates": sorted(keep), "n": len(rows)}
    if len(rows) < 60 or len(keep) < 4:
        return result
    x = np.array([row["x"] for row in rows])
    y = np.array([row["y"] for row in rows])
    dates = np.array([row["date"] for row in rows])
    losses, predictions, coefficients = {}, {}, {}
    for date in sorted(keep):
        test = dates == date
        weight = np.array([1 / (len(keep)-1) / groups[d] for d in dates[~test]])
        center = np.average(x[~test], axis=0, weights=weight)
        spread = np.sqrt(np.average((x[~test]-center)**2, axis=0, weights=weight))
        spread[np.ptp(x[~test], axis=0) == 0] = np.inf
        z = np.column_stack((np.ones(len(x)), (x-center)/spread))
        estimates = []
        for design in (z[:, :-1], z):
            train = design[~test]
            penalty = np.eye(train.shape[1]) * .01
            penalty[0, 0] = 0.0
            beta = np.linalg.solve(train.T @ (weight[:, None]*train)+penalty,
                                   train.T @ (weight*y[~test]))
            estimates.append(design[test] @ beta)
        coefficients[date] = float(beta[-1])
        losses[date] = [float(np.mean((estimate-y[test])**2)) for estimate in estimates]
        predictions.update({str(rows[i]["a"]): [float(v) for v in pred]
                            for i, pred in zip(np.flatnonzero(test), zip(*estimates))})
    means = np.mean(list(losses.values()), axis=0).tolist()
    result.update(losses=losses, mse=means, gain=gain(means),
                  coefficients=coefficients, predictions=predictions)
    return result


def gain(losses):
    return 100*(losses[0]-losses[1])/losses[0] if losses[0] > 0 else None


def multiplicities(total, parts):
    if parts == 1:
        yield (total,)
    else:
        for head in range(total+1):
            for tail in multiplicities(total-head, parts-1):
                yield (head, *tail)


def interval(forward, mirror):
    dates = sorted(forward["losses"])
    n = len(dates)
    samples = [[], [], []]
    for counts in multiplicities(n, n):
        weight = factorial(n)
        for count in counts:
            weight //= factorial(count)
        gains = [
            gain([sum(count*run["losses"][date][j] for date, count in zip(dates, counts))/n
                  for j in range(2)])
            for run in (forward, mirror)
        ]
        if None in gains:
            return None
        for sample, value in zip(samples, [*gains, gains[0]-gains[1]]):
            sample.append((value, weight))
    def quantiles(sample):
        values, weights = zip(*sorted(sample))
        cdf = np.cumsum(weights)
        return [float(values[np.searchsorted(cdf, 1+round(q*(n**n-1)))])
                for q in (.025, .975)]
    return [quantiles(sample) for sample in samples]


def summarize(panels, common, rejected, issued_counts):
    forward = [panels["forward"][k] for k in common]
    mirror = [panels["reflected"][k] for k in common]
    broad = list(panels["forward"].values())
    f, r, b = evaluate(forward), evaluate(mirror), evaluate(broad)
    eligible = f["eligible_dates"]
    top = min(eligible, key=lambda d: (-f["counts_before_min"][d], d)) if eligible else None
    f_drop, r_drop = evaluate(forward, top), evaluate(mirror, top)
    # Post-score leverage diagnostic for the descriptive panel only.
    broad_top = min(b["eligible_dates"], key=lambda d: (-b["counts_before_min"][d], d)) if b["eligible_dates"] else None
    broad_drop = evaluate(broad, broad_top)
    def contrast(a, b):
        if a.get("gain") is None or b.get("gain") is None:
            return None
        return a["gain"]-b["gain"]
    d, d_drop = contrast(f, r), contrast(f_drop, r_drop)
    verdict = "inconclusive"
    if d is not None and (f["gain"] <= 0 or d <= 0):
        verdict = "fails directional forecast"
    elif d is not None and d_drop is not None and min(d, d_drop, f["gain"], f_drop["gain"]) >= 2:
        if all(v > 0 for run in (f, f_drop) for v in run["coefficients"].values()):
            verdict = "supports archive contrast"
    def error_bounds(rows):
        delta = float(MARGIN)
        if not rows or any(min(c["duration"], c["ref_duration"], c["lag"]) <= delta for c in rows):
            return None
        return {
            "outcome_log_radius": max(log(c["lag"]/(c["lag"]-delta)) for c in rows),
            "innovation_log_radius": max(
                max(log((c["duration"]+delta)/c["duration"]*c["ref_duration"]/(c["ref_duration"]-delta)),
                    log(c["duration"]/(c["duration"]-delta)*(c["ref_duration"]+delta)/c["ref_duration"]))
                for c in rows
            ),
        }
    return {
        "forward": f, "reflected": r, "broad": b, "omitted_date": top,
        "forward_omitted": f_drop, "reflected_omitted": r_drop,
        "broad_omitted_date": broad_top, "broad_omitted": broad_drop,
        "contrast": d, "contrast_omitted": d_drop, "verdict": verdict,
        "interval": interval(f, r) if d is not None else None,
        "rejection_counts": {k: len(v) for k, v in sorted(rejected.items())},
        "issued_counts": issued_counts,
        "broad_without_strict_adjacency": sum(not c["strict"] for c in broad),
        "bounds": {k: error_bounds(cases) for k, cases in
                   (("forward", forward), ("reflected", mirror), ("broad", broad))},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("case_path", nargs="?", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    if (args.case_path is None) == (args.cases is None):
        parser.error("supply exactly one case path, positional or --cases")
    args.cases = args.cases or args.case_path
    recs, initial = read(args.csv)
    full = {"source_exclusions": initial}
    compact = {"source_exclusions": initial}
    for name, margin in (("nominal", Decimal(0)), ("guarded", MARGIN)):
        panels, common, rejected, issued_counts = collect(recs, margin)
        summary = summarize(panels, common, rejected, issued_counts)
        full[name] = {"panels": panels, "common": common, "rejected": rejected, "summary": summary}
        compact[name] = {
            k: {key: val for key, val in v.items() if key != "predictions"}
            if isinstance(v, dict) and "predictions" in v else v
            for k, v in summary.items()
        }
    args.cases.write_text(json.dumps(full, sort_keys=True, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(compact, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
