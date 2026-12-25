"""All adjacent pairs. Screening adapted from @alitsvin #1076. Rows include header."""
import csv
import hashlib
import sys
from pathlib import Path
from statistics import mean
from collections import Counter
from math import dist, log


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
            counts[len(run)] += 1
            if len(run) < 2:
                continue
            print("run", kind, name, date, ",".join(str(r["line"]) for r in run),
                  ",".join(str(r["label"]) for r in run))
            for i, (a, b) in enumerate(zip(run, run[1:])):
                x, y = a["gaps"], b["gaps"]
                scores = distances([v/sum(x) for v in x], [v/sum(y) for v in y])
                yield dict(name=name, date=date, kind=kind, run=run[0]["line"],
                           pair=(a["line"], b["line"]), i=i,
                           duration=(sum(x)+sum(y))/2, spacing=b["time"]-a["time"],
                           **dict(zip(METRICS, scores)))
        print(tag, counts)
        if number != "6070":
            flow.update(counts)
    print("adult exclusions and flow", rejected, flow)


def groups(rows, field):
    result = {}
    for r in rows:
        result.setdefault(r[field], []).append(r)
    return result


def score(rows, metric="L1", by_whale=True):
    if by_whale:
        return mean(score(g, metric, False) for g in groups(rows, "name").values())
    return mean(mean(r[metric] for r in g) for g in groups(rows, "run").values())


def separation(a, b):
    return sum(abs(log(a[k]/b[k])) for k in ("duration", "spacing"))


def report(rows):
    young = [r for r in rows if r["name"] == "TWEAK"]
    adults = [r for r in rows if r["name"] != "TWEAK"]
    for sample in (young, adults):
        print("pairs, runs, whales, dates", len(sample),
              *(len(groups(sample, k)) for k in ("run", "name", "date")))
        for key, g in groups(sample, "run").items():
            print("mean", key, g[0]["name"], g[0]["date"], len(g), round(score(g), 6),
                  "above Tweak" if score(g) > score(young) else "")
        for field in ("name", "date"):
            for key, g in groups(sample, field).items():
                print(field, key, len(g), len(groups(g, "run")), round(score(g), 6))
        for metric in METRICS:
            print(metric, score(sample, metric))
        print("equal runs", score(sample, by_whale=False))
        disjoint = [r for r in sample if r["i"] % 2 == 0]
        print("disjoint", len(disjoint), score(disjoint))
        for field in ("duration", "spacing", "L1"):
            values = [r[field] for r in sample]
            print(field, min(values), max(values))
    for sample, field in ((adults, "name"), (adults, "date"), (young, "run")):
        for key in groups(sample, field):
            rest = [r for r in sample if r[field] != key]
            if not rest:
                print("unsupported", field, key)
                continue
            diff = score(rest)-score(adults) if sample is young else score(young)-score(rest)
            print("omit", field, key, diff)
    same = [r for r in adults if r["date"] == young[0]["date"]]
    print("same day", len(same), score(same) if same else None)
    matched = []
    for r in young:
        best = min(adults, key=lambda a: separation(a, r))
        matched.append(dict(r, L1=best["L1"]))
        for p in (r, best):
            print("match", p["name"], p["pair"], p["duration"], p["spacing"], p["L1"])
    print("matched adult", score(matched))
    for sample in (young, adults):
        first = [r for g in groups(sample, "run").values() if len(g) >= 2 for r in g[:2]]
        print("first two in triples or longer", len(first), score(first))
        print("largest pair", max(sample, key=lambda r: r["L1"]))
    # Post hoc support audit. Never substitute unmatched records.
    for cap in (1.05, 1.10, 1.20):
        for fields in (("duration",), ("duration", "spacing")):
            count = 0
            for r in young:
                pool = [s for s in adults if all(
                    max(r[k], s[k]) <= cap * min(r[k], s[k]) for k in fields)]
                count += bool(pool)
                print("support", cap, fields, r["pair"], len(pool),
                      len(groups(pool, "name")), r["L1"], score(pool) if pool else None)
            print("supported", cap, fields, count, "of", len(young))


if __name__ == "__main__":
    root = Path(sys.argv[1])
    marks = list(load(root/"S01/sperm-whale-dialogues.csv",
                      "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"))
    labels = list(load(root/"Assayag/roles.csv",
                       "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"))
    rows = list(collect(marks, labels))
    for kind in TYPES:
        print(kind)
        report([r for r in rows if r["kind"] == kind])
