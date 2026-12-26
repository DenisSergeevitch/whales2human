"""Reconcile our release filters with #3261 and #3284, without changing p."""

import argparse
import subprocess
from tempfile import TemporaryDirectory
import csv
from decimal import Decimal
import json
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import archives
import endpoint as ep
from replay import digest
from summary import compare
import tick_check

SHARED = {1243, 2005, 2006, 2111, 4792, 4793}
U = ep.U


def w01_entry(gaps):
    # Reproduce closing.py's two-stage screening on the birth CSV only.
    def enters(v):
        if len(v) < 8 or min(v[:8]) < 0.015 - 1e-8 or max(v[:2]) > 0.23 + 1e-7:
            return False
        i = int(v[1] > v[0])
        group = v[i + 1 : i + 7] if v[i] >= 0.1 - 1e-10 else v[:6]
        return 0.030 <= median(group) <= 0.060

    v = [round(Decimal(g) * 10**9 / U) / 10**9 for g in gaps]
    return enters(v) and max(v[:2]) <= 0.23 + 1e-10 and enters([round(x, 7) for x in v])


def catalogue_samples(data):
    samples = {}
    birth = {}
    w01 = {}
    with (data / "S05" / "Haifa_annotations.csv").open(
        encoding="utf-8-sig", newline=""
    ) as f:
        for line, row in enumerate(csv.DictReader(f), 2):
            v = [int(Decimal(row[f"ICI{i}"]) * U) for i in range(1, 40)]
            while v and not v[-1]:
                v.pop()
            if not v or min(v) <= 0:
                continue
            rec = ("2023-07-08", tuple(v), 0)
            if len(v) < 39:
                birth[line] = rec
            if w01_entry(v):
                w01[line] = rec
    assert len(w01) == 96 and SHARED <= w01.keys()
    samples["birth"] = list(birth.values())
    samples["birth_without_shared"] = [v for k, v in birth.items() if k not in SHARED]
    samples["rapid_from_nine"] = [v for k, v in w01.items() if k not in SHARED]

    extra, _ = archives.extra(data)
    all_rows = extra["S28V"]
    assert sum(min(g) < U // 100000 for _, g, _ in all_rows) == 3
    for k, selection in [
        ("Caribbean", all_rows),
        ("Caribbean_3_10", [r for r in all_rows if len(r[1]) < 10]),
    ]:
        samples[k] = selection
        samples[k + "_without_tiny"] = [
            r for r in selection if min(r[1]) >= U // 100000
        ]
    original = []
    with (data / "S782M" / "data_MedSpermWhales_AnalysedCodas.csv").open(
        encoding="utf-8-sig"
    ) as f:
        for r in csv.DictReader(f):
            if r["codacontam"] != "clean":
                continue
            g = archives.gaps(r, int(r["nclicks"]), 9)
            if g:
                original.append((r["date"], g, 0))
    samples["Med_with_repeats"] = original
    samples["Med"] = extra["S782M"]
    return samples


def confirm(rows_by_name, training, values, rscript):
    with TemporaryDirectory() as tmp:
        sample = Path(tmp) / "intervals.csv"
        with sample.open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "ticks"])
            writer.writerows(("train", " ".join(map(str, g))) for g in training)
            for key, rows in rows_by_name.items():
                writer.writerows((key, " ".join(map(str, g))) for _, g, _ in rows)
        result = subprocess.run(
            [
                rscript.resolve(),
                "--vanilla",
                Path(__file__).with_name("verify_filters.R").resolve(),
                sample,
            ],
            cwd=tmp,
            capture_output=True,
            check=True,
            text=True,
        )
        checked = list(csv.DictReader(result.stdout.splitlines()))
        assert len(checked) == len(values) and {z["panel"] for z in checked} == set(
            values
        )
        error = max(
            abs(values[v["panel"]][k] - float(v[k]))
            for k in ("count", "oracle")
            for v in checked
        )
        assert error < 1e-8
        print(
            f"R comparison: {len(checked) * 2} estimates, maximum error {error:.3g}",
            file=sys.stderr,
        )


def measure(data, rscript=None):
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    manifest = Path(__file__).with_name("INPUTS.sha256").read_text()
    for line in manifest.splitlines():
        wanted, path = line.split()
        key = Path(path).relative_to("data")
        if key.parts[0] not in {
            "S01",
            "S19A",
            "deployments.csv",
            "S05",
            "S28V",
            "S782M",
        }:
            continue
        if ".." in key.parts or digest(data / key) != wanted:
            raise ValueError(path)
    _, calls = tick_check.older(data)
    scale = tick_check.S // U
    training = [tuple((y - x) // scale for x, y in zip(r, r[1:])) for _, r in calls]
    estimator = ep.Integral(ep.Estimate(training))
    points = {}
    panels = catalogue_samples(data)
    for label, rows in panels.items():
        start = 9 if label == "rapid_from_nine" else 3
        z = ep.evaluate(rows, estimator, start, U)
        points[label] = {
            k: z[k] for k in ("rows", "prefixes", "count", "oracle", "reduction")
        }
    if rscript:
        confirm(panels, training, points, rscript)
    return points


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("data", type=Path)
    cli.add_argument("--rscript", type=Path)
    args = cli.parse_args()
    result = measure(args.data, args.rscript)
    compare(result, json.loads(Path(__file__).with_name("filters.json").read_text()))
    print(json.dumps(result, indent=2, allow_nan=False))
