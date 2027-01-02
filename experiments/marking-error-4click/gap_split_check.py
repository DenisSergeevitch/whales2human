#!/usr/bin/env python3
"""Recount of gap_split.json. Uses only the table reader and weights of check.py, nothing from score.py or gap_split.py."""

import json
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check  # noqa: E402


def squares(groups):
    """One row (date, squared residual of gap 1, 2, 3) per call."""
    for day, calls in groups:
        for i, call in enumerate(calls):
            others = [math.fsum(c[k] for j, c in enumerate(calls) if j != i) for k in range(3)]
            stretch = math.fsum(call) / math.fsum(others)
            yield day, *((v - stretch * o) ** 2 for v, o in zip(call, others))


def percent(rows):
    sums = [math.fsum(row[k] for row in rows) for k in (1, 2, 3)]
    return [100 * s / math.fsum(sums) for s in sums]


def made_up(groups, seed, mark, relative, fixed, floor):
    normal = random.Random(seed).gauss
    for day, calls in groups:
        total = math.fsum(map(math.fsum, calls))
        share = [math.fsum(c[k] for c in calls) / total for k in range(3)]
        new = []
        for call in calls:
            mu = [math.fsum(call) * s for s in share]
            while True:
                late = [normal(0, 1) * mark for _ in range(4)]
                gaps = [m + normal(0, 1) * (relative * m + fixed) - late[k] + late[k + 1] for k, m in enumerate(mu)]
                if min(gaps) > 0 and not any(g < floor and g < m for g, m in zip(gaps, mu)):
                    break
            new.append(gaps)
        yield day, new


def main():
    med, pac = check.read(sys.argv[1], check.HASHES[0], True), check.read(sys.argv[2], check.HASHES[1], False)
    tables = {
        "MED": med,
        "MED_NO_DATE": [c for c in med if c[0] != "2006-08-09"],
        "PAC": pac,
        "PAC_NO_COARSE": [c for c in pac if not c[4]],
    }
    saved = json.loads((HERE / "gap_split.json").read_text())
    assert list(saved) == list(tables)
    compared = 0

    def same(name, got, want):
        nonlocal compared
        assert abs(got - want) <= 2e-5, f"{name}: {got} against {want}"
        compared += 1

    for table, calls in tables.items():
        groups = check.cohort(calls)
        rows = list(squares(groups))
        for got, want in zip(saved[table]["real"], percent(rows)):
            same(table, got, want)
        days = {}
        for row in rows:
            days.setdefault(row[0], []).append(row)
        days = [(day, *(math.fsum(r[k] for r in part) for k in (1, 2, 3))) for day, part in sorted(days.items())]
        rng = random.Random(f"20261227|{table}|dates")
        boot = [percent(rng.choices(days, k=len(days))) for _ in range(2000)]
        for k in range(3):
            for got, want in zip(saved[table]["real_range95"][k], check.interval([b[k] for b in boot])):
                same(table, got, want)

        z = 1.5 * math.fsum(math.fsum(r[1:]) for r in rows) / (3 * len(rows))
        marks, relative, fixed = (check.expected(groups, kind) for kind in ("marks", "percent", "fixed"))
        for r in saved[table]["made_up"]:
            level = r["level"]
            m = 0 if level == "true_ms" else float(level)
            error = (0, 0, (z / fixed) ** 0.5) if level == "true_ms" else (m, ((z - m * m * marks) / relative) ** 0.5, 0)
            draws = [
                percent(list(squares(made_up(groups, f"20261226|{table}|{level}|{n}", *error, r["smallest_gap_ms"]))))
                for n in range(100)
            ]
            for k in range(3):
                column = sorted(d[k] for d in draws)
                same(level, r["median"][k], (column[49] + column[50]) / 2)
                for got, want in zip(r["range95"][k], check.interval(column)):
                    same(level, got, want)
            if r["reaches_score"]:
                low, high = saved[table]["real_range95"][2]
                print(f"{table}, no gap under {r['smallest_gap_ms']} ms, {level} ms: last gap {r['median'][2]:.1f}%, real {low:.1f} to {high:.1f}%")
    print(f"CHECK PASS: {compared} numbers agree")


if __name__ == "__main__":
    main()
