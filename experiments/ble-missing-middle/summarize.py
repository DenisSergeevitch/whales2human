"""Read the committed case-level results with Python alone. Give each nonempty file pair equal weight."""

import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path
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
    by_block = {k: [100 * mean(col) for col in zip(*v, strict=True)] for k, v in groups.items()}
    avg = [mean(col) for col in zip(*by_block.values(), strict=True)]
    return avg, by_block


def show(label, rows):
    v, _ = rates(rows)
    print(
        f"{label:12} {len(rows):4d}",
        *[f"{a:6.2f}" if rows[0]["ms"] != "32" or k in (1, 2, 8, 9, 10) else "     -" for k, a in enumerate(v)],
    )
    return v


def report(rows):
    main = [r for r in rows if int(r["ms"]) < 4]
    counts = Counter(r["block"] for r in main)
    avg, groups = rates(main)
    print("Donor pairs by block", [(k, v // 12) for k, v in counts.items()])
    totals = dict(zip(KEYS, map(sum, zip(*(flags(r) for r in main), strict=True)), strict=True))
    for label in ("multi8", "multi2", "pair2"):
        totals[label] = int(2 * totals[label])
    print("Primary raw counts (two solo trials per setting for multi8, multi2, pair2)", totals)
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
    loo = [[mean(col) for col in zip(*(v for k, v in groups.items() if k != skip), strict=True)] for skip in groups]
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
    print("Failed criteria", [k for k, passed in rules.items() if not passed])
    return sum(v >= 48 for v in counts.values()) >= 6, all(rules.values())


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("mix.csv")
    with path.open() as f:
        grid = list(csv.DictReader(f))
    results = []
    for year in ("2023", "2024"):
        rows = [r for r in grid if r["year"] == year]
        print("\nDeployment", year)
        results.append(report(rows) if len({r["block"] for r in rows}) >= 2 else (False, False))
    if not all(v[0] for v in results):
        print("Inconclusive")
    else:
        print("Pass" if all(v[1] for v in results) else "Retire this version")
