"""Independent T-853 replay. Supply the original S19A retag.csv as one argument."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from math import log
from pathlib import Path

import numpy as np


def ticks(text):
    return round(Decimal(text or "0") * 10_000_000)


def choose_receiver(tags):
    # Find the smallest name at the largest known-wearer count.
    ranks = []
    for key, records in tags.items():
        count = 0
        for _, rec, wearer, gaps in records:
            if wearer and gaps and "_" in rec["REC"] and int(rec["IDN"]) != 9999:
                count += 1
        ranks.append((-count, key))
    return min(ranks)[1]


def observations(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856":
        raise ValueError("Expected S19A retag.csv")
    with path.open(encoding="utf-8-sig", newline="") as f:
        return select_rows(csv.DictReader(f))


def select_rows(records):
    by_day = defaultdict(lambda: defaultdict(list))
    for line, rec in enumerate(records, 2):
        n = int(rec["nClicks"])
        gaps = ()
        if 3 <= n <= 41:
            spans = tuple(ticks(rec[f"ICI{j}"]) for j in range(1, n))
            if all(x > 0 for x in spans):
                gaps = spans
        wearer = (rec["Whale"] == "1" and rec["Focal"] == "1.0"
                  and int(rec["IDN"]) > 0)
        day, month, year = rec["Date"].split("-")
        month = {"מרץ": "03", "מאי": "05"}.get(month, month)
        stamp = date(int(year), int(month), int(day))
        assert stamp.timetuple().tm_yday == int(rec["Tag"][2:5])
        by_day[stamp][rec["Tag"]].append((line, rec, wearer, gaps))

    selected = {}
    changes, revised_counts = [], []
    audit = Counter()
    cases = []
    for tags in by_day.values():
        tag = choose_receiver(tags)
        old = Counter()
        for name, seq in tags.items():
            for _, row, wearer, gaps in seq:
                if wearer and gaps and "_" in row["REC"]:
                    old[name] += 1
                    if int(row["IDN"]) == 9999:
                        revised_counts.append(name)
        previous = min(tags, key=lambda k: (-old[k], k))
        if previous != tag:
            changes.append((previous, tag))
        starts = Counter((rec["REC"], ticks(rec["TsTo"])) for _, rec, _, _ in tags[tag])
        alternatives = defaultdict(list)
        for other in tags.keys() - {tag}:
            for _, _, wearer, gaps in tags[other]:
                if wearer and gaps:
                    alternatives[len(gaps)].append(gaps)
        chosen = []
        for line, rec, wearer, gaps in tags[tag]:
            if "_" not in rec["REC"]:
                audit["short_REC"] += 1
            elif not wearer or int(rec["IDN"]) == 9999 or len(gaps) < 4:
                audit["role_or_length"] += 1
            elif starts[rec["REC"], ticks(rec["TsTo"])] > 1:
                audit["duplicate"] += 1
            elif any(all(abs(s-t) < 20_000 for s, t in zip(candidate, gaps))
                     for candidate in alternatives[len(gaps)]):
                audit["cross_tag"] += 1
            else:
                ipi = [Decimal(rec[f"IPI{j}"] or "0") for j in range(1, 6)]
                if not all(1 <= v <= 10 for v in ipi):
                    audit["IPI"] += 1
                    continue
                chosen.append((tag, line, gaps, ipi))
        selected[tag] = len(chosen)
        cases.extend(chosen)
    print("sentinel rows by tag", dict(Counter(revised_counts)),
          "changed receivers", changes, "over", len(by_day), "dates")
    print("selected and eligible", sorted(selected.items()))
    print("sequential exclusions", dict(sorted(audit.items())))
    return sorted(cases)


def measurements(items):
    matrix, ends = [], Counter()
    for _, _, gaps, pulse in items:
        a, b, c, d, e = pulse
        low, u, v, high = sorted(pulse[:4])
        # Work in decimal for endpoint equalities and training percentile ties.
        r = (low + high) / 2
        m = (u + v) / 2
        g = abs(r - m)
        target = abs(e - r) - abs(e - m)
        assert -g <= target <= g
        if g == 0:
            ends["tied"] += 1
        elif target == g:
            ends["upper"] += 1
        elif target == -g:
            ends["lower"] += 1
        else:
            ends["interior"] += 1
        history = [a, b, c, d] + [log(x / 10_000_000) for x in gaps[:3]]
        last = abs(d - c)
        matrix.append(history + [g, target, last, last - abs(b - a), abs(e - d)])
    print("endpoint counts", dict(sorted(ends.items())))
    return np.array(matrix, dtype=float)


def ridge(x, y, fit, score):
    # Solve the equivalent problem in original units, with an explicit
    # intercept and diagonal pseudo-observations for the slope penalties.
    spread = np.std(x[fit], axis=0)
    penalty = np.sqrt(10.0) * np.where(spread > 1e-12, spread, 1.0)
    design = np.column_stack((np.ones(len(y)), x))
    extra = np.column_stack((np.zeros(len(penalty)), np.diag(penalty)))
    coefficients = np.linalg.lstsq(np.vstack((design[fit], extra)),
                                   np.r_[y[fit], np.zeros(len(penalty))],
                                   rcond=None)[0]
    return design[score] @ coefficients


def folds(table, group, gain, trim=False, drop=None):
    x = table[:, :7]
    width, benefit, last, fan, change = table[:, 7:].T
    feature, target, limit = (width, benefit, width) if gain else (fan, change, last)
    values, kept = [], []
    for tag in np.unique(group):
        if tag == drop:
            continue
        fit = group != tag
        test = group == tag
        if drop is not None:
            fit &= group != drop
        if trim:
            rank = (95 * int(fit.sum()) + 99) // 100
            threshold = np.sort(limit[fit])[rank - 1]
            fit &= limit <= threshold
            test &= limit <= threshold
        if not test.any():
            continue
        baseline = ridge(x, target, fit, test)
        added = ridge(np.column_stack((x, feature)), target, fit, test)
        if gain:
            first = width[test]
            second = np.clip(baseline, -first, first)
        else:
            first = np.full(len(added), np.median(target[fit]))
            second = ridge(np.column_stack((x, last)), target, fit, test)
        error = np.abs(np.vstack((baseline, added, first, second)) - target[test])
        values.append(error.mean(axis=1))
        kept.append(int(test.sum()))
        if drop is None:
            print(tag, kept[-1], *[f"{v:.9f}" for v in values[-1]])
    if drop is None:
        print("rows", sum(kept), "dates", len(kept), "equal-date MAE ms",
              *[f"{v:.9f}" for v in np.mean(values, axis=0)])
    return np.array(values)


def run(path):
    items = observations(path)
    tags = np.array([row[0] for row in items])
    matrix = measurements(items)
    for gain in (True, False):
        print("baseline added", "+g clipped" if gain else "median last-change")
        full = folds(matrix, tags, gain)
        print("trimmed")
        folds(matrix, tags, gain, trim=True)
        omit = np.array([np.delete(full, i, axis=0).mean(axis=0)
                         for i in range(len(full))])
        refit = np.array([folds(matrix, tags, gain, drop=t).mean(axis=0)
                          for t in np.unique(tags)])
        for label, result in (("omit scores", omit), ("omit and refit", refit)):
            diff = result[:, 2:] - result[:, 1:2]
            print(label, "rival MAE minus added min/max",
                  *[f"{v:.9f}" for v in [*diff.min(axis=0), *diff.max(axis=0)]])


if __name__ == "__main__":
    run(Path(sys.argv[1]))
