"""Compare retrospective and same-window adult counts."""
import argparse
from collections import Counter, defaultdict
from datetime import date
import hashlib
from itertools import groupby
import math
import os
from pathlib import Path
import random
import re
from statistics import median
import xml.etree.ElementTree as ET
from zipfile import ZipFile

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import numpy as np
from scipy.special import expit

SHA = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
STEP = 1200
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
LABELS = ("direct", "qualifying photo with lower count", "qualifying photo with missing count",
          "other photo", "no photo")


def source(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Unexpected workbook digest")
    with ZipFile(path) as book:
        strings = ["".join(t.text or "" for t in e.iter(NS + "t"))
                   for e in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        sheet = ET.fromstring(book.read("xl/worksheets/sheet1.xml")).iter(NS + "row")

        def fields(row):
            result = {}
            for cell in row:
                col = re.match(r"[A-Z]+", cell.get("r")).group()
                value = cell.findtext(NS + "v", default="")
                if value and cell.get("t") == "s":
                    value = strings[int(value)]
                result[col] = value.strip()
            return result

        head = {v: k for k, v in fields(next(sheet)).items()}
        columns = [head[n] for n in ("DateTime", "Year", "Cluster", "Adults")]
        days = defaultdict(list)
        years = {}
        for row in sheet:
            field = fields(row)
            clock, year, cluster, adults = (field.get(col, "") for col in columns)
            day, second = divmod(round(float(clock) * 86400), 86400)
            if day == 42470:
                continue
            count = re.match(r"\d+", adults)
            days[day].append((second, cluster, int(count.group()) if count else None))
            years[day] = years.get(day, 0) or int(float(year or 0))
    return days, years


def opportunities(days, years):
    for day, photos in sorted(days.items()):
        photos.sort(key=lambda r: r[0])
        follows = [[photos[0]]]
        for row in photos[1:]:
            if row[0] - follows[-1][-1][0] > 7200:
                follows.append([])
            follows[-1].append(row)
        spans = defaultdict(list)
        for second, cluster, count in photos:
            if cluster:
                spans[cluster].append((second, count))
        qualified = {}
        for cluster, records in spans.items():
            witnesses = [t for t, n in records if n is not None and n >= 4]
            if witnesses:
                qualified[cluster] = (records[0][0], records[-1][0], witnesses)
        for run, follow in enumerate(follows):
            start, last = follow[0][0], follow[-1][0]
            binned = {slot: list(items) for slot, items in
                      groupby(follow, lambda r: (r[0] - start) // STEP)}
            final = (last - start) // STEP
            for slot in range(final + 1):
                lo = start + slot * STEP
                hi = lo + STEP
                own = binned.get(slot, [])
                on = {c: times for c, (a, b, times) in qualified.items() if a < hi and b >= lo}
                direct = any(c and n is not None and n >= 4 for _, c, n in own)
                cluster = any(c for _, c, _ in own)
                counted = any(c and n is not None for _, c, n in own)
                before = after = None
                if direct:
                    assert on
                    category = 0
                elif on:
                    near = [n for _, c, n in own if c in on]
                    if near:
                        category = 1 if any(n is not None for n in near) else 2
                    else:
                        category = 3 if own else 4
                    witness = [t for times in on.values() for t in times]
                    before = min((lo - t for t in witness if t < lo), default=None)
                    after = min((t - hi for t in witness if t >= hi), default=None)
                    assert before is not None or after is not None
                else:
                    category = -1
                yield (day, years[day], run, lo, slot, int(slot == final), int(bool(on)),
                       int(direct), int(bool(own)), int(cluster), int(counted),
                       category, before, after)


class Fits:
    def __init__(self, rows):
        day, year, _, lo, slot, _, old, direct, *_ = zip(*rows)
        self.days = np.asarray(day)
        self.keys = np.unique(self.days)
        self.day_idx = np.searchsorted(self.keys, self.days)
        self.years = np.asarray(year)
        self.year_idx = np.searchsorted(np.unique(year), year)
        self.y = np.asarray((old, direct)).T
        self.x = np.column_stack((
            (np.asarray(lo) + 600) / 3600 - 12, np.asarray(slot) / 3 - 3,
            np.asarray(slot) == 0, self.year_idx[:, None] == np.arange(self.year_idx.max() + 1)))

    def select(self, weights, labels):
        size = np.bincount(self.year_idx, weights=weights)
        usable = size > 0
        for label in labels:
            positive = np.bincount(self.year_idx, weights=weights * self.y[:, label])
            usable &= (positive > 0) & (positive < size)
        if not usable.any():
            raise ArithmeticError("No years have the required variation")
        mask = (weights > 0) & usable[self.year_idx]
        return mask, np.r_[np.ones(3, dtype=bool), usable]

    def fit(self, mask, cols, weights, label, errors=False):
        x, y, w = self.x[mask][:, cols], self.y[mask, label], weights[mask]
        beta = np.zeros(x.shape[1])
        for _ in range(60):
            p = expit(x @ beta)
            residual = w * (y - p)
            info = x.T @ ((w * p * (1 - p))[:, None] * x)
            move = np.linalg.solve(info, x.T @ residual)
            step = np.max(np.abs(move))
            if step < 1e-8:
                break
            beta += move / max(1, step)
        else:
            raise ArithmeticError("Logistic fit did not converge")
        if not errors:
            return 9 * beta[0]
        influence = (x @ np.linalg.solve(info, np.eye(len(beta))[0])) * residual
        daily = np.bincount(self.day_idx[mask], weights=influence)
        size = len(np.unique(self.day_idx[mask]))
        return 9 * beta[0], 9 * np.sqrt(daily @ daily * size / (size - 1))

    def pair(self, weights):
        mask, cols = self.select(weights, (0, 1))
        old, direct = [self.fit(mask, cols, weights, label) for label in (0, 1)]
        return old, direct, old - direct, mask

    def bootstrap(self, common, consecutive):
        groups = []
        for idx in np.unique(self.day_idx[common]):
            if consecutive and groups and self.keys[idx] == self.keys[groups[-1][-1]] + 1:
                groups[-1].append(idx)
            else:
                groups.append([idx])
        rng = random.Random(2543)
        draws, failures = [], Counter()
        for _ in range(999):
            sampled = [idx for _ in groups for idx in groups[rng.randrange(len(groups))]]
            weights = np.bincount(sampled, minlength=len(self.keys))[self.day_idx] * common
            try:
                draws.append(self.pair(weights)[2])
            except (ArithmeticError, np.linalg.LinAlgError) as exc:
                failures[str(exc)] += 1
        interval = np.quantile(draws, [0.025, 0.975], method="linear") if draws else (math.nan, math.nan)
        return interval, len(groups), failures


def coverage(rows):
    clock_groups = ("5-9", "9-12", "12-15", "15-19", "outside")
    age_groups = ("0-1", "1-3", "3-6", "6-inf")
    table = {name: [] for name in ("all", "first", "terminal")}
    for clock in clock_groups:
        table[clock] = []
        for age in age_groups:
            table[clock, age] = []
    for row in rows:
        hour, age = (row[3] + 600) / 3600, row[4] / 3
        clock = next((f"{a}-{b}" for a, b in ((5, 9), (9, 12), (12, 15), (15, 19))
                      if a <= hour < b), "outside")
        followed = next(f"{a}-{b}" for a, b in ((0, 1), (1, 3), (3, 6), (6, math.inf))
                        if a <= age < b)
        table["all"].append(row)
        table[clock].append(row)
        table[clock, followed].append(row)
        if row[4] == 0:
            table["first"].append(row)
        if row[5]:
            table["terminal"].append(row)
    print("Coverage columns: old, same-window, photos, cluster ID, ID+count / windows")
    print("Category columns:", " | ".join(LABELS))
    for key in sorted(table, key=str):
        group = table[key]
        counts = [sum(row[i] for row in group) for i in range(6, 11)]
        categories = Counter(row[11] for row in group)
        print(key, *counts, "/", len(group), "|", *(categories[i] for i in range(5)))
    inherited = [row for row in rows if row[6] and not row[7]]
    for key, side in enumerate(("before", "after"), 12):
        distances = [row[key] for row in inherited if row[key] is not None]
        print(side, len(distances), "nearest-distance median seconds",
              median(distances) if distances else "none")
    print("Witness sides (before only, after only, both):",
          sum(row[13] is None for row in inherited),
          sum(row[12] is None for row in inherited),
          sum(row[12] is not None and row[13] is not None for row in inherited))


def print_pair(name, fit, weights):
    old, direct, diff, mask = fit.pair(weights)
    print(f"{name}: OR old {math.exp(old):.6f}, same {math.exp(direct):.6f}, "
          f"difference {diff:+.6f}, ratio {math.exp(diff):.6f}, windows {sum(mask)}, "
          f"years {len(np.unique(fit.years[mask]))}")
    return mask


def report(rows):
    fit = Fits(rows)
    total = np.ones(len(rows))
    mask, cols = fit.select(total, (0,))
    old, se = fit.fit(mask, cols, total, 0, errors=True)
    sha = hashlib.sha256("".join(repr(r) + "\n" for r in rows).encode()).hexdigest()
    print("Workbook SHA-256:", SHA)
    print(f"Windows {len(rows)}, dates {len(fit.keys)}, follows {len({(r[0], r[2]) for r in rows})}")
    print("Window digest:", sha)
    print(f"Historical 2.79 (1.24–6.28), replay {math.exp(old):.2f} "
          f"({math.exp(old - 2 * se):.2f}–{math.exp(old + 2 * se):.2f})")
    common = print_pair("Paired fit", fit, total)
    intervals, failures = [], []
    for consecutive in (False, True):
        (lo, hi), blocks, failed = fit.bootstrap(common, consecutive)
        intervals.append((lo, hi))
        failures.append(sum(failed.values()))
        print(f"{'Consecutive dates' if consecutive else 'Dates'}: {blocks} blocks, "
              f"999 draws, failures {dict(failed)}, difference [{lo:+.6f}, {hi:+.6f}], "
              f"ratio [{math.exp(lo):.6f}, {math.exp(hi):.6f}]")
    lo, hi = intervals[0]
    verdict = "unresolved"
    if not any(failures) and lo > 0:
        verdict = "amplification"
    elif not any(failures) and hi <= 0:
        verdict = "against amplification"
    print("Decision:", verdict)
    print_pair("ID+count windows only", fit, np.array([row[10] for row in rows]))
    counts = Counter(row[0] for row in rows if row[6] and not row[7])
    dominant = min(counts, key=lambda day: (-counts[day], day))
    print_pair(f"Without largest old-only date ({counts[dominant]} such windows)",
               fit, (fit.days != dominant).astype(int))
    epoch = date(1899, 12, 30)
    for name, start, stop in (
        ("Without Feb/Mar 2015", date(2015, 2, 1), date(2015, 4, 1)),
        ("Without 5 March 2010", date(2010, 3, 5), date(2010, 3, 6)),
    ):
        w = ((fit.days < (start - epoch).days) | (fit.days >= (stop - epoch).days)).astype(int)
        print_pair(name, fit, w)
    differences = [fit.pair((fit.years != year).astype(int))[2] for year in np.unique(fit.years)]
    print(f"Leave-one-year differences: {min(differences):+.6f} to {max(differences):+.6f}")
    coverage(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    rows = list(opportunities(*source(args.workbook)))
    report(rows)
    if args.private_cases:
        path = args.private_cases.resolve()
        if Path(__file__).resolve().parents[2] in path.parents:
            raise ValueError("Private case output must be outside the worktree")
        with path.open("w", encoding="utf-8") as handle:
            for row in rows:
                if row[6] != row[7]:
                    handle.write(repr(row) + "\n")
