"""Post hoc decomposition of transfer into source and target pairing."""
import json
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from runpy import run_path

import numpy as np

base = Path(__file__).parent
check = run_path(str(base/"check.py"))
weight = run_path(str(base/"weights.py"))["edge_weight"]


def enumerate_cell(rows):
    valid, zeros = [], set()
    for (i, x), (j, y) in combinations(rows, 2):
        u = check["direction"](x, y)
        if u is not None:
            valid.append((i, j, u))
        else:
            if i in zeros or j in zeros:
                raise ValueError("overlapping zero edges")
            zeros.update((i, j))
    return valid, zeros


def integration(rows_by_cell):
    cells = [enumerate_cell(rows) for rows in rows_by_cell]
    sizes = tuple((len(rows), len(zeros)//2) for rows, (_, zeros) in zip(rows_by_cell, cells))
    vectors, masses, counts, census = [], [], Counter(), []
    for cell, (valid, zero_endpoints) in enumerate(cells):
        cache = {}
        n = sizes[cell][0]
        inclusion = 1/(n-1+n%2)
        for i, j, u in valid:
            hit = (i in zero_endpoints) + (j in zero_endpoints)
            if hit not in cache:
                cache[hit] = weight(sizes, cell, hit)
            p = cache[hit]
            counts[p] += 1
            vectors.append(u)
            masses.append(float(p))
            census.append(inclusion)
    if sum(p*n for p, n in counts.items()) != 1:
        raise ArithmeticError("expected edge weights do not sum to one")
    census = np.array(census)
    return np.array(vectors), np.array(masses), census/census.sum(), sizes


def predictions(theta, vectors):
    values = []
    for k in range(5):
        matrices = list(check["components"](k, theta[min(k, 3)]))
        mixture = sum(check["density"](m, vectors) for m in matrices) / len(matrices)
        values.append(np.log(mixture))
    return np.array(values)


def contrasts(values):
    return values[..., 3:4] - values[..., [2, 4, 1]]


def compare(records, path):
    todo = records.copy()
    worst = 0.
    for line in path.read_text().splitlines():
        fields = line.split("\t")
        key = tuple(fields[:5])
        row = np.array(fields[5:], dtype=float)
        if key not in todo or row.shape != (5,):
            raise ValueError(f"invalid score record {key}")
        error = np.max(abs(todo.pop(key)-row))
        if not error <= 1e-9:
            raise ValueError(f"score disagreement {key} {error}")
        worst = max(worst, error)
    if todo:
        raise ValueError(f"{len(todo)} missing rows")
    print("census unit scores", len(records)*5, f"maximum discrepancy {worst:.4g} nats")


def run(pacific, dominica, out, diagnostic=None):
    _, vectors = check["reconstruct"](pacific, dominica)
    removed = {int(r[k]) for _, r in check["read"]("tools/coda-pairs.csv", "pairs")
               if r["table"] == "DominicaCodas" for k in ("line", "other_line")}
    fits, records = {}, {}
    for line in (Path(out)/"fits.jsonl").read_text().splitlines():
        row = json.loads(line)
        if row["held"] is None:
            fits[row["test"], row["panel"]] = row
    for test, path in (("S02", pacific), ("S01", dominica)):
        src = "S01" if test == "S02" else "S02"
        census_fit = [json.loads((Path(out)/f"{src}-census-{k}.json").read_text())["theta"]
                      for k in range(4)]
        fits[test, "census"] = {"theta": census_fit}
        by_unit = defaultdict(list)
        cells = check["collect"](path, test, removed)
        for d, group, kind in sorted(cells):
            rows = cells[d, group, kind]
            key = "2015-03-31" if test == "S01" and d == "2015-04-01" else d
            by_unit[key].append(rows)
        if set(by_unit) != set(vectors[test, "random"]):
            raise ValueError("different target units")
        expected = defaultdict(list)
        nonzero, skipped, counts = 0, 0, []
        for unit in sorted(by_unit):
            x, p, ratios, sizes = integration(by_unit[unit])
            for n, c in sizes:
                total = n*(n-1)//2
                counts.append(f"{unit}\t{n}\t{total}\t{total-c}\n")
            nonzero += len(x)
            skipped += sum(c for n, c in sizes)
            for train in ("random", "order", "census"):
                fit = fits[test, train]
                theta = fit["theta"]
                values = predictions(theta, x)
                expected[train, "integrated"].append(np.sum(values*p, axis=1))
                expected[train, "census"].append(np.sum(values*ratios, axis=1))
                for panel in ("random", "order"):
                    u = vectors[test, panel][unit]
                    value = np.mean(predictions(theta, u), axis=1)
                    if panel == train:
                        check_value = fit["scores"][unit]
                        if np.max(np.abs(value-check_value)) > 1e-9:
                            raise ValueError("failed to recover original scores")
                    expected[train, panel].append(value)
        if "".join(counts) != (Path(out)/f"{test}-mass.tsv").read_text():
            raise ValueError(f"cell counts disagree for {test}")
        print("target", test, "units", len(by_unit), "nonzero edges", nonzero, "zero", skipped)
        print("source target distributed matched ramp")
        for (train, panel), values in expected.items():
            if panel != "integrated":
                for unit, scores in zip(sorted(by_unit), values, strict=True):
                    records[src, test, train, panel, unit] = scores
            delta = contrasts(np.array(values))
            print(train, panel, *(f"{v:.9f}" for v in np.mean(delta, axis=0)))
        for train in ("random", "order", "census"):
            diff = np.array(expected[train, "integrated"])-np.array(expected[train, "census"])
            print(train, "max unit gap, score and contrast",
                  f"{np.max(np.abs(diff)):.9g}", f"{np.max(np.abs(contrasts(diff))):.9g}")
    if diagnostic is not None:
        with open(diagnostic, "w", encoding="utf-8") as f:
            for key, row in sorted(records.items()):
                print(*key, *row, file=f, sep="\t")
    else:
        compare(records, Path(out)/"census.tsv")


if __name__ == "__main__":
    if len(sys.argv) not in (4, 5):
        raise SystemExit("usage: pairing.py PacificCodas.csv DominicaCodas.csv OUTPUT [DIAGNOSTIC.tsv]")
    run(*sys.argv[1:])
