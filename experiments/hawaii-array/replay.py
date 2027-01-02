"""One-minute reproduction. Keep inputs and results outside this repository."""

import csv
import sys
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import native
import ocean
import sixproof
import stackcheck
import threewaves
import vertical
from common import table


def replay(folder, out):
    catalog = Path(__file__).resolve().parent.parent
    out.mkdir(parents=True, exist_ok=False)
    rows = ocean.get(folder, catalog, folder)
    table(out, "double.tsv", rows)
    print("Selected pulse-channel pairs:", len(rows), ocean.digest(out / "double.tsv"))
    sixproof.run(out)
    native.run(folder / ocean.manifest(catalog)[1]["filename"], rows, out)
    vertical.run(out)
    stackcheck.run(out)
    threewaves.run(folder, catalog, out)
    with (out / "pressure.tsv").open() as f:
        cells = {
            (r["pos"], r["ch"], r["foil_us"]): r
            for r in csv.DictReader(f, delimiter="\t")
            if r["radius_us"] == "350" and float(r["low"]) == 0.25
        }
    assert len(cells) == 36
    matched = [(r, cells[i, k, "1500"]) for (i, k, foil), r in cells.items() if foil == "0"]
    for column, counts in [("one_model", [5, 17, 18]), ("second_model", [18, 18, 18])]:
        assert [sum(float(r[column]) <= scale for r, _ in matched) for scale in (1, 2, 4)] == counts
    assert all(float(d["second_model"]) <= 1 for _, d in matched)
    better = sum(float(d["second_model"]) < float(r["second_model"]) for r, d in matched)
    print("Shifted third window improves", better, "of", len(matched), "cells.")
    assert better == 15


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python -IB replay.py INPUT_DIRECTORY NEW_OUTPUT_DIRECTORY")
    replay(*map(Path, sys.argv[1:]))
