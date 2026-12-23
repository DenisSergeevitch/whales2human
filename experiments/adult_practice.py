"""Adult comparison adapted from @alitsvin #1075. CSV row numbers include the header."""
import csv
import hashlib
import sys
from pathlib import Path
from statistics import mean
from collections import Counter
from math import dist


def load(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected input: {path.name}")
    with path.open(encoding="utf-8-sig") as src:
        for i, row in enumerate(csv.DictReader(src), 2):
            row["line"] = i
            row["time"] = float(row["TsTo"])
            row["end"] = row["time"] + float(row["Duration"])
            # S19A row 396 has 54 clicks. S01 has no call that long.
            if int(row["nClicks"]) == 54:
                row["gaps"] = []
                yield row
                continue
            row["gaps"] = [float(row[f"ICI{k}"]) for k in range(1, int(row["nClicks"]))]
            yield row


def close(a, b, tol):
    x, y = a["gaps"], b["gaps"]
    return a["nClicks"] == b["nClicks"] and len(x) == len(y) and all(abs(i-j) <= tol for i, j in zip(x, y))


def wearer(r):
    return r["Whale"] == "1"


def qualify(r, local, labels, rivals):
    hits = [b for b in labels if b["REC"] == r["REC"]
            and abs(b["time"]-r["time"]) <= .001 and close(r, b, .001)]
    if len(hits) != 1 or not wearer(hits[0]) or hits[0]["Focal"] != "1.0":
        return None, "no unique focal agreement"
    b = hits[0]
    if b["IDN"] != IDS[r["REC"][:6]] or not (b["Bout"] and b["guy_coda_type"]):
        return None, "missing identity or type"
    if len(r["gaps"]) < 2 or min(r["gaps"]) <= 0:
        return None, "invalid gaps"
    overlap = [a["line"] for a in local if a is not r
               and a["time"] <= r["end"] and r["time"] <= a["end"]]
    if overlap:
        return None, f"overlap S01 {overlap}"
    if any(close(r, a, .002) for a in rivals):
        return None, "rival credit"
    return (r["REC"], b["Bout"], b["guy_coda_type"], r["nClicks"]), b["line"]


def runs(tag, marks, labels, rejected):
    local = [r for r in marks if r["REC"].startswith(tag)]
    rivals = [r for r in marks + labels if r["REC"].startswith(tag[:5])
              and not r["REC"].startswith(tag) and wearer(r)]
    focal = sorted(filter(wearer, local), key=lambda r: r["time"])
    tagged = [r for r in labels if r["REC"].startswith(tag)]
    print(tag, "S19A total, focal", len(tagged), sum(r["Focal"] == "1.0" for r in tagged))
    print(tag, "S01 total, wearer", len(local), len(focal))
    run, previous = [], None
    for r in focal:
        key, detail = qualify(r, local, labels, rivals)
        if key:
            r["type"] = key[2]
            r["label"] = detail
        else:
            rejected[detail.split(" S01")[0]] += 1
            print("reject", tag, r["line"], detail)
        if run and (key != previous or r["time"] - run[-1]["time"] > 10):
            yield run
            run = []
        if key:
            run.append(r)
        previous = key
    if run:
        yield run


# Deployment matches to S196T Table 1, checked against S19A below.
IDS = dict(sw114a="5979", sw114b="5987", sw119a="6052", sw119b="5759",
           sw061b="5586", sw078a="5151", sw078c="6070", sw085a="5151",
           sw090a="5560", sw090b="5151", sw091a="5759", sw091b="5726",
           sw097a="5759", sw100b="5979", sw133a="5987")
TYPES = ("1+1+3", "5R1")
METRICS = ("L1", "L2", "max")


def distances(a, b):
    delta = [abs(x-y) for x, y in zip(a, b)]
    return sum(delta), dist(a, b), max(delta)


def collect(marks, labels):
    rejected = Counter()
    flow = Counter()
    for tag in sorted({r["REC"][:6] for r in marks}):
        if tag not in IDS:
            print("skip", tag, sum(wearer(r) and r["REC"].startswith(tag) for r in marks))
            continue
        identity = {(r["IDN"], r["Name"], r["Date"].replace("מרץ", "03"))
                    for r in labels if r["REC"].startswith(tag) and wearer(r)}
        (number, name, date), = identity
        assert number == IDS[tag]
        print(tag, number, name, date)
        counts = Counter()
        for run in runs(tag, marks, labels, rejected if number != "6070" else Counter()):
            kind = run[0]["type"]
            if kind not in TYPES or run[0]["nClicks"] != "5":
                counts["other calls"] += len(run)
                continue
            counts[min(len(run), 3)] += 1
            if len(run) < 3:
                continue
            counts["extra"] += len(run)-3
            a, b, c = [[g/sum(r["gaps"]) for g in r["gaps"]] for r in run[:3]]
            first, second = distances(a, b), distances(b, c)
            delta = [x-y for x, y in zip(first, second)]
            print("triple", name, date, kind, [r["line"] for r in run[:3]],
                  [r["label"] for r in run[:3]], *[round(x, 6) for x in (*first, *second)])
            yield dict(name=name, date=date, kind=kind, initial=first[0], final=second[0], **dict(zip(METRICS, delta)))
        print(tag, counts)
        if number != "6070":
            flow.update(counts)
    print("adult exclusions and flow", rejected, flow)


def stats(rows, metric):
    values = [r[metric] for r in rows]
    return sum(x > 0 for x in values)/len(values), mean(values)


def mix(rows, metric):
    groups = [[r for r in rows if r["kind"] == k] for k in TYPES]
    if all(groups):
        return tuple((2*a+b)/3 for a, b in zip(*(stats(g, metric) for g in groups)))


def matched_examples(rows):
    """Post hoc comparison. Subsets overlap, so use only as counterexamples."""
    from itertools import combinations
    young = [r for r in rows if r["name"] == "TWEAK"]
    threshold = mean(r["L1"] for r in young)
    adult = [r for r in rows if r["name"] != "TWEAK"]
    for kind in TYPES:
        for group, records in (("juvenile", young), ("adult", adult)):
            sample = [r for r in records if r["kind"] == kind]
            for field in ("initial", "final"):
                values = [r[field] for r in sample]
                print(kind, group, field, "range", min(values), max(values))
    for name, date in sorted({(r["name"], r["date"]) for r in adult}):
        day = [r for r in adult if (r["name"], r["date"]) == (name, date)]
        sets = [s for s in combinations(day, 3)
                if sum(r["kind"] == "1+1+3" for r in s) == 2]
        if sets:
            drops = [s for s in sets if all(r["L1"] > 0 for r in s)]
            print("same mix", name, date, len(sets), "three drops", len(drops),
                  "also reach juvenile mean",
                  sum(mean(r["L1"] for r in s) >= threshold for s in drops))


def report(rows):
    for metric in METRICS:
        print(metric, len(rows), stats(rows, metric), "weighted", mix(rows, metric))
        for field in ("kind", "date", "name"):
            for value in sorted({r[field] for r in rows}):
                group = [r for r in rows if r[field] == value]
                print(metric, value, sum(r[metric] > 0 for r in group), len(group),
                      mean(r[metric] for r in group), "without",
                      mix([r for r in rows if r[field] != value], metric))


if __name__ == "__main__":
    root = Path(sys.argv[1])
    marks = list(load(root/"S01/sperm-whale-dialogues.csv",
                      "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"))
    labels = list(load(root/"Assayag/roles.csv",
                       "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"))
    rows = list(collect(marks, labels))
    report([r for r in rows if r["name"] == "TWEAK"])
    report([r for r in rows if r["name"] != "TWEAK"])
    matched_examples(rows)
