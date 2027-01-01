"""Same-day exchanges of T-2331 depth estimates. See plan.md."""
import argparse
import csv
import runpy
from collections import defaultdict
from datetime import datetime
from itertools import combinations
from pathlib import Path

import numpy as np

PARENT = Path(__file__).resolve().parents[1] / "depth-order"
reader = runpy.run_path(str(PARENT / "score.py"))


def edges(files, delay):
    """Return symmetric directed edges. Sum of weights = participating files."""
    groups = defaultdict(list)
    for name in sorted(files):
        unit, stamp = name.split(".")
        start = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")
        groups[unit, start.date()].append((start, name))
    for items in groups.values():
        links = [(i, j) for (t, i), (u, j) in combinations(items, 2)
                 if (u - t).total_seconds() >= delay]
        if links:
            mass = len({f for pair in links for f in pair}) / (2 * len(links))
            for i, j in links:
                yield i, j, mass
                yield j, i, mass


def points(totals):
    _, base, same, other = np.moveaxis(totals, -1, 0)
    s = 100 * (1 - same / base)
    d = 100 * (1 - other / base)
    return np.stack((s, d, s - d, d - s / 2), axis=-1)


def show(label, values):
    print(label, *(f"{x:.5f}" for x in values))


def summarize(daily, seasons):
    blocks = reader["block_totals"](daily)
    total = blocks.sum(axis=0)
    print("runs", len(blocks), "S D S-D D-S/2 (points)")
    show("total", points(total))
    show("RMSE baseline recorded exchanged", np.sqrt(total[1:] / total[0]))
    for season, sums in sorted(seasons.items()):
        show(season, points(sums))
    show("equal-run", points((blocks / blocks[:, :1]).sum(axis=0)))
    if len(blocks) > 1:
        loo = points(total - blocks)
        show("delete-min", loo.min(axis=0))
        show("delete-max", loo.max(axis=0))
        rng = np.random.default_rng(5065)
        draws = blocks[rng.integers(len(blocks), size=(10000, len(blocks)))]
        low, high = np.percentile(points(draws.sum(axis=1)), [2.5, 97.5], axis=0)
        show("low", low)
        show("high", high)
    for day, sums in sorted(daily.items()):
        show(str(day) + f" files={sums[0]:.0f}", points(sums))


def exchange(rows, files, fit, delay, absolute, label, writer):
    base, h, x, k = fit
    w = np.array([c.weight for c in rows])
    y = np.array([c.y for c in rows])
    u = np.array([c.usual for c in rows])
    daily = defaultdict(lambda: np.zeros(4))
    seasons = defaultdict(lambda: np.zeros(4))
    used, extremes = set(), []
    links = list(edges(files, delay))
    print(label, "seconds", delay, "absolute", absolute, "file pairs", len(links)//2)
    if not links:
        return
    for name, donor, mass in links:
        i, j = files[name], files[donor]
        used.update(i)
        c = rows[i[0]]
        # E[(r-X)^2] = (r-E[X])^2 + Var(X), retaining donor disagreement.
        mean = w[j] @ x[j]
        variance = w[j] @ (x[j] - mean)**2
        if absolute:
            mean += k * (u[j[0]] - u[i[0]])
        recorded = (y[i] - h[i] - x[i])**2
        swapped = (y[i] - h[i] - mean)**2 + variance
        sums = mass * np.array([1, w[i] @ (y[i] - base[i])**2,
                                w[i] @ recorded, w[i] @ swapped])
        daily[c.day] += sums
        seasons[c.season] += sums
        diff = swapped - recorded
        for pos in (diff.argmin(), diff.argmax()):
            r = rows[i[pos]]
            extremes.append((float(diff[pos]), name, r.A, r.B, r.minute, donor,
                             float(recorded[pos]), float(swapped[pos])))
        if writer:
            for p, idx in enumerate(i):
                r = rows[idx]
                writer.writerow([label, delay, absolute, name, r.A, r.B, r.minute,
                                 donor, mass*w[idx], (y[idx]-base[idx])**2,
                                 recorded[p], swapped[p]])
    print("rows", len(used), "B-minutes", len({(rows[i].file, rows[i].B, rows[i].minute)
                                               for i in used}),
          "files", len({rows[i].file for i in used}), "dates", len(daily))
    print("local tracks", len({(rows[i].file, a) for i in used for a in (rows[i].A, rows[i].B)}),
          "directed pairs", len({(rows[i].file, rows[i].A, rows[i].B) for i in used}))
    summarize(daily, seasons)
    print("extremes: delta_m2 file A B m donor recorded_m2 expected_m2")
    for d, f, a, b, m, g, l1, l2 in (min(extremes), max(extremes)):
        print(f"{d:.2f}", f, a, b, m, g, f"{l1:.2f} {l2:.2f}")


def main(writer):
    inventory, exclude = reader["inputs"]()
    for strict in (False, True):
        data = {s: reader["cases"](s, inventory, exclude, strict)
                for s in sorted({k[0] for k in inventory})}
        train = data.pop(reader["FIT"])
        rows = [r for group in data.values() for r in group]
        files = defaultdict(list)
        for i, r in enumerate(rows):
            files[r.file].append(i)
        assert all(abs(sum(rows[i].weight for i in group)-1) < 1e-10
                   for group in files.values())
        for history in (False, True):
            if history and any(not np.isfinite(r.rate) for r in rows):
                print("Incomplete rate coverage, history unavailable")
                continue
            label = ("strict" if strict else "original") + ("+history" if history else "")
            fit = reader["fits"](train, rows, history)
            if not strict and not history:
                loss = sum(c.weight * (c.y - x)**2 for c, x in zip(rows, fit[2]))
                skill = 100 * (1 - loss / sum(c.weight * c.y**2 for c in rows))
                print(f"parent {len(rows)} rows {skill:.5f}")
                if len(rows) != 3439 or round(skill, 1) != 21.3:
                    raise ValueError("Parent mismatch")
            comparisons = [(7200, False)]
            if not strict:
                comparisons.extend([(1800, False), (7200, True)])
            for delay, absolute in comparisons:
                exchange(rows, files, fit, delay, absolute, label, writer)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--errors", type=argparse.FileType("x"), help="new local CSV outside repo")
    out = parser.parse_args().errors
    if out:
        with out:
            output = csv.writer(out)
            output.writerow("model seconds absolute file A B minute donor weight base2 same2 other2".split())
            main(output)
    else:
        main(None)
