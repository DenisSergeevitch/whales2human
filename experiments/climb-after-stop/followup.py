#!/usr/bin/env python3
"""Replay the T-2988 missing-depth audit with the parent's pinned minute tables."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from math import ceil, fsum, isclose, sqrt
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from climb_after_stop import (A, B, BOOT, D, FAST, FULL, Lcg, P, SEED, Y,
                              add, by_group, cases, centre, encounters, load, solve, total)

SCENARIOS = (
    ("constant speed", 0, 0),
    ("A +36 m", 36, 0),
    ("A +72 m", 72, 0),
    ("A and B +72 m", 72, 72),
)


@dataclass(frozen=True)
class Opportunity:
    recording: str
    role: str
    minute: int
    day: str
    predictors: tuple
    observed: float | None

    @property
    def cue(self):
        return "A" if self.predictors[A] else "B" if self.predictors[B] else "reference"

    @property
    def status(self):
        if self.observed is None:
            return "missing"
        return "observed" if abs(self.observed) <= 2 * FAST else "large outcome step"


def roster(seasons):
    """Enumerate before requiring later depth. Return the prior-step exclusions too."""
    all_prior, excluded = [], []
    for season in seasons.values():
        for recording, whales in sorted(season["rec"].items()):
            for role, depths in sorted(whales.items(), key=lambda item: int(item[0])):
                for minute in range(2, season["length"][recording] - 1):
                    early, late = minute - 2, minute - 1
                    if early not in depths or late not in depths:
                        continue
                    company = []
                    for partner in sorted(season["pairs"].get((recording, role), ()), key=int):
                        track = whales[partner]
                        if early in track and late in track:
                            company.append((track[early][0] - track[late][0], minute not in track))
                    if not company:
                        continue
                    prior = depths[early][0] - depths[late][0]
                    depth = depths[late][0]
                    stopped_up = any(stopped and rise >= 0 for rise, stopped in company)
                    stopped_down = not stopped_up and any(stopped for _, stopped in company)
                    predictors = (prior, depth / 100, len(company),
                                  sum(rise for rise, _ in company) / len(company),
                                  int(stopped_up), int(stopped_down))
                    observed = depth - depths[minute + 1][0] if minute + 1 in depths else None
                    row = Opportunity(recording, role, minute, season["day"][recording],
                                      predictors, observed)
                    (excluded if abs(prior) > FAST else all_prior).append(row)
    return all_prior, excluded


def tally(rows):
    counts = Counter((r.cue, r.status) for r in rows)
    statuses = ("observed", "missing", "large outcome step")
    return " | ".join("/".join(str(counts[cue, k]) for k in statuses)
                      for cue in ("A", "B", "reference"))


def projection(row, increment):
    value = 2 * row.predictors[P] + increment
    return min(max(value, -2 * FAST), min(2 * FAST, 100 * row.predictors[D]))


def independent_fit(rows):
    """Orthogonalize columns directly, then solve the triangular factor."""
    original = [[row[col] for row in rows] for col in FULL]
    response = [row[Y] for row in rows]
    unit_columns, triangular = [], []
    for x in original:
        projections = [fsum(a * b for a, b in zip(x, q)) for q in unit_columns]
        residual = x[:]
        for weight, q in zip(projections, unit_columns):
            residual = [a - weight * b for a, b in zip(residual, q)]
        norm = sqrt(fsum(a * a for a in residual))
        unit_columns.append([a / norm for a in residual])
        triangular.append(projections + [norm])
    coefs = []
    for i in reversed(range(len(FULL))):
        rhs = fsum(a * b for a, b in zip(response, unit_columns[i]))
        taken = fsum(coef * triangular[j][i]
                     for coef, j in zip(coefs, reversed(range(i + 1, len(FULL)))))
        coefs.append((rhs - taken) / triangular[i][i])
    return coefs[::-1]


def contrasts(coefs):
    a, b = coefs[FULL.index(A)], coefs[FULL.index(B)]
    return a, b, a - b


def fit(rows, outcomes, groups):
    centered = centre([r.predictors + (y,) for r, y in zip(rows, outcomes, strict=True)],
                      [r.recording for r in rows])
    matrices = list(by_group(centered, [groups[r.day] for r in rows]).values())
    coefficients = solve(total(dict(enumerate(matrices))))
    assert coefficients is not None
    assert all(isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)
               for a, b in zip(coefficients, independent_fit(centered), strict=True))
    estimates = contrasts(coefficients)
    rng = Lcg(SEED)
    draws = []
    for _ in range(BOOT):
        matrix = [[0.0] * 7 for _ in range(7)]
        for _ in matrices:
            matrix = add(matrix, matrices[rng.below(len(matrices))])
        draw = solve(matrix)
        if draw is not None:
            draws.append(contrasts(draw))
    n = len(draws)
    intervals = []
    for values in zip(*draws):
        values = sorted(values)
        intervals.append((values[int(0.025 * n)], values[ceil(0.975 * n) - 1]))
    return estimates, intervals, n, len(matrices)


def report(label, rows, outcomes, groups, scale=1):
    estimates, intervals, valid, ngroups = fit(rows, outcomes, groups)
    fields = [f"{value * scale:+.3f} [{lo * scale:+.3f}, {hi * scale:+.3f}]"
              for value, (lo, hi) in zip(estimates, intervals)]
    print(f"{label}: {' | '.join(fields)} | {len(rows)} rows, {ngroups} groups, {valid}/{BOOT} valid")


def main():
    seasons = load()
    all_prior, excluded = roster(seasons)
    observed = [r for r in all_prior if r.status == "observed"]
    parent = cases(seasons)
    rebuilt_keys = {f"{r.recording}|{r.role}|{r.minute}": r.observed for r in observed}
    assert rebuilt_keys == {r["id"]: r["row"][Y] for r in parent}
    summary = json.loads(Path(__file__).with_name("results.json").read_text())
    # The parent reports depth loss before applying either movement screen.
    raw = all_prior + excluded
    for cue, key in (("A", "after_a"), ("B", "after_b"), ("reference", "otherwise")):
        cue_rows = [r for r in raw if r.cue == cue]
        published = summary["sensitivity"][0]["no_depth_in_minute_after"][key]
        assert [len(cue_rows), sum(r.observed is None for r in cue_rows)] == published

    usable = [r for r in all_prior if r.status != "large outcome step"]
    groups = encounters(r.day for r in usable)
    a_counts = Counter(groups[r.day] for r in usable if r.cue == "A")
    largest = min(a_counts, key=lambda g: (-a_counts[g], g))
    print("Verified parent roster and outcomes, published raw loss counts and all fits by QR.")
    print("Counts by cue (observed/missing/large outcome step): A | B | reference")
    print("Before own prior step screen:", tally(raw))
    print("Excluded by own prior step:", tally(excluded))
    print("After own prior step screen:", tally(all_prior))
    print(f"Full roster: {len(usable)} usable opportunities, {len(groups)} station-days, "
          f"{len(set(groups.values()))} encounters")
    print(f"Largest A encounter: {largest} ({a_counts[largest]} usable A)")
    print("Encounter counts after prior step screen:")
    per_encounter = defaultdict(list)
    for row in all_prior:
        per_encounter[groups[row.day]].append(row)
    for name, part in sorted(per_encounter.items()):
        print(name, tally(part))

    for name, keep in (
        ("Full roster", lambda r: True),
        ("Without largest A encounter", lambda r: groups[r.day] != largest),
        ("Without later AMAR384", lambda r: not (
            r.recording.startswith("AMAR384.") and r.day.startswith("ble")
            and r.day[3:] >= "20191001")),
    ):
        screened = [r for r in all_prior if keep(r)]
        part = [r for r in screened if r.status != "large outcome step"]
        complete = [r for r in part if r.observed is not None]
        missing = [r for r in part if r.observed is None]
        print(f"\n{name}: {tally(screened)}")
        print("Estimates (95% encounter intervals): A vs reference | B vs reference | A minus B")
        report("Observed climb, m", complete, [r.observed for r in complete], groups)
        report("Missing depth, percentage points", part,
               [float(r.observed is None) for r in part], groups, 100)
        for label, a, b in SCENARIOS:
            extra = {"A": a, "B": b, "reference": 0}
            filled = [r.observed if r.observed is not None else projection(r, extra[r.cue])
                      for r in part]
            report(label, part, filled, groups)
            unchanged = Counter(r.cue for r in missing
                                if projection(r, extra[r.cue]) == 2 * r.predictors[P] + extra[r.cue])
            print("  missing rows filled without clipping (A/B/reference): "
                  + "/".join(str(unchanged[k]) for k in ("A", "B", "reference")))


if __name__ == "__main__":
    main()
