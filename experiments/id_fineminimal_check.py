"""Independent enumeration of the two remaining February 3 comparisons."""
import csv
from collections import defaultdict, Counter
from itertools import product, islice
from pathlib import Path
import sys

import numpy as np


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


here = Path(__file__).resolve().parent
inputs = Path(sys.argv[1])
meta = {r["clip"]: r for r in read(inputs / "id-audioindependence-components.csv")}
clean = {r["clip"] for r in read(inputs / "id-audioscreen-clips.csv") if int(r["keep"])}
lags = defaultdict(list)
row_ids = defaultdict(list)
for index, row in enumerate(read(here / "id-audioguardfineties-lags.csv"), 1):
    values = lags[row["clip"]]
    row_ids[row["clip"]].insert(0 if int(row["chosen"]) else len(values), index)
    values.insert(0 if int(row["chosen"]) else len(values), float(row["fine"]))


def check(rival):
    query, first = "216", "172"
    excluded = {meta[k]["component"] for k in (first, rival)}
    assert all(meta[k]["label"] != meta[query]["label"] for k in (first, rival))
    history = defaultdict(list)
    for row in read(inputs / "id-audiolink-triples.csv"):
        triple = [row[k] for k in ("query", "same", "rival")]
        if row["day"] >= meta[query]["day"] or not set(triple) <= clean:
            continue
        if excluded.isdisjoint(meta[k]["component"] for k in triple):
            history[row["day"]].append(list(map(int, triple)))
    assert len(history) >= 2
    active = {str(i) for day in history.values() for tri in day for i in tri}
    active.update([query, first, rival])
    vary = sorted(i for i in active if len(lags[i]) > 1)
    original = np.zeros(1 + max(map(int, active)))
    for i in active:
        original[int(i)] = lags[i][0]
    cases = product(*(range(len(lags[i])) for i in vary))
    centers = defaultdict(dict)
    for row in read(here / "id-finepolicy-choices.csv"):
        i = row["clip"]
        centers[row["policy"]][i] = row_ids[i].index(int(row["set_row"]))
    counts = defaultdict(Counter)
    seen = 0
    while batch := list(islice(cases, 1024)):
        seen += len(batch)
        indices = np.array(batch)
        values = np.tile(original, (len(batch), 1))
        for j, i in enumerate(vary):
            values[:, int(i)] = np.take(lags[i], indices[:, j])
        daily = []
        for triples in history.values():
            q, a, b = np.array(triples).T
            left = abs(values[:, q] - values[:, a])
            right = abs(values[:, q] - values[:, b])
            daily.append(np.median(np.minimum(left, right), axis=1))
        left = abs(values[:, int(query)] - values[:, int(first)])
        right = abs(values[:, int(query)] - values[:, int(rival)])
        issued = (left != right) & (np.minimum(left, right) <= np.median(daily, axis=0))
        for name, center in centers.items():
            changed = indices[issued] != [center[i] for i in vary]
            counts[name].update(np.count_nonzero(changed, axis=1).tolist())
    expected_minima = {
        row["policy"]: int(row["min_changes"])
        for row in read(here / "id-finedeviation-search.csv")
        if row["query"] == query and row["pair"] == f"{first} {rival}"
    }
    expected_minima["original"] = expected_minima["high_high"]
    assert {name: min(hist) for name, hist in counts.items()} == expected_minima
    for name, hist in counts.items():
        print(rival, name, min(hist), hist[min(hist)])
    counts = counts["original"]
    return seen, min(counts), counts[min(counts)], sum(counts.values())


for rival, expected in (("185", (165888, 5, 6, 4416)), ("196", (165888, 6, 4, 1152))):
    result = check(rival)
    assert result == expected, result
    print("172", rival, *result)
