"""Recount from decimal click times, then refit with scipy's least-gradient solver."""
import csv
import hashlib
from collections import defaultdict, Counter
from decimal import Decimal as D
from itertools import combinations, product
from math import log
from pathlib import Path
from statistics import median
import sys

import numpy as np
from scipy.optimize import least_squares
from scipy.special import expit


def file_rows(file, sha):
    assert hashlib.sha256(file.read_bytes()).hexdigest() == sha
    with file.open(newline="") as stream:
        return dict(enumerate(csv.DictReader(stream), 2))


def clicks(row):
    t = [D(row["TsTo"])]
    for k in range(1, int(row["nClicks"])):
        t.append(t[-1]+D(row[f"ICI{k}"]))
    return t


def daycheck(rows):
    limit = {"sw106a": 30625, "sw114b": 23360, "sw119b": 31590,
             "sw061b": 26800, "sw078a": 35570, "sw085a": 34230, "sw090b": 32455}
    ts = {i: clicks(r) for i, r in rows.items() if r["REC"][:6] in limit}
    role = {i: int(r["Whale"]) for i, r in rows.items()}
    blocks = defaultdict(list)
    for i, tt in ts.items():
        rec = rows[i]["REC"]
        if tt[-1] < limit[rec[:6]]:
            blocks[rec].append(i)
    delta = D("0.002")
    pending = []
    for rec, ids in blocks.items():
        ids.sort(key=lambda i: (ts[i][0], i))
        gaps = {i: [b-a for a, b in zip(ts[i], ts[i][1:5])] for i in ids}
        valid = {i for i in ids if len(gaps[i]) == 4 and min(gaps[i]) >= D(".015")
                 and max(gaps[i]) <= D(".600")}

        def touches(i, until, n):
            return any(abs(u-v) <= delta for j in ids if j != i
                       for v in ts[j] if v <= until for u in ts[i][:n])
        for a in ids:
            if a not in valid:
                continue
            start, end = ts[a][0], ts[a][4]
            if any(start <= ts[j][0] <= end for j in ids if j != a):
                continue
            if any(end-D(".6") <= v <= end for j in ids if j != a for v in ts[j]):
                continue
            prior = [i for i in ids if 0 < start-ts[i][0] <= 60]
            candidates = {}
            for i in reversed(prior):
                if i in valid and role[i] != role[a] and ts[i][4] < start:
                    candidates.setdefault(role[i], i)
            if len(candidates) < 2:
                continue
            b, c = list(candidates.values())[:2]
            if any(touches(i, end, 5) for i in (a, b, c)):
                continue
            if any(all(abs(u-v) <= delta for u, v in zip(gaps[i], gaps[j]))
                   for i, j in combinations([a, b, c], 2)):
                continue
            after = [i for i in ids if end < ts[i][0] <= end+3]
            y = after[0] if after else None
            if any(role[i] != role[a] and ts[i][0] <= end < ts[i][-1] for i in ids):
                code = "crossing"
            elif y is None:
                code = "unmarked"
            elif ts[y][0]-end < D(".3"):
                code = "early"
            elif touches(y, end+3, 1):
                code = "target-clash"
            else:
                code = next((letter for letter, row in zip("ABC", [a,b,c]) if role[y] == role[row]), "outside")

            def vector(i):
                same = [ts[j][0] for j in prior if role[j] == role[i]]
                duration = sum(gaps[i])
                pos = [(ts[i][j]-ts[i][0])/duration - (ts[a][j]-start)/(end-start)
                       for j in (1, 2, 3)]
                return np.array([log(end-same[-1]), log(len(same)),
                                 log(same[-1]-same[-2]) if len(same) > 1 else log(60),
                                 log(end-ts[i][0]), log(duration), abs(log(duration/(end-start))),
                                 float(i == b), float(role[i] == 1), float(role[i] == 2),
                                 -np.linalg.norm(np.array(pos, dtype=float))])
            pending.append((end, a, rec, b, c, y, code, vector(b)-vector(c)))
    last = defaultdict(lambda: -100000)
    selected = {}
    for t, a, rec, b, c, y, code, vector in sorted(pending):
        if t > last[rec[:6]]+3:
            selected[a] = (rec, b, c, y, code, vector)
            last[rec[:6]] = t
    return selected


def evaluate(X, Y, tags):
    predictions = np.empty((len(Y), 2))
    for group in np.unique(tags):
        tr = tags != group
        for model, x in enumerate([X[:, :-1], X]):
            scale = np.linalg.norm(x[tr], axis=0)/np.sqrt(sum(tr))
            scale[scale == 0] = 1.
            z = x[tr]/scale
            def objective(w):
                return 4*w + z.T.dot(expit(z.dot(w))-Y[tr])
            fit = least_squares(objective, np.zeros(len(scale)), method="lm", gtol=1e-12,
                                ftol=1e-12, xtol=1e-12)
            assert max(abs(fit.fun)) < 1e-7
            predictions[~tr, model] = expit(x[~tr].dot(fit.x/scale))
    errors = -np.log2(np.where(Y[:, None], predictions, 1-predictions))
    avg = np.stack([errors[tags == g].mean(axis=0) for g in np.unique(tags)]).mean(axis=0)
    return predictions, errors, avg


def audit(rows, side, quartet):
    t = [clicks(rows[i]) for i in quartet]
    rec = rows[quartet[0]]["REC"]
    def gaps(tt):
        return [v-u for u, v in zip(tt, tt[1:])]
    def ipi(i):
        match = [r for r in side.values() if r["REC"] == rec
                 and D(r["TsTo"]) == D(rows[i]["TsTo"]) and clicks(r) == clicks(rows[i])]
        assert len(match) == 1
        measures = [D(match[0][f"IPI{k}"] or "0") for k in range(1, 41)]
        good = [i for i in measures if i.is_finite() and i > 0 and i != 65535]
        assert len(good) >= 3
        return float(median(good))
    print("audit A B C next", quartet, "roles", [rows[i]["Whale"] for i in quartet],
          "IPI", [ipi(i) for i in quartet])
    other = {i: clicks(r) for i, r in rows.items()
             if r["REC"][:5] == rec[:5] and r["REC"][:6] != rec[:6]}
    possible = [[i for i, u in other.items() if len(v) == len(u)
                 and max(abs(x-y) for x, y in zip(gaps(v), gaps(u))) <= D(".002")] for v in t]
    print("matches per row", list(map(len, possible)))
    for match in product(*possible):
        offsets = [other[i][0]-v[0] for i, v in zip(match, t)]
        if len(set(match)) == 4 and max(offsets)-min(offsets) <= D(".05"):
            print("second tag", match, [rows[i]["Whale"] for i in match],
                  "offsets", [float(o) for o in offsets])


def main(root, path):
    rows = file_rows(root/"S01/sperm-whale-dialogues.csv",
                     "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    side = file_rows(root/"S19A/retagged.csv",
                     "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    decisions = daycheck(rows)
    lines = [line.split() for line in path.read_text().splitlines() if line.startswith("decision dev ")]
    assert len(lines) == len(decisions)
    ref = {int(fields[3]): fields for fields in lines}
    assert sorted(decisions) == sorted(ref)
    for a, (rec, b, c, y, code, vec) in decisions.items():
        assert ref[a][2:7] == [rec, str(a), str(b), str(c), str(y or "-")]
        assert ref[a][8] == code and abs(float(ref[a][9])-vec[-1]) < 1e-8
    print("verified", len(lines), "decisions", Counter(v[4] for v in decisions.values()))
    chosen = [i for i, v in decisions.items() if v[4] in ("B","C")]
    recs = np.array([decisions[i][0] for i in chosen])
    tags = np.array([r[:6] for r in recs])
    x = np.stack([decisions[i][-1] for i in chosen])
    y = np.array([int(decisions[i][4] == "B") for i in chosen])
    predictions, errors, avg = evaluate(x, y, tags)
    reference = np.array([ref[i][10:12] for i in chosen], dtype=float)
    delta = abs(reference-predictions).max()
    assert delta < 1e-8
    hit = (predictions >= .5) == y[:,None]
    print("verified", len(chosen), "forecasts, max difference", f"{delta:.3g}",
          "hits", *hit.sum(axis=0), "macro", avg, "pooled", errors.mean(axis=0))
    print("B", y.sum(), "shape", ((x[:, -1] >= 0) == y).sum(),
          "disagreement", sum(x[:, -1] < 0), "shape wins", sum((x[:, -1] < 0) & (y == 0)))
    ipi = np.array([ref[i][-1] for i in chosen])
    for i in chosen:
        if ref[i][-1] == "opposite":
            audit(rows, side, [i, *decisions[i][1:4]])
    print("supported", sum(ipi == "supports"), "hits", *hit[ipi == "supports"].sum(axis=0))
    for test in ["both disagreements", *np.unique(recs)]:
        m = ipi != "opposite" if test == "both disagreements" else recs != test
        p, _, result = evaluate(x[m], y[m], tags[m])
        print("exclude", test, "n", sum(m), "hits", *((p >= .5) == y[m,None]).sum(axis=0),
              "bits", result, "gain", f"{result[0]-result[1]:+.6f}")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
