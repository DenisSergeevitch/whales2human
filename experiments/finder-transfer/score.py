"""Transfer the two #5722 score cutoffs from repeated to exclusive files."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal as D
from fractions import Fraction
from pathlib import Path

METHODS = ("first", "both")
DIGESTS = {
    "pieces": "a75f130ea2ed69a1aa52f605a4ada568b666a3b614e418c336fe28cb36294b74",
    "finds": "b7f5b7593db78052f08254b02c635fb940536c4b579b88bcc839d377c579e366",
    "trials": "4d76374effacab53130f3bc12150f9845ed89cf53a328a6888487cf2c8e8dae4",
}


def load(name):
    data = (Path(sys.argv[1]) / (name + ".csv")).read_bytes()
    assert hashlib.sha256(data).hexdigest() == DIGESTS[name], name
    return list(csv.DictReader(data.decode().splitlines()))


def recording(row):
    return (row["recorder"], row["recording"])


def percentages(seq):
    return " ".join(f"{float(x):.6f}" for x in seq)


def cuts(keys):
    """Set each cut by a strict order statistic on the hunting pieces."""
    seconds = sum(hunting_seconds[k] for k in keys)
    i = int(seconds / 360)
    thresholds = []
    for method in METHODS:
        scores = sorted((s for k in keys for s in finds[k, method]), reverse=True)
        if len(scores) <= i or scores[i] < release_floor[method]:
            return None
        thresholds.append(scores[i])
    return thresholds


def recover(keys, thresholds, which):
    """Weighted four-cell table in 00, 01, 10, 11 order."""
    cells = [Fraction(0)] * 4
    for key in keys:
        for call, values in trials[key, which == "hidden"]:
            a, b = (int(x is not None and x > y) for x, y in zip(values, thresholds))
            weight = 1 if which != "once" else Fraction(1, copies[call])
            cells[a*2+b] += weight
    n = sum(cells)
    rates = [100*(cells[i]+cells[3])/n for i in (2, 1)]
    return (n, rates, cells[1], cells[2])


def assess(keys, thresholds, label=""):
    if thresholds is None:
        return None
    duration = sum(hunting_seconds[k] for k in keys)
    if not duration:
        return None
    counts = [sum(x > threshold for k in keys for x in finds[k, m])
              for m, threshold in zip(METHODS, thresholds)]
    rates = [count*3600/duration for count in counts]
    diff = [rates[1]-rates[0]]
    if label:
        print(label, len({recording(pieces[k]) for k in keys}), "files",
              "cuts", *thresholds)
        print("hunting", f"{duration/3600:.6f}", "hours", *counts,
              "hits, rates", percentages(rates), "change", percentages(diff))
    for which in ("hidden", "once"):
        n, r, plus, minus = recover(keys, thresholds, which)
        diff.append(r[1]-r[0])
        if label:
            print(which, n, percentages(r), "change", percentages(diff[-1:]),
                  "gained/lost", str(plus), str(minus))
    return diff


def passed(result):
    return result[0] <= 0 and min(result[1:]) > 0


def omit(groups, testing, drop_control):
    files = sorted({recording(pieces[k]) for k in (groups if drop_control else testing)})
    values = []
    for f in files:
        train = [k for k in groups if recording(pieces[k]) != f]
        test = [k for k in testing if recording(pieces[k]) != f]
        row = assess(test, cuts(train))
        if row is not None:
            values.append(row)
    print("omit", "calibrator" if drop_control else "exclusive",
          "supported", len(values), "/", len(files), "pass", sum(map(passed, values)))
    for what, column in zip(("hunting", "hidden", "once"), zip(*values)):
        print(what, "change range", percentages((min(column), max(column))))


catalog = load("pieces")
pieces = {p["piece"]: p for p in catalog}
assert len(catalog) == len(pieces) == 477
files = [{recording(p) for p in catalog if p["round"] == r} for r in "12"]
repeated = files[0] & files[1]
assert [len(f) for f in files] + [len(repeated)] == [143, 135, 82]
hunting_seconds = {k: D(p["seconds"])*int(p["hunting"]) for k, p in pieces.items()}
finds = defaultdict(list)
for f in load("finds"):
    assert hunting_seconds[f["piece"]] > 0
    finds[f["piece"], f["method"]].append(D(f["score"]))
trials = defaultdict(list)
calls = {}
for t in load("trials"):
    key = t["piece"]
    assert key in pieces
    h = t["what"] == "hidden"
    if h and D(t["level_db"]) < 22:
        continue
    if not h:
        assert t["what"] == "real" and t["call"]
        rec = recording(pieces[key])
        assert calls.setdefault(t["call"], rec) == rec
    values = tuple(D(t[m]) if t[m] else None for m in METHODS)
    trials[key, h].append((t["call"], values))

# Published rounded percentages at 10/h in first.txt, second.txt and once.txt.
bench = {
    "1": [(2649, 26.8, 45.0), (356, 37.4, 43.0), (305, 34.8, 43.6)],
    "2": [(2681, 20.7, 42.9), (354, 27.1, 33.9), (290, 27.6, 33.4)],
}
ok = []
for rnd in "12":
    keys = [k for k, p in pieces.items() if p["round"] == rnd]
    train = [k for k in keys if recording(pieces[k]) in repeated]
    test = [k for k in keys if recording(pieces[k]) not in repeated]
    assert set(train).isdisjoint(test)
    # Post-plan support diagnostic. Dates refer to filenames only.
    for name, key in (("recorder", lambda p: p["recorder"]),
                      ("recorder+date", lambda p: (p["recorder"], p["recording"][:8]))):
        tc, te = ({key(pieces[k]) for k in rows} for rows in (train, test))
        print(name, "calibration/exclusive/common", len(tc), len(te), len(tc & te))
    copies = Counter(c for k in keys for c, v in trials[k, False])
    # A pooled cut must dominate both truncation limits, even after omissions.
    release_floor = {m: max(min(v for k in keys if pieces[k]["sea"] == s
                                for v in finds[k, m]) for s in ("gulf", "pacific"))
                     for m in METHODS}
    print("round", rnd, "release floors", *release_floor.values())
    pooled = cuts(keys)
    assert pooled
    for sample, expected in zip(("hidden", "real", "once"), bench[rnd]):
        n, rates, _, _ = recover(keys, pooled, sample)
        observed = (int(n), *(round(float(x), 1) for x in rates))
        print("benchmark", sample, *observed)
        assert observed == expected
    primary = cuts(train)
    assert primary, "unresolved calibration"
    assess(train, primary, "repeated")
    diffs = assess(test, primary, "exclusive")
    ok.append(passed(diffs))
    print("pass", ok[-1])
    for sea in ("gulf", "pacific"):
        assess([k for k in test if pieces[k]["sea"] == sea], primary, sea)
    if assess(test, cuts(test), "recalibrated") is None:
        print("recalibration unresolved")
    for side in (True, False):
        omit(train, test, side)
print("joint pass", all(ok))
