"""Measure the value of substituting the actual gap at test time only."""
from hashlib import sha256
import json
from math import exp
from pathlib import Path
import runpy
import sys
import numpy as np
import xlrd

HERE = Path(__file__).resolve().parent
m = runpy.run_path(str(HERE/"model.py"))
D = m["D"]
FIXED = json.loads((HERE/"fixed.json").read_text())
READER = FIXED["reader"]


def may(root, tag, numbers):
    pins = {k: v for v, k in map(str.split, (HERE.parent/"inputs.sha256").read_text().splitlines())}
    calls = []
    for num in numbers:
        path = Path("S04") / f"sw{tag}_Coda_{num}.xls"
        raw = (root/path).read_bytes()
        if sha256(raw).hexdigest() != pins[str(path)]:
            raise ValueError(path.name)
        sheet = xlrd.open_workbook(file_contents=raw).sheet_by_name("Sheet1")
        for i in range(1, sheet.nrows):
            count, focal, _, _, *seconds = sheet.row_values(i)
            assert count == int(count) > 0 and focal in (0, 1)
            t = tuple(D(round(v*1e9))/10**9 for v in seconds[:int(count)])
            assert len(t) == count and all(a < b for a, b in zip(t, t[1:]))
            calls.append(m["Call"](path.stem, i+1, 2-int(focal), t))
    return calls


def panels(root):
    return {"103a": m["csv_calls"](root/"retag.csv", "sw103a"),
            "140b": may(root, "140b", [11, 12, 13, 14, 25]),
            "143a": may(root, "143a", [1, 2, 3, 4, 5, 6, 7, 9]),
            "140a": may(root, "140a", [2, 3, 15, 16])}


def regions():
    centers = sorted((v[0], k) for k, v in zip(m["LABELS"], READER["centers"]))
    edges = [0.] + [exp((a[0]+b[0])/2) for a, b in zip(centers, centers[1:])] + [float("inf")]
    return [(lo, hi, c[1]) for lo, hi, c in zip(edges, edges[1:], centers)]


def predict(row, w):
    a, y, lag, x, g = row
    mid = lag + D(w)/2000
    possible = [label for lo, hi, label in regions()
                if max(lo, float(lag), .015) < min(hi, float(lag+D(w)/1000))]
    def estimate(gap):
        data = m["features"](x, gap, READER)
        pred = [np.dot([1]+v, b) for v, b in zip(data, FIXED[str(w)], strict=True)]
        return np.clip(pred, .15, .5), data[1][-4:]
    observed, actual = estimate(g)
    inferred, proxy = estimate(mid)
    assert observed[0] == inferred[0]
    assert actual != proxy or observed[1] == inferred[1]
    return np.array([observed[0], inferred[1], observed[1], inferred[2], observed[2]]), possible, actual, proxy


def issue(calls, w, tag):
    rows, flow = m["select"](calls, w, READER)
    values = []
    print("flow", tag, *flow)
    for row in rows:
        a, y, lag, _, g = row
        pred, possible, actual, proxy = predict(row, w)
        target = m["answer"](y)
        errors = abs(pred-target)*1000
        bounds = abs(pred[[1, 3]]-pred[[2, 4]])*1000
        assert np.all(errors[[1, 3]]-errors[[2, 4]] <= bounds+1e-10)
        values.append([y.role == 1, len(possible)>1, actual != proxy,
                       len(y.t) < 2, *errors, *bounds])
        print(y.file, a.line, y.line, y.role, "/".join(possible),
              "".join(map(str, proxy)), "".join(map(str, actual)),
              *(f"{v:.4f}" for v in errors))
    return np.array(values, dtype=float).reshape(-1, 11)


def summary(name, groups):
    groups = [v for v in groups if len(v)]
    if not groups:
        print(name, "abstain")
        return
    allrows = np.vstack(groups)
    vals = np.mean([v[:, 4:].mean(0) for v in groups], axis=0)
    gains = [vals[1]-vals[2], vals[0]-vals[2], vals[3]-vals[4]]
    print(name, len(groups), len(allrows), *allrows[:, :4].sum(0).astype(int),
          *(f"{v:.5f}" for v in [*vals, *gains]))


def main(root):
    print("class regions in seconds", [(round(a, 6), round(b, 6), c) for a,b,c in regions()])
    data = panels(root)
    for w in (50, 125):
        print("width", w, "flow: total no_pair closed no_update issued")
        print("file A Y Yrole possible mid actual | absolute ms: hist midclass class midlog log")
        values = {tag: issue(calls, w, tag) for tag, calls in data.items()}
        print("group dates n Yrole1 flexible changed missing | five errors | bounds class log | gains class vs mid, class vs hist, log vs mid")
        for tag, v in values.items():
            summary(tag, [v])
        for alt in (False, True):
            tags = ["103a", "140a" if alt else "140b", "143a"]
            group = [values[t] for t in tags]
            label = "alternative" if alt else "primary"
            summary(label, group)
            summary(label+"_Y1", [v[v[:, 0] == 1] for v in group])
            for i, t in enumerate(tags):
                summary(label+"_drop_"+t, group[:i]+group[i+1:])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
