"""Compare frozen stereo results with the annotation key. Operator use only."""
import csv
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
import runpy
import sys

import numpy as np

acoustic = runpy.run_path(str(Path(__file__).with_name("crossing_repeat.py")))
MS = acoustic["MS"]
TESTS = {"main": (90, 3000, 30000), "narrow": (48, 3000, 30000),
         "wide": (144, 3000, 30000), "band": (90, 2000, 20000),
         "shift": (90, 3000, 30000)}


def rows(file):
    with file.open(newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def by_id(file):
    data = rows(file)
    indexed = {x["id"]: x for x in data}
    if len(indexed) != 26 or len(data) != 26:
        raise ValueError("Expected one decision for every window")
    return indexed


def peak(env, raw, base, at, radius):
    i = at-radius + int(np.argmax(env[at-radius:at+radius+1]))
    if abs(i-at) == radius or env[i] <= env[i-1] or env[i] <= env[i+1]:
        return None
    if env[i] < 6*base or np.any(np.isin(raw[i-6:i+7], (-32768, 32767))):
        return None
    return i


def timing(pcm, key, test):
    radius, low, high = TESTS[test]
    expected = D(key["signed_gap"])
    if test == "shift":
        expected += D(15).copy_sign(expected)
    at = int(key["target"])
    other = at + round(expected*MS)
    filtered = acoustic["filtered"](pcm, low, high)
    separations, details = [], []
    for raw, ch in zip(pcm.T, filtered.T):
        env = np.sqrt(np.convolve(ch**2, np.ones(13)/13, "same"))
        base = max(1., np.median(np.r_[env[2*MS:20*MS], env[60*MS:78*MS]]))
        a, b = [peak(env, raw, base, j, radius) for j in (at, other)]
        lag = None if a is None or b is None else b-a
        separations.append(lag)
        details.extend(["" if a is None else a-at, "" if b is None else b-other,
                        "" if lag is None else lag/MS])
    passed = all(n is not None and n*expected > 0 and abs(n-expected*MS) <= 12 for n in separations)
    return passed, separations, details


def hit(a, b):
    return abs(D(a)-D(b)) <= D(".10") if a and b else None


def compare(batch, results):
    keys = by_id(batch/"key.tsv")
    first = by_id(results/"rms_windows.tsv")
    second = by_id(results/"repeat.tsv")
    if keys.keys() != first.keys() or keys.keys() != second.keys():
        raise ValueError("Inconsistent blind IDs")
    coverage = Counter((p["hit"], p["state"]) for p in rows(batch/"coverage.tsv"))
    print("coverage", dict(coverage))
    summary, samples, estimates = {}, [], []
    decoded = {}
    for label, key in keys.items():
        i, arm = int(key["line"]), key["arm"]
        a, b, field = first[label]["estimate_ms"], second[label]["spacing_ms"], key["ipi"]
        same = hit(a, b)
        support = same and hit(a, field) and hit(b, field)
        decoded[i, arm] = (label, a, b, field)
        estimates.append([i, arm, label, first[label]["status"], a, b, field,
                          hit(a, field), hit(b, field), same, support])
        if arm != "close":
            continue
        pcm = acoustic["pcm"](batch/"masked"/(label+".wav"))
        tests, lags = {}, []
        for test in TESTS:
            passed, pair, detail = timing(pcm, key, test)
            tests[test] = passed
            if test != "shift":
                lags.extend(pair)
            samples.append([i, label, test, key["signed_gap"], *detail, passed])
        tests["robust"] = (all(tests[k] for k in TESTS if k != "shift")
                           and max(lags)-min(lags) <= 12)
        summary[i] = (key, tests)
    print("tests", *TESTS, "robust")
    for flag in ("1", "0"):
        subset = sorted(i for i, (p, _) in summary.items() if p["hit"] == flag)
        print("table match", flag, len(subset),
              [sum(summary[i][1][test] for i in subset) for test in [*TESTS, "robust"]])
        for arm in ("close", "isolated"):
            print(arm, "accepted A B, field matches A B, joint",
                  [sum(r[k] not in (None, "", False) for r in estimates if r[0] in subset and r[1] == arm)
                   for k in (4, 5, 7, 8, 10)])
        for method in (1, 2):
            errors = []
            for i in subset:
                pair = [decoded[i, arm] for arm in ("close", "isolated")]
                if all(p[method] and p[3] for p in pair):
                    errors.append([i, *[float(abs(D(p[method])-D(p[3]))) for p in pair]])
            print("paired errors", method, errors)
        print("isolated field vs close gap", sum(
            hit(decoded[i, "isolated"][3], str(abs(D(summary[i][0]["signed_gap"])))) is True for i in subset))
    for name, fields, table in [
            ("timing", "line id test original_ms L1_offset L2_offset L_ms R1_offset R2_offset R_ms pass", samples),
            ("estimates", "line arm id A_status A_ms B_ms field_ms A_match B_match agree support", estimates)]:
        with (results/(name+".tsv")).open("w", newline="") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            writer.writerow(fields.split())
            writer.writerows(sorted(table))


if __name__ == "__main__":
    compare(*map(Path, sys.argv[1:]))
