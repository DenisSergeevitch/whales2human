"""T-852. Does the correlation pattern improve S02 type agreement?"""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

import numpy as np


HASH = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
MODELS = ("full", "diagonal", "shared", "type-diagonal")


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError("Expected S02 Pacific coda data V2")
    counts = Counter()
    rows, seen = [], set()
    with path.open(newline="", encoding="utf-8-sig") as f:
        for line, r in enumerate(csv.DictReader(f), start=2):
            counts["all"] += 1
            if int(r["nclicks"]) != 5:
                continue
            counts["five"] += 1
            if any(r[k] in ("", "#N/A") for k in ("clan_name", "coda_type", "loc")):
                continue
            try:
                day = date.fromisoformat(r["date"])
            except ValueError:
                continue
            gaps = [float(r[f"ICI{k}"]) for k in range(1, 5)]
            if min(gaps) <= 0 or not np.isfinite(gaps).all():
                continue
            key = (day, r["grpvar"], r["coda_number"])
            if key in seen or day.year != int(r["year"]):
                raise ValueError(f"Repeated identity or year disagreement at row {line}")
            seen.add(key)
            rows.append((line, day, r["loc"], r["coda_type"], gaps))
    print(dict(counts), "eligible before library", len(rows))
    return tuple(map(np.array, zip(*rows)))


def classify(x, test, groups):
    """Fit all metrics from the same groups. No test labels in the distances."""
    centres = np.array([np.median(x[g], axis=0) for g in groups])
    residual = [x[g] - c for g, c in zip(groups, centres)]
    pooled = np.vstack(residual)
    m = pooled.T @ pooled / len(pooled)
    d = np.diag(m.diagonal())
    full = .8 * m + .2 * d
    scale = np.sqrt(np.outer(m.diagonal(), m.diagonal()))
    rho = (full / scale)[np.triu_indices(4, k=1)].mean()
    shared = (1 - rho) * d + rho * scale
    delta = x[test, None] - centres

    def distance(mat):
        return ((delta @ np.linalg.inv(mat)) * delta).sum(axis=2)

    local = np.array([np.mean(r*r, axis=0) for r in residual])
    v = .5 * (local + m.diagonal())
    by_type = (delta**2 / v + np.log(v)).sum(axis=2)
    models = (distance(full), distance(d), distance(shared), by_type)
    return np.stack([scores.argmin(axis=1) for scores in models], axis=1)


def predict(data, variant):
    line, day, area, label, gaps = data
    year = np.array([d.year for d in day])
    x = gaps if variant == "seconds" else np.log(gaps)
    result = {}
    omitted = Counter()
    for loc, y in sorted(set(zip(area.tolist(), year.tolist()))):
        train = (area != loc) & (abs(year - y) >= 3)
        if variant == "past":
            train &= year < y
        test = np.flatnonzero((area == loc) & (year == y))
        library = {}
        for code in sorted(set(label[train])):
            idx = np.flatnonzero(train & (label == code))
            if len(idx) >= 20 and len(set(year[idx])) >= 3:
                library[code] = idx
        if len(library) < 2:
            omitted["too few types"] += len(test)
            continue
        codes = np.array(list(library))
        preds = codes[classify(x, test, list(library.values()))]
        for i, pred in zip(test, preds):
            if label[i] not in library:
                omitted["type outside library"] += 1
                continue
            result[int(line[i])] = (day[i], area[i], label[i], *pred)
    print(variant, "abstentions", dict(omitted))
    assert len(result) + sum(omitted.values()) == len(line)
    return dict(sorted(result.items()))


def annual(cases):
    dates, years, counts = defaultdict(list), defaultdict(list), Counter()
    for day, _, expected, *forecasts in cases:
        dates[day].append(np.equal(forecasts, expected))
        counts[day.year] += 1
    for day in sorted(dates):
        years[day.year].append(np.mean(dates[day], axis=0))
    return np.array([np.mean(v, axis=0) for v in years.values()]), years, counts


def report(result):
    table, years, counts = annual(result.values())
    row_areas = Counter(r[1] for r in result.values())
    date_areas = Counter(a for d, a in set(r[:2] for r in result.values()))
    print("calls dates years areas", len(result), sum(map(len, years.values())),
          len(years), len(row_areas))
    print("year n dates", *MODELS, "full-shared omit-year")
    gain = table[:, 0] - table[:, 2]
    for yr, scores, diff in zip(years, table, gain):
        leave = (gain.sum() - diff) / (len(gain) - 1)
        print(yr, counts[yr], len(years[yr]), *(f"{n:.6f}" for n in scores), f"{diff:+.6f} {leave:+.6f}")
    print("means", *(f"{v:.9f}" for v in table.mean(axis=0)))
    draw = np.random.default_rng(37022).integers(len(years), size=(9999, len(years)))
    for i in range(1, 4):
        delta = table[:, 0] - table[:, i]
        lo, hi = np.quantile(delta[draw].mean(axis=1), [.025, .975])
        print(f"full minus {MODELS[i]} {delta.mean():+.9f} [{lo:+.9f}, {hi:+.9f}]",
              "year wins", (delta > 0).sum())
    values = list(result.values())
    for desc, sizes in (("rows", row_areas), ("dates", date_areas)):
        area = min(sizes, key=lambda k: (-sizes[k], k))
        kept = [r for r in values if r[1] != area]
        net = sum(int(r[3] == r[2]) - int(r[5] == r[2]) for r in values if r[1] == area)
        print("row count advantage in", area, net)
        scores = annual(kept)[0].mean(axis=0)
        print("omit by", desc, area, sizes[area], "kept", len(kept),
              "full minus shared", f"{scores[0]-scores[2]:+.9f}")
    correct = np.array([np.equal(r[3:], r[2]) for r in result.values()])
    print("correct counts", *correct.sum(axis=0))
    print("pooled full minus shared", f"{correct[:, 0].mean()-correct[:, 2].mean():+.9f}")
    for win in (True, False):
        numbers = np.flatnonzero((correct[:, 0] == win) & (correct[:, 2] != win))
        print("full only" if win else "shared only", len(numbers))
        if len(numbers):
            line = list(result)[numbers[0]]
            print("example CSV line, type, guesses", line, *result[line][2:])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--details", type=Path, help="New private TSV outside the checkout")
    args = parser.parse_args()
    data = read(args.file)
    cases = []
    for variant in ("main", "seconds", "past"):
        result = predict(data, variant)
        report(result)
        cases.extend((variant, line, *r[2:]) for line, r in result.items())
    if args.details:
        with args.details.open("x", encoding="utf-8", newline="") as f:
            out = csv.writer(f, delimiter="\t", lineterminator="\n")
            out.writerow(("fit", "row", "type", *MODELS))
            out.writerows(cases)
