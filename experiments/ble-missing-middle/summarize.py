"""Read the committed case-level results with Python alone. Give each nonempty file pair equal weight."""

import argparse
import csv
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from random import Random
from statistics import mean

KEYS = ["model", "8ms", "2ms", "rev", "A", "B", "noise", "copy", "multi8", "multi2", "pair2", "skip"]


def flags(r):
    # A and B have two more bits indicating multiple nearby peaks even from a similar direction.
    return [
        r["dual"] == "1",
        r["peaks"][0] == "1",
        r["peaks"][1] == "1",
        r["reverse"] == "1",
        *(r[k] == "1" for k in ("Aonly", "Bonly", "noise", "copy")),
        *((int(r["A"][i]) + int(r["B"][i])) / 2 for i in (2, 3)),
        (int(r["A"][1]) + int(r["B"][1])) / 2,
        r["dual"] == "-1",
    ]


def rates(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r["block"]].append(flags(r))
    by_block = {k: [100 * mean(col) for col in zip(*v)] for k, v in groups.items()}
    avg = [mean(col) for col in zip(*by_block.values())]
    return avg, by_block


def show(label, rows):
    v, _ = rates(rows)
    print(
        f"{label:12} {len(rows):4d}",
        *[f"{a:6.2f}" if rows[0]["ms"] != "32" or k in (1, 2, 8, 9, 10) else "     -" for k, a in enumerate(v)],
    )
    return v


def report(rows, cancel):
    main = [r for r in rows if int(r["ms"]) < 4]
    counts = Counter(r["block"] for r in main)
    avg, groups = rates(main)
    print("Donor pairs by block", [(k, v // 12) for k, v in counts.items()])
    totals = dict(zip(KEYS, map(sum, zip(*(flags(r) for r in main)))))
    for label in ("multi8", "multi2", "pair2"):
        totals[label] = int(2 * totals[label])
    print("Primary raw counts (two solo trials per setting for multi8, multi2, pair2)", totals)
    if not cancel:
        print("Which tests passed (relative, absolute)", dict(sorted(Counter(r["tests"] for r in main).items())))
    print("Primary settings", len(main), "reversed abstain", sum(r["reverse"] == "-1" for r in main))
    print("Group           n", *[f"{name:>6}" for name in KEYS])
    show("0-3ms", main)
    for db in ["-6", "0", "6"]:
        show("  B " + db + "dB", [r for r in main if r["db"] == db])
    for block in counts:
        show("  block " + block, [r for r in main if r["block"] == block])
    show("4-7ms", [r for r in rows if 4 <= int(r["ms"]) < 8])
    for ms in (*range(8), 32):
        show(f"  {ms}ms", [r for r in rows if int(r["ms"]) == ms])
    loo = [[mean(col) for col in zip(*(v for k, v in groups.items() if k != skip))] for skip in groups]
    gain = [v[0] - v[2] for v in loo]
    print(
        f"Leave-one-block model {min(v[0] for v in loo):.2f} to {max(v[0] for v in loo):.2f} percent, lead over 2ms {min(gain):+.2f} to {max(gain):+.2f} pp"
    )
    print(f"Primary lead over 2ms {avg[0] - avg[2]:+.2f} pp, over reversal {avg[0] - avg[3]:+.2f} pp")
    rules = {
        "half recovered": avg[0] >= 50,
        "lead over 2ms": avg[0] - avg[2] >= 20,
        "lead over reversed": avg[0] - avg[3] >= 20,
        "controls": max(avg[4:8]) <= 5,
        "all omissions": min(gain) > 0,
    }
    specific = None
    if cancel:
        rng = Random(3326)
        values = [v[0] for v in groups.values()]
        boot = sorted(sum(rng.choices(values, k=len(values))) / len(values) for _ in range(20000))
        print(f"Exploratory block resampling, middle 95% of recoveries {boot[500]:.2f} to {boot[19499]:.2f}%")
        decoys = defaultdict(list)
        for r in main:
            if r["decoy"] != "-":
                decoys[r["block"]].append(r["decoy"] == "1")
        n = sum(map(len, decoys.values()))
        hits = sum(map(sum, decoys.values()))
        false = mean(mean(g) for g in decoys.values()) if n else float("nan")
        print(f"Real decoy positives {hits}/{n} of {len(main)} possible, {100 * false:.2f}% block-weighted")
        specific = "inconclusive" if n < 0.9 * len(main) else ("pass" if false <= 0.05 else "fail")
        print("Additional specificity criterion", specific)
    print("Failed criteria", [k for k, passed in rules.items() if not passed])
    return sum(v >= 48 for v in counts.values()) >= 6, all(rules.values()), specific


def check_grid(rows):
    observed = defaultdict(Counter)
    for r in rows:
        observed[r["year"], r["block"], r["rank"], r["a"], r["b"]][int(r["ms"]), int(r["db"])] += 1
    expected = Counter(product((*range(8), 32), (-6, 0, 6)))
    if not observed or any(cell != expected for cell in observed.values()):
        raise ValueError("incomplete or duplicated grid")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=Path(__file__).with_name("mix.csv"))
    parser.add_argument("--cancel", action="store_true", help="score cancellation instead of the hidden hydrophone")
    args = parser.parse_args()
    with args.path.open() as f:
        grid = list(csv.DictReader(f))
    check_grid(grid)
    if args.cancel:
        for r in grid:
            r.update(
                dual=r["both"],
                Aonly=r["onlyA"],
                Bonly=r["onlyB"],
                noise=r["background"],
                copy=r["delayed"],
                reverse=r["conjugate"],
            )
    results = []
    test = {r["year"] for r in grid} == {"2022", "VAC2019-510"}
    if not test and {r["year"] for r in grid} != {"2023", "2024"}:
        raise ValueError("need both deployments of one panel")
    if args.cancel:
        print("Cancellation on", "test data" if test else "development data")
    for year in ("2022", "VAC2019-510") if test else ("2023", "2024"):
        rows = [r for r in grid if r["year"] == year]
        print("\nDeployment", year)
        results.append(report(rows, args.cancel) if len({r["block"] for r in rows}) >= 2 else (False, False, None))
    if not all(v[0] for v in results):
        print("Inconclusive")
    elif args.cancel:
        print("Overlap criterion across deployments", "pass" if all(v[1] for v in results) else "fail")
        status = {v[2] for v in results}
        print(
            "Real decoy criterion across deployments",
            "inconclusive" if "inconclusive" in status else ("fail" if "fail" in status else "pass"),
        )
        if not test:
            print("Exploratory only")
    else:
        print("Pass" if all(v[1] for v in results) else "Retire this version")
