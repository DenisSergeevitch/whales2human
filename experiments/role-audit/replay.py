"""Reconstruct the study from original files, writing only to a fresh external directory."""

import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
import runpy
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from brackets import verify
from check import check, require
from graph import abstract, load_graph
from score import HERE, ROOT, read, training, models, pins, ticks
from stream import classify, breakdown, face, check_coverage
from stress import probes, triples

BIFF = "0ed9c3354d0ddb6d7359bc5d4e776a798de44ea8281caf084a098401e3d459b0"


def second_reader(data, clips):
    path = ROOT / "experiments/s04_biff.py"
    require(sha256(path.read_bytes()).hexdigest() == BIFF, "unexpected BIFF reader")
    reader = runpy.run_path(str(path))["read_first_sheet"]
    for rec, rows in clips.items():
        cells = reader(data / "S04" / (rec + ".xls"))
        decoded = []
        for i in range(1, 1 + max(r for r, c in cells)):
            t = tuple(
                ticks(float(v))
                for (r, c), v in sorted(cells.items())
                if i == r and c >= 4 and v not in ("", None)
            )
            if (
                len(t) >= 3
                and len(t) == int(cells[i, 0])
                and all(a < b for a, b in zip(t, t[1:]))
            ):
                decoded.append((int(cells[i, 1]), t))
        require(decoded == [(int(r.wearer), r.clicks) for r in rows], "inconsistent worksheet")


def fresh(folder, data):
    if folder.exists() or any(
        parent in folder.parents
        for parent in [
            ROOT,
            data,
            (data / "S04").resolve(),
            (data / "S19A").resolve(),
            (data / "S01").resolve(),
        ]
    ):
        raise ValueError("choose a fresh output outside the checkout and inputs")
    folder.mkdir(mode=0o700)
    private = folder / "private"
    private.mkdir(mode=0o700)
    return private


def run(data, out, extensions):
    private = fresh(out, data)
    train, clips, ends = read(data)
    second_reader(data, clips)
    design, training_counts = training(train)
    fits = models(design)
    base, counts, x, p = classify(clips, ends, fits, private=private)
    np.savetxt(private / "train.csv", design, delimiter=",", fmt="%.17g")
    np.savetxt(private / "predictions.csv", np.column_stack((p, x)), delimiter=",", fmt="%.17g")
    check_coverage(clips, {r: all(s.n > 0 for s in base[r, ()]) for r in clips})
    groups, families = face(clips, base)
    with (private / "fail.csv").open("x") as f:
        table = csv.writer(f)
        table.writerow(["a", "b"])
        table.writerows((e[0], e[-1]) for e in sorted(families[-1]))
    actual, order = abstract(groups, families[2], families[0])
    expected, proof = load_graph()
    require(actual == expected, "reconstructed incidence graph differs")
    bounds = verify(groups, families, "none")
    no_march = classify(clips, ends, models(training(train, "sw061b")[0]), base_only=True)[0]
    result = dict(
        training=training_counts,
        may=counts,
        forecasts=breakdown(clips, base),
        distinct_inputs=len(x),
        local_variants=len(base),
        assignments=1 + len(groups) * (len(groups) + 1) // 2,
        risk=check(actual, proof),
        bounds=bounds,
        omit_training_date=breakdown(clips, no_march),
        controls=probes(clips, base, families[0], order, proof),
        third_error=triples(clips, ends, fits, base, order, proof),
    )
    if extensions:
        from insertions import stress

        result["insertions"] = stress(data, private, clips, ends, fits, base)
    pins(data, "inputs.sha256")
    (out / "results.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    return result, clips, groups, order, proof


def verify_result(result, expected, extensions):
    expected = dict(expected)
    if not extensions:
        del expected["insertions"]
    require(result == expected, "mismatch with published results")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--insertions", action="store_true")
    cli.add_argument("--panel", type=int, choices=(51, 80))
    args = cli.parse_args()
    if not __debug__:
        cli.error("keep assertions enabled")
    data, out = args.data.resolve(strict=True), args.out.resolve()
    result, clips, groups, order, proof = run(data, out, args.insertions)
    verify_result(result, json.loads((HERE / "expected.json").read_text()), args.insertions)
    if args.panel:
        from panel import prepare

        prepare(data, out, clips, groups, order, proof, args.panel)
    print(result["assignments"], "role assignments. All requested results match.")


if __name__ == "__main__":
    main()
