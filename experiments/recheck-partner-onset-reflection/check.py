"""Independently rebuild S01 opportunities and check the archived predictions."""

import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
import io
import json
from math import isclose, log, log1p
import os
from pathlib import Path

for setting in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[setting] = "1"
import numpy as np

PINS = {
    "sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119a": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
    "sw090a": "2015-03-31",
}
DROPPED = {"sw061b00", "sw061b002_14375", "sw085a001_1109", "sw085a002_9376"}


def verify_source(source):
    data = source.read_bytes()
    if sha256(data).hexdigest() != "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2":
        raise ValueError("S01 digest mismatch")
    files, inventory, broken = defaultdict(dict), Counter(), set()
    tab = list(csv.reader(io.StringIO(data.decode("utf-8-sig"))))
    column = {name: j for j, name in enumerate(tab[0])}
    for row_id, row in enumerate(tab[1:], start=1):
        rec = row[column["REC"]]
        if rec[:6] not in PINS:
            inventory["unstudied_or_noncanonical_tag"] += 1
            continue
        if rec in DROPPED:
            inventory["excluded_rec"] += 1
            continue
        try:
            tick = Fraction(row[column["TsTo"]])
        except (ValueError, ZeroDivisionError):
            inventory["invalid_start"] += 1
            broken.add(rec)
            continue
        try:
            clicks, label = int(row[column["nClicks"]]), int(row[column["Whale"]])
            intervals = tuple(Fraction(row[column[f"ICI{j}"]]) for j in range(1, clicks))
            if clicks < 2 or label < 1 or min(intervals) <= 0:
                raise ValueError
        except (ValueError, ZeroDivisionError, KeyError):
            files[rec][row_id] = (tick, None, None, None)
            inventory["malformed_call"] += 1
        else:
            files[rec][row_id] = (tick, tick + sum(intervals), label, clicks)
    for rec in broken:
        inventory["rows_in_invalid_start_rec"] += len(files.pop(rec, ()))
    return files, dict(inventory)


def closest(keys, ticks, band, reverse=False):
    ordered = sorted(keys, key=ticks.__getitem__, reverse=not reverse)
    if not ordered:
        return None
    if len(ordered) > 1 and abs(ticks[ordered[0]]-ticks[ordered[1]]) <= band:
        return None
    return ordered[0]


def rebuild(rec, rows, band):
    ticks = {i: values[0] for i, values in rows.items()}
    malformed = {i for i, values in rows.items() if values[1] is None}
    finite = set(rows) - malformed
    for anchor in sorted(finite):
        a, end, role, clicks = rows[anchor]
        delta = {key: tick-a for key, tick in ticks.items() if key != anchor}
        earlier = {i for i in delta if delta[i] < 0}
        later = set(delta)-earlier
        bad = tuple(delta[i] for i in malformed)
        if end >= a+2 or any(-62 <= age <= 2 for age in bad):
            continue
        if any(0 <= delta[i] <= 2 for i in later if i in finite):
            continue
        if any(rows[i][1] > a for i in earlier & finite):
            continue
        if band and (
            abs(end-a-2) <= band
            or any(min(abs(d+62), abs(d-2)) <= band for d in bad)
            or any(min(abs(delta[i]), abs(delta[i]-2), abs(rows[i][1]-a)) <= band
                   for i in finite if i != anchor)
        ):
            continue
        prior = earlier & finite
        caller = {i for i in prior if rows[i][2] == role}
        other = prior - caller
        same_count = {i for i in caller if rows[i][3] == clicks}
        if band and (any(abs(delta[i]+10) <= band for i in other)
                     or any(abs(delta[i]+60) <= band for i in same_count)):
            continue
        select_b = closest((i for i in other if delta[i] >= -10 and rows[i][1] < a), ticks, band)
        ref = closest((i for i in same_count if delta[i] >= -60 and rows[i][1] < a), ticks, band)
        if select_b is None or ref is None:
            continue
        b = rows[select_b][2]
        role_b = {i for i in finite if rows[i][2] == b}
        b_prior = role_b & prior
        if closest(b_prior, ticks, band) != select_b:
            continue
        if band and any(abs(delta[i]+60) <= band for i in b_prior-{select_b}):
            continue
        previous_choices = {i for i in b_prior-{select_b} if delta[i] >= -60}
        previous = closest(previous_choices, ticks, band)
        if previous_choices and previous is None:
            continue
        if band and any(abs(delta[i]+30) <= band for i in prior):
            continue
        recent = {i for i in prior if delta[i] >= -30}
        n_a, n_b = len(recent & caller), len(recent & b_prior)
        n_other = len(recent) - n_a - n_b
        span, span_ref = end-a, rows[ref][1]-ticks[ref]
        if band and min(span, span_ref) <= band:
            continue
        if band and any(abs(delta[i]-10) <= band for i in role_b):
            continue
        target = closest((i for i in later & role_b if 2 < delta[i] <= 10), ticks, band, reverse=True)
        if target is None:
            continue
        if any(Fraction(2) < age <= delta[target] for age in bad):
            continue
        if band and any(abs(age-delta[target]) <= band for age in bad):
            continue
        strict = closest(earlier, ticks, band) == select_b and closest(later, ticks, band, reverse=True) == target
        x = [
            log(span_ref), log(clicks), log(-delta[ref]), log(-delta[select_b]),
            log1p(ticks[select_b]-ticks[previous]) if previous else 0.0, float(previous is None),
            log1p(n_a), log1p(n_b), log1p(n_other), float(b == 1), log(span/span_ref),
        ]
        yield anchor, {
            "rec": rec, "date": PINS[rec[:6]], "b": b, "a": anchor, "prior": select_b,
            "target": target, "reference": ref, "previous": previous, "strict": strict, "x": x,
            "y": log(delta[target]), "lag": float(delta[target]), "duration": float(span),
            "ref_duration": float(span_ref),
        }


def recount(files, band):
    direct, reflected = {}, {}
    for rec, rows in files.items():
        direct.update(rebuild(rec, rows, band))
        if all(end is not None for _, end, _, _ in rows.values()):
            backwards = {i: (-end, -start, role, n)
                         for i, (start, end, role, n) in rows.items()}
            reflected.update(rebuild(rec, backwards, band))
    common = sorted(
        i for i in direct.keys() & reflected.keys()
        if direct[i]["strict"] and reflected[i]["strict"]
        and direct[i]["b"] == reflected[i]["b"]
        and direct[i]["prior"] == reflected[i]["target"]
        and direct[i]["target"] == reflected[i]["prior"]
    )
    return direct, reflected, common


def close(actual, expected):
    if isinstance(actual, float) or isinstance(expected, float):
        assert isclose(actual, expected, abs_tol=1e-10, rel_tol=1e-10), (actual, expected)
    elif isinstance(actual, dict):
        assert actual.keys() == expected.keys(), (actual.keys(), expected.keys())
        for name in actual:
            close(actual[name], expected[name])
    elif isinstance(actual, (list, tuple)):
        assert len(actual) == len(expected), (len(actual), len(expected))
        for first, second in zip(actual, expected):
            close(first, second)
    else:
        assert actual == expected, (actual, expected)


def verification_fit(cases, stored, removed=None):
    groups = defaultdict(list)
    for c in cases:
        if c["date"] != removed:
            groups[c["date"]].append(c)
    close(dict((date, len(rows)) for date, rows in groups.items()), stored["counts_before_min"])
    dates = sorted(date for date, rows in groups.items() if len(rows) >= 5)
    n = sum(map(len, (groups[d] for d in dates)))
    close(n, stored["n"])
    close(dates, stored["eligible_dates"])
    if n < 60 or len(dates) < 4:
        assert "predictions" not in stored
        return 0
    for held in dates:
        training = [(c, 1/((len(dates)-1)*len(groups[day])))
                    for day in dates if day != held for c in groups[day]]
        x, y, weights = (np.asarray(values) for values in zip(*(
            (c["x"], c["y"], weight) for c, weight in training
        )))
        center = np.sum(x*weights[:, None], axis=0)
        scaled = x-center
        scale = np.linalg.norm(scaled*np.sqrt(weights[:, None]), axis=0)
        constant = np.max(x, axis=0) == np.min(x, axis=0)
        scale[constant] = 1
        u = scaled/scale
        u[:, constant] = 0
        actual = np.asarray([c["x"] for c in groups[held]])
        v = (actual-center)/scale
        v[:, constant] = 0
        guesses = []
        for m in (u.shape[1]-1, u.shape[1]):
            design = np.c_[np.ones(len(x)), u[:, :m]]
            penalized = np.vstack((design * np.sqrt(weights)[:, None],
                                   np.c_[np.zeros(m), .1*np.eye(m)]))
            coef = np.linalg.lstsq(penalized, np.r_[y*np.sqrt(weights), np.zeros(m)], rcond=None)[0]
            guesses.append(coef[0]+v[:, :m] @ coef[1:])
        actual_y = np.asarray([c["y"] for c in groups[held]])
        close([float(np.mean((guess-actual_y)**2)) for guess in guesses], stored["losses"][held])
        for case, prediction in zip(groups[held], zip(*guesses)):
            close(list(prediction), stored["predictions"][str(case["a"])])
        close(float(coef[-1]), stored["coefficients"][held])
    mse = np.mean(list(stored["losses"].values()), axis=0)
    close(mse.tolist(), stored["mse"])
    close(float(100*(1-mse[1]/mse[0])) if mse[0] > 0 else None, stored["gain"])
    return n


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("case_path", nargs="?", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    if (args.case_path is None) == (args.cases is None):
        parser.error("supply exactly one case path, positional or --cases")
    args.cases = args.cases or args.case_path
    files, inventory = verify_source(args.csv)
    reference = json.loads(args.cases.read_text(encoding="utf-8"))
    close(inventory, reference["source_exclusions"])
    for label, band in (("nominal", Fraction(0)), ("guarded", Fraction(1, 25))):
        direct, reflected, common = recount(files, band)
        record = reference[label]
        for name, cases in (("forward", direct), ("reflected", reflected)):
            close({str(i): case for i, case in cases.items()}, record["panels"][name])
        close(common, record["common"])
        summary = record["summary"]
        omitted = summary["omitted_date"]
        direct_strict = [direct[i] for i in common]
        mirror_strict = [reflected[i] for i in common]
        forecasts = sum(verification_fit(rows, summary[name], removed) for rows, name, removed in (
            (direct_strict, "forward", None), (mirror_strict, "reflected", None),
            (list(direct.values()), "broad", None), (direct_strict, "forward_omitted", omitted),
            (mirror_strict, "reflected_omitted", omitted),
            (list(direct.values()), "broad_omitted", summary["broad_omitted_date"]),
        ))
        print(f"{label}: verified {len(direct)}/{len(reflected)} orientation cases, "
              f"{len(common)} matched anchors and {forecasts} model comparisons")


if __name__ == "__main__":
    main()
