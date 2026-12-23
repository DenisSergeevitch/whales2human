"""Exploratory W14-2 replay. CSV row numbers include the header."""
import csv
import hashlib
import sys
from pathlib import Path
from statistics import mean, pstdev


def load(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected input: {path.name}")
    with path.open(encoding="utf-8-sig") as src:
        for i, row in enumerate(csv.DictReader(src), 2):
            if row["REC"].startswith(("sw078", "sw133")):
                row["line"] = i
                row["time"] = float(row["TsTo"])
                row["end"] = row["time"] + float(row["Duration"])
                row["gaps"] = [float(row[f"ICI{k}"]) for k in range(1, int(row["nClicks"]))]
                yield row


def close(a, b, tol):
    x, y = a["gaps"], b["gaps"]
    return len(x) == len(y) and all(abs(i-j) <= tol for i, j in zip(x, y))


def wearer(r):
    return r["Whale"] == "1"


def qualify(r, local, labels, rivals):
    hits = [b for b in labels if b["REC"] == r["REC"]
            and abs(b["time"]-r["time"]) <= .001 and close(r, b, .001)]
    if len(hits) != 1 or not wearer(hits[0]) or hits[0]["Focal"] != "1.0":
        return None, "no unique focal agreement"
    b = hits[0]
    if (b["REC"].startswith("sw078c") and b["IDN"] != "6070") or not (b["Bout"] and b["guy_coda_type"]):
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


def runs(tag, marks, labels):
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
        print("S01", r["line"], len(r["gaps"])+1, "clicks", detail)
        if run and (key != previous or r["time"] - run[-1]["time"] > 10):
            yield run
            run = []
        if key:
            run.append(r)
        previous = key
    if run:
        yield run


def score(group):
    reductions, changes = [], []
    for run in group:
        gaps = [r["gaps"] for r in run]
        shapes = [[g/sum(x) for g in x] for x in gaps]
        cv = [pstdev(x)/mean(x) for x in gaps]
        delta = [b-a for a, b in zip(cv, cv[1:])]
        changes.extend(delta)
        print("run", [r["line"] for r in run], "CV changes", [round(d, 6) for d in delta])
        if len(run) >= 3:
            first, second = [sum(abs(a-b) for a, b in zip(x, y))
                             for x, y in zip(shapes[:2], shapes[1:3])]
            reductions.append(first-second)
            # Post hoc sensitivity to large changes in individual intervals.
            for metric in ("Euclidean", "maximum"):
                distances = []
                for x, y in zip(shapes[:2], shapes[1:3]):
                    diffs = [abs(a-b) for a, b in zip(x, y)]
                    distances.append(max(diffs) if metric == "maximum" else
                                     sum(d*d for d in diffs)**0.5)
                print(metric, [round(d, 6) for d in distances])
            print(f"L1 {first:.6f} -> {second:.6f}")
    if reductions:
        print("forward, reverse, total, mean reduction", sum(d > 0 for d in reductions),
              sum(d < 0 for d in reductions), len(reductions), mean(reductions))
    if changes:
        print("CV decreases, steps, mean change", sum(d < 0 for d in changes),
              len(changes), mean(changes))


if __name__ == "__main__":
    root = Path(sys.argv[1])
    marks = list(load(root/"S01/sperm-whale-dialogues.csv",
                      "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"))
    labels = list(load(root/"Assayag/roles.csv",
                       "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"))
    for tag in ("sw133b", "sw078c"):
        score(list(runs(tag, marks, labels)))
