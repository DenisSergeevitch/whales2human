"""Sensitivity to the only new edge at the original lead threshold."""

import csv
from dataclasses import replace
from fractions import Fraction
from itertools import combinations

from curves import groups
from lead import first


def edges(rows, clock, h):
    return [
        (i, j)
        for g in groups(rows)
        for i, j in combinations(g, 2)
        if getattr(rows[j], clock) - rows[i].now == h
    ]


def lock(rows, indices):
    """Keep the original weight and make each locked slot a singleton."""
    return [
        replace(r, block=(r.block, "locked", i)) if i in indices else r for i, r in enumerate(rows)
    ]


def check_edge(root, target, donor, h):
    """Read only the four relevant CSV rows. Round each source interval
    independently with rational arithmetic, as in the frozen timing table.
    """
    with (root / "S01/sperm-whale-dialogues.csv").open(encoding="utf-8-sig", newline="") as f:
        ids = {target.a.row, target.b.row, donor.a.row, donor.b.row}
        rows = {n: r for n, r in enumerate(csv.DictReader(f), 2) if n in ids}

    def t(call, k):
        row = rows[call.row]
        assert (row["Whale"], row["REC"]) == (call.role, call.rec)
        fields = ["TsTo"] + [f"ICI{j}" for j in range(1, k)]
        return sum(round(Fraction(row[key]) * 1_000_000) for key in fields)

    now = t(target.b, 2)
    assert t(donor.b, 2) - now == h["now"]
    assert t(donor.a, 3) - now == h["raw"]
    return t(target.b, 1) - t(target.a, 6)


def audit_limits(root, rows, bank):
    h = {}
    critical = set()
    for clock in ("now", "raw"):
        for anchor in (True, False):
            result = first(rows, clock, anchor)
            print("lead", clock, "zero anchor", anchor, result)
            (entry,) = edges(rows, clock, result["first_us"])
            critical.add(entry)
            previous = h.setdefault(clock, result["first_us"])
            assert previous == result["first_us"]
    ((i, j),) = critical
    target, donor = bank[i], bank[j]
    print(
        "critical edge", donor.b.row, "to", target.b.row, "in", target.b.rec, "A row", target.a.row
    )
    dist, early, late = min(
        (abs(a - b), k, l)
        for k, a in enumerate(target.a.clicks(), 1)
        for l, b in enumerate(list(target.b.clicks())[:3], 1)
    )
    print("closest A and B marks", early, late, "apart (us)", dist)
    assert not target.clear() and donor.clear()
    assert (early, late) == (6, 1)
    assert check_edge(root, target, donor, h) == dist
    assert target.b.rec == donor.b.rec
    return i


def restrictions(rows, bank, i):
    avoid = {k for k, r in enumerate(rows) if not r.clear}
    assert i in avoid and len(avoid) == 83
    for name, data, index in (
        ("one locked", lock(rows, {i}), bank),
        ("83 locked", lock(rows, avoid), bank),
        ("426 only", [r for r in rows if r.clear], [q for q in bank if q.clear()]),
    ):
        for clock in ("now", "raw"):
            r = first(data, clock, True)
            print(name, clock, r, flush=True)
            if r["first_us"] is not None:
                added = edges(data, clock, r["first_us"])
                print(
                    "new edges as B rows (donor, target)",
                    [(index[j].b.row, index[k].b.row) for k, j in added],
                    flush=True,
                )
