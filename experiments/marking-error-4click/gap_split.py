#!/usr/bin/env python3
"""Added after scoring: which of the three gaps holds the squared error? Real tables against the made-up ones of score.py."""

import json
import math
import random
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score  # noqa: E402

DRAWS = 100  # the first 100 of the 1,000 made-up tables behind results.json
BOOTSTRAPS = 2000


def by_date(groups):
    """Sum of squared residuals per gap position, for each date."""
    dates = {}
    for date, calls in groups:
        sums = [sum(column) for column in zip(*calls)]
        t = dates.setdefault(date, [0.0, 0.0, 0.0])
        for call in calls:
            scale = sum(call) / (sum(sums) - sum(call))
            for k in range(3):
                t[k] += (call[k] - scale * (sums[k] - call[k])) ** 2
    return dates


def shares(rows):
    sums = [sum(column) for column in zip(*rows)]
    return [100 * s / sum(sums) for s in sums]


def ranges(draws):
    return [score.band(column) for column in zip(*draws)]


def main():
    paths = {"S782M": Path(sys.argv[1]), "S02": Path(sys.argv[2])}
    saved = json.loads((HERE / "results.json").read_text())
    out = {}
    for table in score.PUBLISHED:
        groups = score.load(table, paths)
        dates = [row for _, row in sorted(by_date(groups).items())]
        rng = random.Random(f"20261227|{table}|dates")
        boot = [shares(rng.choices(dates, k=len(dates))) for _ in range(BOOTSTRAPS)]
        out[table] = {"real": shares(dates), "real_range95": ranges(boot), "made_up": []}
        print(f"{table}: real " + ", ".join(f"{v:.1f}%" for v in out[table]["real"]))

        plans = score.targets(groups)
        a, b, c = score.coefficients(plans)
        _, z = score.evaluate(groups)
        for suffix, floor in score.FLOORS.items():
            t = saved[table + suffix]
            for r in t["levels"]:
                name, mark = r["level"], r["mark_ms"]
                reaches = r["scatter_ok"] and r["range95"][0] <= t["score"] <= r["range95"][1]
                if name not in ("0", "2.8", "true_ms") and not reaches:
                    continue
                error = (0, 0.0, math.sqrt(z / c)) if name == "true_ms" else (mark, math.sqrt((z - mark * mark * a) / b), 0.0)
                draws = []
                for n in range(DRAWS):
                    fake, _ = score.surrogate(plans, random.Random(f"20261226|{table}|{name}|{n}"), floor, *error)
                    draws.append(shares(by_date(fake).values()))
                row = {
                    "smallest_gap_ms": floor,
                    "level": name,
                    "reaches_score": reaches,
                    "median": [statistics.median(column) for column in zip(*draws)],
                    "range95": ranges(draws),
                }
                out[table]["made_up"].append(row)
                print(
                    f"  floor {floor:>2}  {name:>7}{' *' if reaches else '  '} "
                    + "  ".join(f"{m:.1f}% ({lo:.1f} to {hi:.1f})" for m, (lo, hi) in zip(row["median"], row["range95"]))
                )
    (HERE / "gap_split.json").write_text(json.dumps(score.rounded(out), indent=1) + "\n")


if __name__ == "__main__":
    main()
