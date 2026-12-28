"""Independent pair reconstruction and held-out angular-density check."""
import argparse
import csv
import hashlib
import io
import json
import math
import sys
from collections import Counter, defaultdict
from datetime import date
from itertools import product
from pathlib import Path

import numpy as np

FILES = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "pairs": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
}
NAMES = {
    "S02": ("date", "grpvar", "coda_type", "nclicks"),
    "S01": ("Date", "Unit", "CodaType", "nClicks"),
}


def read(path, key):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != FILES[key]:
        raise ValueError(f"unexpected {key} file")
    table = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    header = next(table)
    for i, row in enumerate(table, 2):
        yield i, dict(zip(header, map(str.strip, row), strict=True))


def collect(path, archive, removed):
    day, group, kind, count = NAMES[archive]
    missing = {"", "NA", "#N/A", "NAN", "NONE"}
    groups = defaultdict(list)
    for i, row in read(path, archive):
        if row[count] != "5" or (archive == "S01" and i in removed):
            continue
        if {row[group].upper(), row[kind].upper()} & missing:
            continue
        fields = row[day].replace("/", "-").split("-")
        if len(fields) != 3:
            continue
        try:
            when = date(*map(int, fields if archive == "S02" else reversed(fields)))
            gaps = [float(row[f"ICI{j}"]) for j in range(1, 5)]
        except ValueError:
            continue
        if all(math.isfinite(t) and t > 0 for t in gaps):
            groups[when.isoformat(), row[group], row[kind]].append((i, gaps))
    return {key: rows for key, rows in groups.items() if len(rows) >= 10}


def direction(a, b):
    # log ratio of the two adjacent-gap ratios, then remove magnitude
    delta = [math.log((a[j+1]*b[j])/(b[j+1]*a[j])) for j in range(3)]
    size = math.hypot(*delta)
    if size <= math.sqrt(2)*1e-12:
        return None
    return [d/size for d in delta]


def reconstruct(pacific, dominica):
    removed = {int(r[k]) for _, r in read("tools/coda-pairs.csv", "pairs")
               if r["table"] == "DominicaCodas" for k in ("line", "other_line")}
    diagnostic = []
    vectors = {}
    for archive, path in (("S02", pacific), ("S01", dominica)):
        cells = collect(path, archive, removed)
        rng = np.random.default_rng(352325)
        for panel in ("random", "order"):
            by_unit = defaultdict(list)
            for cell in sorted(cells):
                unit = cell[0]
                if archive == "S01" and unit == "2015-04-01":
                    unit = "2015-03-31"
                rows = cells[cell]
                positions = rng.permutation(len(rows)) if panel == "random" else range(len(rows))
                for left, right in zip(positions[::2], positions[1::2]):
                    i, a = rows[left]
                    j, b = rows[right]
                    u = direction(a, b)
                    if u is None:
                        continue
                    diagnostic.append(f"{archive}\t{panel}\t{unit}\t{i}\t{j}\n")
                    by_unit[unit].append(u)
            vectors[archive, panel] = {u: np.array(v) for u, v in by_unit.items()}
    return "".join(diagnostic), vectors


def components(model, theta):
    s2, s3, s4, *extra = map(math.exp, theta)
    noise = np.array([[1+s2, -s2, 0], [-s2, s2+s3, -s3], [0, -s3, s3+s4]])
    if model == 0:
        yield noise
    elif model == 1:
        yield noise + extra[0]   # same random shift in each coordinate
    elif model in (2, 4):
        yield noise + np.diag(extra)
    elif model == 3:
        # For two independent jumps choose one axis each, allowing a repeat.
        axes = np.eye(3) * np.sqrt(1.5 * np.array(extra))
        for x in axes:
            for y in axes:
                yield noise + np.outer(x, x) + np.outer(y, y)


def density(covariance, unit_vectors):
    # Whiten by triangular substitution. Relative density is the inverse of
    # the product of Cholesky diagonal and cubed whitened radius.
    L = np.linalg.cholesky(covariance)
    a, b, c = unit_vectors.T
    x = a / L[0, 0]
    y = (b - L[1, 0]*x) / L[1, 1]
    z = (c - L[2, 0]*x - L[2, 1]*y) / L[2, 2]
    return (x*x+y*y+z*z)**(-1.5) / np.prod(np.diag(L))


def means(theta, vectors):
    points = np.concatenate(list(vectors.values()))
    cuts = np.cumsum([len(v) for v in vectors.values()])[:-1]
    predictions = []
    for k in range(5):
        matrices = list(components(k, theta[min(k, 3)]))
        likelihood = np.mean([density(s, points) for s in matrices], axis=0)
        predictions.append(np.log(likelihood))
    units = np.split(np.array(predictions).T, cuts)
    return {u: np.mean(m, axis=0) for u, m in zip(vectors, units)}


def independent(theta):
    # Enumerate two calls with three independent binary masks per call.
    # One absent bit contributes a factor two and a present bit a factor one.
    counts = Counter()
    for mask in product((0, 1), repeat=6):
        total = tuple(x+y for x, y in zip(mask[:3], mask[3:]))
        counts[total] += 2**(6-sum(mask))
    noise = next(components(0, theta))
    scale = 1.5*np.exp(theta[3:])
    if len(counts) != 27 or sum(counts.values()) != 729:
        raise ValueError("invalid mixture weights")
    for n, w in counts.items():
        yield noise + np.diag(scale*n), w


def independent_means(params, vectors):
    points = np.concatenate(list(vectors.values()))
    cuts = np.cumsum([len(v) for v in vectors.values()])[:-1]
    predictions = []
    for theta in params:
        total = sum(w*density(m, points) for m, w in independent(theta))
        predictions.append(np.log(total/729))
    units = np.split(np.array(predictions).T, cuts)
    return {u: np.mean(m, axis=0) for u, m in zip(vectors, units)}


def moments(theta):
    """Unnormalized pair contrasts. Compare all distinct coordinate pairs."""
    noise = next(components(0, theta))
    t = np.exp(theta[3:])
    step = [(m, 1) for m in components(3, theta)]
    both = list(independent(theta))
    for mixture, factor in [(step, -.5), (both, 0.)]:
        n = sum(w for m, w in mixture)
        avg = sum(w*m for m, w in mixture)/n
        np.testing.assert_allclose(avg, noise+np.diag(t), atol=1e-12, rtol=1e-12)
        for i, j in ((0, 1), (0, 2), (1, 2)):
            fourth = sum(w*(m[i,i]*m[j,j]+2*m[i,j]**2) for m, w in mixture)/n
            actual = fourth - avg[i,i]*avg[j,j]
            theory = 2*noise[i,j]**2 + factor*t[i]*t[j]
            if abs(actual-theory) > 1e-11*max(1., fourth):
                raise ValueError("fourth-moment identity failed")
    # Verify identical mixtures of marginal variances, not just equal means.
    for j in range(3):
        marginals = []
        for mixture in (step, both):
            weights = Counter()
            for m, w in mixture:
                amount = (m[j,j]-noise[j,j])/(1.5*t[j])
                if abs(amount-round(amount)) > 1e-8:
                    raise ValueError("nonintegral number of jumps")
                weights[round(amount)] += w
            marginals.append([weights[i]/sum(weights.values()) for i in range(3)])
        np.testing.assert_allclose(marginals, [[4/9, 4/9, 1/9]]*2)


def discrepancies(key, reference, reported):
    if reference.keys() != reported.keys():
        raise ValueError(f"unexpected unit list {key}")
    worst, count = 0., 0
    for unit, expected in reference.items():
        actual = np.asarray(reported[unit], dtype=float)
        if actual.shape != expected.shape:
            raise ValueError(f"unexpected scores {key} {unit}")
        error = np.max(np.abs(expected - actual))
        if not error <= 1e-7:
            raise ValueError(f"score discrepancy {key} {unit} {error} nats")
        worst = max(worst, error)
        count += len(actual)
    return worst, count


def compare(ledger, vectors, challenge=None):
    todo = set()
    for archive, panel in vectors:
        other = "S01" if archive == "S02" else "S02"
        todo.add((panel, other, archive, None))
        if panel == "random":
            todo.update((panel, archive, archive, d) for d in vectors[archive, panel])
    n, total, worst, extra_total, extra_worst = 0, 0, 0., 0, 0.
    extras = challenge.splitlines() if challenge is not None else None
    if extras is not None and len(extras) != len(ledger.splitlines()):
        raise ValueError("different numbers of fits")
    for index, line in enumerate(ledger.splitlines()):
        fit = json.loads(line)
        panel, train, test, held = key = tuple(fit[k] for k in ("panel", "train", "test", "held"))
        if key not in todo:
            raise ValueError(f"duplicate or unexpected fold {key}")
        todo.remove(key)
        theta = fit["theta"]
        if [len(t) for t in theta] != [3, 4, 6, 6] or not all(abs(x) <= 7 for t in theta for x in t):
            raise ValueError(f"invalid parameters {key}")
        data = vectors[test, panel]
        subset = {held: data[held]} if held else data
        reference = means(theta, subset)
        if held is None:
            moments(theta[3])
        error, count = discrepancies(key, reference, fit["scores"])
        worst, total = max(worst, error), total + count
        if extras is not None:
            extra = json.loads(extras[index])
            if extra["reference"] != theta[3]:
                raise ValueError(f"wrong reference parameters {key}")
            alt = extra["theta"]
            if len(alt) != 6 or not all(abs(x) <= 7 for x in alt):
                raise ValueError(f"invalid extra parameters {key}")
            if held is None:
                moments(alt)
            more = independent_means([theta[3], alt], subset)
            error, count = discrepancies(key, more, extra["scores"])
            extra_worst, extra_total = max(extra_worst, error), extra_total + count
        n += 1
    if todo:
        raise ValueError(f"missing {len(todo)} folds")
    print(f"folds {n}, unit scores {total}, maximum absolute difference {worst:.4g} nats")
    if extras is not None:
        print(f"independent jumps, unit scores {extra_total}, maximum absolute difference {extra_worst:.4g} nats")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pacific")
    p.add_argument("dominica")
    p.add_argument("output", nargs="?", type=Path)
    p.add_argument("--pairs", action="store_true")
    p.add_argument("--primary-only", action="store_true")
    args = p.parse_args()
    if not args.pairs and args.output is None:
        p.error("supply OUTPUT or --pairs")
    diagnostic, vectors = reconstruct(args.pacific, args.dominica)
    if args.pairs:
        sys.stdout.buffer.write(diagnostic.encode("utf-8"))
        return
    if (args.output / "pairs.tsv").read_bytes() != diagnostic.encode("utf-8"):
        raise ValueError("pair records differ")
    print("pair records agree", len(diagnostic.splitlines()))
    extra = None
    if not args.primary_only:
        if (args.output / "extra-pairs.tsv").read_bytes() != diagnostic.encode("utf-8"):
            raise ValueError("independent-jump pair records differ")
        extra = (args.output / "extra.jsonl").read_text(encoding="utf-8")
    compare((args.output / "fits.jsonl").read_text(encoding="utf-8"), vectors, extra)


if __name__ == "__main__":
    main()
