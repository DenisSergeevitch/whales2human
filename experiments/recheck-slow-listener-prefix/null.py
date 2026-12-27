"""Post hoc season and recording-length matched rotation control for #3045."""
from collections import defaultdict
from fractions import Fraction
import csv
import io
from math import ceil, floor
from pathlib import Path
import random
import runpy
import sys


def rotations(data):
    strata = defaultdict(list)
    for season in (2022, 2024):
        lengths = {r["recording"]: int(r["seconds"]) for r in data[season, "recordings"]}
        by_recording = defaultdict(list)
        for row in data[season, "bouts"]:
            by_recording[row["recording"]].append(row)
        for recording in sorted(by_recording):
            strata[season, lengths[recording] < 400].append((recording, by_recording[recording]))
    if any(len(pool) < 2 for pool in strata.values()):
        raise ValueError("Every stratum needs another recording")
    return dict(sorted(strata.items()))


def run():
    score = runpy.run_path(str(Path(__file__).with_name("score.py")))
    original = score["tables"]()
    data = {key: rows if key[0] in (2022, 2024) else [] for key, rows in original.items()}
    strata = rotations(data)
    for seed in range(-1, 400):
        if seed >= 0:
            rng = random.Random(seed)
            for season in (2022, 2024):
                data[season, "bouts"] = []
            for (season, _), pool in strata.items():
                offset = rng.randrange(1, len(pool))
                for i, (recording, _) in enumerate(pool):
                    _, donor = pool[(i + offset) % len(pool)]
                    data[season, "bouts"].extend(dict(row, recording=recording) for row in donor)
        cases, _ = score["select"](data)
        totals = score["mean_by_class"](cases)
        yield (seed, *totals, sum(r.group == "impossible" for r in cases))


def metrics(row):
    _, n, total, n_cert, total_cert, n_impossible = row
    certified = Fraction(total_cert, 12 * n_cert)
    return certified, certified - Fraction(total, 12 * n), Fraction(n_impossible, n)


def main():
    rows = list(run())
    if sys.argv[1:] == ["--draws"]:
        out = io.StringIO()
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(("seed", "n", "numerator", "n_certified", "certified_numerator", "n_impossible"))
        writer.writerows(rows)
        print(out.getvalue(), end="")
        return
    if sys.argv[1:]:
        raise SystemExit("usage: null.py [--draws]")
    observed = metrics(rows[0])
    for label, target, draws in zip(("Certified contrast", "Certified minus all", "Impossible share"),
                                    observed, zip(*(metrics(row) for row in rows[1:]))):
        ordered = sorted(draws)
        n = len(ordered)
        lo, hi = ordered[floor(0.025 * (n - 1))], ordered[ceil(0.975 * (n - 1))]
        tail = sum(x <= target for x in ordered)
        print(f"{label}: observed {float(target):+.6f}, null mean {float(sum(ordered) / n):+.6f}, "
              f"central 95% [{float(lo):+.6f}, {float(hi):+.6f}], "
              f"null <= observed {tail}/{n}")


if __name__ == "__main__":
    main()
