"""Reconstruct the fixed census scores on selected training refits."""
import json
from collections import defaultdict
from itertools import combinations
from math import comb
from pathlib import Path
from runpy import run_path

import numpy as np

check = run_path(str(Path(__file__).with_name("check.py")))
SELECTED = (0, 249, 498)


def population(path, archive):
    removed = {int(r[k]) for _, r in check["read"]("tools/coda-pairs.csv", "pairs")
               if r["table"] == "DominicaCodas" for k in ("line", "other_line")}
    cells = check["collect"](path, archive, removed)
    by_unit = defaultdict(list)
    for d, group, kind in sorted(cells):
        unit = "2015-03-31" if archive == "S01" and d == "2015-04-01" else d
        by_unit[unit].append(cells[d, group, kind])
    return by_unit


def target(cells):
    count = sum(comb(len(rows), 2) for rows in cells)
    vectors = np.empty((count, 3))
    masses = np.empty(count)
    kept = 0
    for rows in cells:
        n = len(rows)
        p = (n//2) / comb(n, 2)
        for (_, x), (_, y) in combinations(rows, 2):
            u = check["direction"](x, y)
            if u is not None:
                vectors[kept] = u
                masses[kept] = p
                kept += 1
    if not kept:
        raise ValueError("empty target unit")
    return vectors[:kept], masses[:kept]/masses[:kept].sum()


def score(model, theta, vectors, weights):
    matrices = list(check["components"](model, theta))
    likelihood = sum(check["density"](m, vectors) for m in matrices) / len(matrices)
    return np.sum(weights*np.log(likelihood))


def random_training(roster, index):
    rng = np.random.default_rng([352327, index])
    vectors, masses = [], []
    for unit in sorted(roster):
        rows = []
        for cell in roster[unit]:
            positions = rng.permutation(len(cell))
            for i, j in zip(positions[::2], positions[1::2]):
                u = check["direction"](cell[i][1], cell[j][1])
                if u is not None:
                    rows.append(u)
        if not rows:
            raise ValueError("empty training unit")
        vectors.extend(rows)
        masses.extend([1/(len(roster)*len(rows))]*len(rows))
    return np.array(vectors), np.array(masses)


def projected_gradient(params, data):
    """Diagnostic at the reported fit. It does not prove a global optimum."""
    values = []
    for k, theta in enumerate(params):
        x = np.array(theta)
        def loss(y):
            return 1e-5*(y@y) - score(2+k, y, *data)
        h = 1e-5
        grad = np.array([(loss(x+e*h) - loss(x-e*h))/(2*h) for e in np.eye(6)])
        projected = x - np.clip(x-grad, -7., 7.)
        values.append(float(np.max(abs(projected))))
    return values


def run(pacific, dominica, output):
    rosters = {"S02": population(pacific, "S02"), "S01": population(dominica, "S01")}
    for src, dst in (("S02","S01"), ("S01","S02")):
        path = Path(output)/f"{src}-refit.jsonl"
        records = {}
        for line in path.read_text(encoding="utf-8").splitlines():
            fit = json.loads(line)
            if fit["i"] in records:
                raise ValueError("repeated refit")
            records[fit["i"]] = fit
        if set(records) != set(range(499)):
            raise ValueError(f"incomplete refits in {src}")
        diagnostics = {}
        for i in SELECTED:
            record = records[i]
            if set(record["scores"]) != set(rosters[dst]):
                raise ValueError("target unit mismatch")
            params = np.array(record["theta"])
            if params.shape != (2, 6) or not (abs(params) <= 7).all():
                raise ValueError(f"invalid refit parameters {src} {i}")
            training = random_training(rosters[src], i)
            diagnostics[i] = projected_gradient(record["theta"], training)
        max_error = {i:0. for i in SELECTED}
        for unit, cells in sorted(rosters[dst].items()):
            vectors, weights = target(cells)
            for i in SELECTED:
                record = records[i]
                distributed = score(2, record["theta"][0], vectors, weights)
                step = score(3, record["theta"][1], vectors, weights)
                difference = abs(step-distributed-record["scores"][unit])
                if not difference <= 1e-9:
                    raise ValueError(f"score discrepancy {src} {i} {unit} {difference}")
                max_error[i] = max(max_error[i], difference)
        for i in SELECTED:
            print(src, "to", dst, "index", i, "units", len(rosters[dst]),
                  "maximum error", f"{max_error[i]:.4g}",
                  "source projected gradients", *(f"{v:.4g}" for v in diagnostics[i]))


if __name__ == "__main__":
    import sys
    run(*sys.argv[1:])
