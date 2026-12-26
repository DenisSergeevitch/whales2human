"""Audit T-1242 on the fourteen reused S19A views. See plan.md."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.sparse.csgraph import connected_components

VIEWS = "106a 114b 119a 061b 078a 085a 090a 091b 097a 100b 103a 115b 133b 134a".split()
DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
SEC = 10**9


@dataclass(frozen=True)
class Mark:
    row: int
    role: int
    bout: str
    t: int
    end: int | None
    n: int
    focal: str


def load(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected S19A version")
    records = defaultdict(list)
    with path.open() as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            view = r["Tag"][2:]
            if view not in VIEWS:
                continue
            t = round(Decimal(r["TsTo"]) * SEC)
            n = int(r["nClicks"])
            gaps = [round(Decimal(r[f"ICI{j}"]) * SEC) for j in range(1, min(41, n))]
            end = t + sum(gaps) if n <= 40 and all(g > 0 for g in gaps) else None
            records[view, r["REC"]].append(Mark(i, int(r["Whale"]), r["Bout"], t, end, n, r["Focal"] or "missing"))
    return records


def select(seq, counts, include_equal):
    prior = {}
    for b in sorted(seq, key=lambda m: (m.t, m.row)):
        p = prior.get(b.role)
        prior[b.role] = b
        if p is None or b.t - p.t > 60 * SEC:
            counts["no_recent"] += 1
            continue
        if p.end is None or p.end > b.t or p.t == b.t:
            counts["bad_prior"] += 1
            continue
        other = [m for m in seq if m.role != b.role]
        inside = [m for m in other if p.t < m.t < b.t]
        if any(m.end is None for m in inside):
            counts["unknown"] += 1
            continue
        eligible = sorted((m for m in inside if m.end <= b.t - SEC // 4),
                          key=lambda m: m.end)
        if not eligible:
            counts["no_cue"] += 1
            continue
        a = eligible[-1]
        runner = eligible[-2].end if len(eligible) > 1 else None
        if runner == a.end or any(m.t in (b.t, p.t) for m in other):
            counts["tie"] += 1
            continue
        if p.n == a.n:
            counts["equal"] += 1
        else:
            counts["unequal"] += 1
        if p.n != a.n or include_equal:
            yield p, a, b, runner


def audit(group, local, timing, details):
    size = len(group)
    ok = np.ones((size, size), dtype=bool)
    hit = np.zeros_like(ok)
    for i, (p, a, b, runner) in enumerate(group):
        for j, (_, donor, _, _) in enumerate(group):
            end = a.t + donor.end - donor.t
            if timing and (end > b.t - SEC // 4 or (runner is not None and end <= runner)):
                ok[i, j] = False
            hit[i, j] = abs(b.n - donor.n) < abs(p.n - donor.n)
    assert ok.diagonal().all()
    # Each feasible permutation is a union of cycles, including self loops.
    _, label = connected_components(ok, directed=True, connection="strong")
    possible = ok & (label[:, None] == label[None, :])
    flip = (possible & (hit != hit.diagonal()[:, None])).any(axis=1)
    observed = hit.diagonal()
    for i, (p, a, b, _) in enumerate(group):
        varied = any(group[j][1].n != a.n for j in np.flatnonzero(possible[i]))
        if details:
            print("diagnostic", b.row, int(observed[i]), int(flip[i]), int(varied), b.focal)
            opposite = np.flatnonzero(possible[i] & (hit[i] != observed[i]))
            print("case", p.row, a.row, b.row, int(observed[i]), int(flip[i]),
                  group[opposite[0]][1].row if len(opposite) else "-")

    def optimum(cost):
        i, j = linear_sum_assignment(np.where(ok, cost, np.inf))
        assert ok[i, j].all()
        return int(hit[i, j].sum())

    result = Counter(rows=size, hits=int(observed.sum()), forced=int((observed & ~flip).sum()),
                     flips=int(flip.sum()), low=optimum(hit), high=optimum(~hit))
    if not local and not timing:
        result["expected"] = Fraction(int(hit.sum()), size)
    return result


def report(label, c):
    print(label, *(c[k] for k in "rows hits forced flips low high".split()),
          f"{float(c['expected']):.4f}" if "expected" in c else "")


def main(path, details, include_equal):
    records = load(path)
    marks = [m for seq in records.values() for m in seq]
    if details:
        for view in VIEWS:
            subset = [m for (v, _), seq in records.items() if v == view for m in seq]
            print("view", view, len(subset), min(m.t for m in subset) / SEC,
                  max(m.t for m in subset) / SEC)
    counts = Counter()
    rows = [(view, rec, triple) for (view, rec), seq in records.items()
            for triple in select(seq, counts, include_equal)]
    print("records marks clicks", len(records), len(marks), sum(m.n for m in marks))
    print(dict(counts))
    print("panel rows hits forced flippable min max [parent mean]")
    for name in ("count", "local", "timing", "both", "no061b00", "separate"):
        if include_equal and name not in ("count", "both"):
            continue
        local, timing = name not in ("count", "timing"), name not in ("count", "local")
        groups = defaultdict(list)
        for view, rec, triple in rows:
            p, a, b, _ = triple
            if name == "no061b00" and rec == "sw061b00":
                continue
            if name == "separate" and a.t < p.end:
                continue
            key = (view, rec, p.role, a.role, p.n)
            if local:
                key += (a.bout if a.bout and p.bout == a.bout == b.bout else b.row,)
            groups[key].append(triple)
        dates = {v: Counter() for v in VIEWS}
        for key, g in groups.items():
            dates[key[0]].update(audit(g, local, timing, details and name == "both"))
        total = Counter()
        for c in dates.values():
            total.update(c)
        report(name, total)
        if name == "both":
            for v, c in dates.items():
                report(v, c)
            drop = [total - c for c in dates.values()]
            ratios = [c["forced"] / c["hits"] for c in drop]
            print("drop range", min(ratios), max(ratios))
            report("omit adjacent", total - dates["090a"] - dates["091b"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--all", action="store_true", help="include equal starts")
    parser.add_argument("--rows", action="store_true", help="print private audit details")
    args = parser.parse_args()
    main(args.path, args.rows, args.all)
