"""Independent reconstruction of the primary T-3018 scores and case ledger."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import datetime
from hashlib import sha256
from math import isfinite, log
from pathlib import Path

import numpy as np

INPUTS = [
    ("S02", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    ("S782M", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
    ("S01", "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"),
    ("S19A", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"),
]
TAG_TO_DAY = {
    "sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119a": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw091b": "2015-04-01", "sw097a": "2015-04-07",
    "sw100b": "2015-04-10", "sw115b": "2016-04-24", "sw133a": "2016-05-12",
    "sw134a": "2016-05-13",
}
TAG_REPLACEMENTS = {"sw119b": "sw119a", "sw090b": "sw090a"}
EMPTY = ("", "na", "nan", "none", "null", "#n/a")


def reconstruct(name, digest, path):
    assert sha256(path.read_bytes()).hexdigest() == digest, name
    rows, used = {}, set()
    with path.open(encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            row = {k: v.strip() for k, v in row.items() if v is not None}
            ocean = name in ("S02", "S782M")
            try:
                n = int(row["nclicks" if ocean else "nClicks"])
                if n < 3:
                    continue
                if ocean:
                    fmt = "%Y-%m-%d" if name == "S02" else "%m/%d/%Y"
                    day = datetime.strptime(row["date"], fmt).date().isoformat()
                    if name == "S02" and (row["date"] != day or int(row["year"]) != int(day[:4])):
                        continue
                    if name == "S782M" and row["codacontam"].lower() != "clean":
                        continue
                    ctx = (row["grpvar"],)
                else:
                    tag = row["REC"][:6].lower()
                    if name == "S19A":
                        if row["Focal"] not in ("1", "1.0") or tag in TAG_REPLACEMENTS.values():
                            continue
                        tag = TAG_REPLACEMENTS.get(tag, tag)
                    day = TAG_TO_DAY[tag]
                    ctx = (row["REC"], row["Whale"])
            except (ValueError, KeyError):
                continue
            raw = tuple(row.get("ICI"+str(i), "") for i in range(1, n))
            gaps = []
            for value in raw:
                try:
                    gap = float(value)
                except ValueError:
                    gap = float("nan")
                gaps.append(gap)
            valid = [isfinite(gap) and gap > 0 for gap in gaps]
            if not all(valid[:2]):
                continue
            if ocean:
                key = (day, tuple(gaps)) if all(valid) else None
            else:
                key = (ctx, row["TsTo"], n, raw)
            if key is not None:
                if key in used:
                    continue
                used.add(key)
            early = log(gaps[1]) - log(gaps[0])
            pace = (log(gaps[0]) + log(gaps[1])) / 2
            later = log(gaps[4]) - log(gaps[3]) if n >= 6 and all(valid[2:5]) else None
            state = "fewer_than_six" if n < 6 else "invalid_continuation" if later is None else "scoreable"
            context = ctx if ctx[-1].lower() not in EMPTY else None
            rows[line] = (day, context, early, pace, later, state)
    return rows


def regression(features, outcome, weights, test, signed):
    features, test = features[:, :6 if signed else 5], test[:, :6 if signed else 5]
    keep = features.var(axis=0) > 1e-14
    mu, sigma = features[:, keep].mean(axis=0), features[:, keep].std(axis=0)
    train_x = np.c_[np.ones(len(features)), (features[:, keep] - mu) / sigma]
    x = np.c_[np.ones(len(test)), (test[:, keep] - mu) / sigma]
    penalty = np.eye(x.shape[1])[1:]
    root = weights**.5
    result, *_ = np.linalg.lstsq(np.vstack((train_x * root[:, None], penalty)),
                                 np.r_[outcome * root, np.zeros(penalty.shape[0])], rcond=None)
    return x @ result, result[-1] if signed and keep[-1] else 0.


def cross_validate(rows):
    lines = [i for i, row in rows.items() if row[4] is not None]
    dates, feature, outcome = [], [], []
    for i in lines:
        day, _, x, p, y, _ = rows[i]
        dates.append(day)
        feature.append([p, abs(x), p**2, x**2, p*abs(x), x])
        outcome.append(y)
    dates, feature, outcome = np.array(dates), np.array(feature), np.array(outcome)
    counts = Counter(dates)
    weights = np.array([1./counts[d] for d in dates])
    checked, daily, negative = {}, {}, 0
    for day in sorted(counts):
        test = dates == day
        train = ~test
        if train.sum() < 30 or len(counts) < 4:
            continue
        b, _ = regression(feature[train], outcome[train], weights[train], feature[test], False)
        unrestricted, coef = regression(feature[train], outcome[train], weights[train], feature[test], True)
        negative += coef < 0
        a = b if coef < 0 else unrestricted
        eb, ea = abs(outcome[test] - b), abs(outcome[test] - a)
        eu = abs(outcome[test] - unrestricted)
        daily[day] = (eb.mean(), ea.mean(), eu.mean())
        for i, p0, p1, q0, q1, raw, raw_abs in zip(np.array(lines)[test], b, a, eb, ea, unrestricted, eu):
            checked[i] = (p0, p1, q0, q1, raw, raw_abs)
    return checked, daily, negative


def pair_recount(rows):
    grouped = defaultdict(list)
    for i, (day, g, x, _, y, _) in rows.items():
        if g and x != 0 and y is not None:
            grouped[(day, g)].append(i)
    pairs = {}
    days = defaultdict(list)
    for (day, _), keys in grouped.items():
        ordered = sorted(keys, key=lambda i: rows[i][3])
        candidates = []
        for j, key in enumerate(ordered):
            r = rows[key]
            for other in ordered[j+1:]:
                s = rows[other]
                pace_diff = s[3] - r[3]
                if pace_diff > .1:
                    break
                mag_diff = abs(abs(r[2]) - abs(s[2]))
                if r[2]*s[2] < 0 and mag_diff <= .1:
                    high, low = (key, other) if r[2] > 0 else (other, key)
                    candidates.append((pace_diff + mag_diff, high, low))
        for _, hi, lo in sorted(candidates):
            if hi in pairs or lo in pairs:
                continue
            left, right = rows[hi][4], rows[lo][4]
            hit = 1 if left > right else 0 if left < right else .5
            pairs[hi], pairs[lo] = (lo, hit), (hi, hit)
            days[day].append(hit)
    return pairs, days


def audit(name, rows, predictions, pairs, folder):
    with (folder / (name + "-cases.csv")).open(encoding="utf-8-sig", newline="") as raw:
        replayed = {int(row["line"]): row for row in csv.DictReader(raw)}
    assert set(rows) == set(replayed), name
    for line, (day, _, x, _, y, state) in rows.items():
        scored = replayed[line]
        assert scored["date"] == day and scored["prefix_sign"] == ("+" if x > 0 else "-" if x < 0 else "=")
        if state == "scoreable":
            assert abs(float(scored["y"]) - y) < 1e-12
            state = "scored" if line in predictions else "training_unsupported"
        assert scored["disposition"] == state
        if line in predictions:
            np.testing.assert_allclose(predictions[line],
                                       [float(scored[k]) for k in ("base", "signed", "base_abs", "signed_abs",
                                                                   "posthoc_unrestricted", "posthoc_unrestricted_abs")],
                                       rtol=0, atol=1e-9, err_msg=f"{name} line {line}")
        if line in pairs:
            assert (int(scored["partner"]), float(scored["match_win"])) == pairs[line], (name, line)
        else:
            assert scored["partner"] == "", (name, line)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path, nargs=4, metavar="CSV")
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    for (name, digest), path in zip(INPUTS, args.inputs):
        rows = reconstruct(name, digest, path)
        preds, daily, negative = cross_validate(rows)
        pairs, pair_days = pair_recount(rows)
        if args.cases:
            audit(name, rows, preds, pairs, args.cases)
        b, a, unrestricted_mae = np.mean(list(daily.values()), axis=0)
        accuracy = np.mean([np.mean(hits) for hits in pair_days.values()])
        print(f"{name}: {len(preds)}/{len(rows)} scored; {len(daily)} dates; MAE {b:.8f} vs {a:.8f}; "
              f"{negative} negative folds; {len(pairs)//2} matches; accuracy {accuracy:.8f}")
        if name == "S02":
            gains = np.array([baseline - unrestricted for baseline, _, unrestricted in daily.values()])
            dates = np.random.default_rng(261217).integers(len(gains), size=(9999, len(gains)))
            lower, upper = np.quantile(gains[dates].mean(axis=1), (.025, .975))
            print(f"  post-result unrestricted slope: MAE {unrestricted_mae:.8f} "
                  f"vs baseline {b:.8f}; gain {gains.mean():+.8f} [{lower:+.8f}, {upper:+.8f}]")
    print("Independent source reconstruction passed.")
