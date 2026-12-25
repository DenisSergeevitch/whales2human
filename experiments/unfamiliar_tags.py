"""How often could other acoustic features distinguish a missing name?"""
import argparse
import csv
import runpy
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import fmean

import numpy as np

REMOTE = runpy.run_path(str(Path(__file__).with_name("remote_voice.py")))
SPECTRA = "f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60"


def load(root):
    calls, flow = REMOTE["load"](root, True)
    marks = dict(REMOTE["read"](root, REMOTE["CALLS"]))
    md = {r["codanum"]: r for i, r in REMOTE["read"](root, "codamd.csv")}
    refs, links = {}, {}
    for d, rows in sorted(calls.items()):
        refs[d], links[d] = REMOTE["pairs"](rows, flow[d])
    print("T-166 flow", dict(sum(flow.values(), Counter())))
    spec = defaultdict(dict)
    path = root/"clickspec.csv"
    if sha256(path.read_bytes()).hexdigest() != SPECTRA:
        raise ValueError("Check clickspec.csv version")
    with path.open(newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            k, i = r.pop("codanum"), int(r.pop("clicknum"))
            v = np.array([float(x) for hz, x in r.items() if 1000 <= float(hz) < 10000])
            assert i not in spec[k] and len(v) == 38
            if np.isfinite(v).all() and min(v) > 0:
                spec[k][i] = np.log(v)-np.log(v).mean()
    return refs, links, marks, md, spec


def build(root):
    refs, links, marks, md, spec = load(root)
    unit, tags = {}, {}
    for rows in refs.values():
        for x in rows:
            r = marks[x.row]
            assert x.focal and r["Whale"] == "1"
            assert unit.setdefault(x.name, r["Unit"]) == r["Unit"]
            assert tags.setdefault(x.tag, x.name) == x.name
    datasets, total = [], Counter()
    for day, rows in refs.items():
        prior = {x.name for d, g in refs.items() if 1 <= (day-d).days <= 30 for x in g}
        recipients = defaultdict(Counter)
        for other, focal, tight in links[day]:
            recipients[other.tag][focal.name, focal.name in prior, marks[focal.row]["guy_coda_type"]] += 1
            total["remote", focal.name in prior, tight] += 1
        for tag, counts in recipients.items():
            print("receiving tag", day, tag, "caller, returning, type", dict(counts))
            total["both statuses on receiving tag"] += len({p for w, p, t in counts}) == 2
        for tag in sorted({x.tag for x in rows}):
            w = tags[tag]
            same = {v for v in prior if unit[w] == unit[v]}
            total["same unit, >=2 prior, returning", len(same) >= 2, w in prior] += 1
            features = []
            for x in rows:
                if x.tag != tag:
                    continue
                r = marks[x.row]
                k = r["codaNUM2018"]
                assert abs(float(r["Duration"])-float(md[k]["Duration"])) < 1e-6
                if r["guy_coda_type"] != "1+1+3":
                    continue
                total["1+1+3"] += 1
                if md[k]["codatype"] != "1+1+3":
                    total["different type"] += 1
                    continue
                ipi = [REMOTE["pulse"](r[f"IPI{i}"]) for i in range(1, 6)]
                if not all(ipi) or set(spec[k]) != set(range(1, 6)):
                    total["missing measurements"] += 1
                    continue
                gaps = np.array(x.gaps)/1e9
                assert len(gaps) == 4
                timing = np.r_[(np.log(gaps)-np.log(gaps).mean())/2, np.log(gaps.sum())]
                features.append((timing, np.median(ipi)/1e6, np.mean(list(spec[k].values()), axis=0)))
            print("support", day, tag, w, "same unit", sorted(same), "calls", len(features))
            if features:
                a, b, c = zip(*features)
                datasets.append((day, tag, w, prior, len(a),
                                 (np.mean(a, axis=0), np.median(b), np.mean(c, axis=0))))
    print("coverage", dict(total))
    return datasets, unit


def distances(x, y):
    return np.array([np.linalg.norm(x[0]-y[0]), abs(x[1]-y[1]), np.sqrt(np.mean((x[2]-y[2])**2))])


def average(rows, fn):
    data = defaultdict(list)
    for row in rows:
        data[row[0]].append(fn(row))
    return fmean(map(fmean, data.values()))


def compare(records, unit, minimum=1, local=False):
    print("comparison, min calls, same unit", minimum, local)
    trials, omitted = [], Counter()
    for day, tag, w, prior, n, query in records:
        if n < minimum:
            omitted["too few calls"] += 1
            continue
        # Chronological records. No update on this date.
        library = {v: x for d, _, v, _, m, x in records if 1 <= (day-d).days <= 30
                   and m >= minimum and (not local or unit[w] == unit[v])}
        if len(library) < (1 if local else 2):
            omitted["too few profiles", w in prior] += 1
            continue
        scores = np.array([distances(query, x) for x in library.values()])
        if not local:
            scale = np.median([distances(a, b) for a, b in combinations(library.values(), 2)], axis=0)
            assert min(scale) > 0
            scores = np.column_stack((scores, np.sqrt(np.mean((scores/scale)**2, axis=1))))
        nearest = []
        for col in scores.T:
            best = [v for v, x in zip(library, col) if abs(x-min(col)) < 1e-12]
            nearest.append((float(min(col)), best[0] if len(best) == 1 else "-"))
        print(day, tag, w, "return", w in prior, "gallery", sorted(library),
              "nearest", [(v, round(x, 5)) for x, v in nearest])
        nearest.append((float(all(unit[v] != unit[w] for v in prior)), "-"))
        trials.append((day, w in prior, w, nearest))
    yes = [t for t in trials if t[1]]
    no = [t for t in trials if not t[1]]
    print("omitted", dict(omitted), "return/absent n and days",
          [(len(g), len({x[0] for x in g})) for g in (yes, no)])
    if not yes or not no:
        return
    modes = ["timing", "pulse", "spectrum"] + ([] if local else ["combined"]) + ["unit absent"]
    for i, label in enumerate(modes):
        def gap(t):
            return t[3][i][0]

        def correct(t):
            return t[3][i][1] == t[2]

        def rank(t, u):
            return .5 if abs(gap(t)-gap(u)) < 1e-12 else float(gap(t) < gap(u))

        auc = average(yes, lambda t: average(no, lambda u: rank(t, u)))
        on_day = [rank(t, u) for t in yes for u in no if t[0] == u[0]]
        print(label, "AUC and same date", round(auc, 5), on_day)
        if label != "unit absent":
            print("correct nearest, correct below all absent",
                  sum(map(correct, yes)), sum(correct(t) and gap(t) < min(map(gap, no)) for t in yes))
        if label in ("timing", "pulse"):
            cutoff = .10 if label == "timing" else .05
            print("at", cutoff, "accepted returns, correct, accepted absent",
                  sum(gap(t) <= cutoff for t in yes), sum(correct(t) and gap(t) <= cutoff for t in yes),
                  sum(gap(t) <= cutoff for t in no))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    data, units = build(parser.parse_args().root)
    for same_unit in (False, True):
        for count in (1, 3):
            compare(data, units, count, same_unit)
