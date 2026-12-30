"""Independent QR, error accumulation and analytic suffix-effect check."""

import csv
from hashlib import sha256
import io
import json
from math import fsum, isclose
import os
from pathlib import Path
import subprocess
import sys

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

import numpy as np

PIN = "17a427defdd6b1d084c02b253203027dbef7eb91:experiments/norway-beat/pace-rows.csv"
DIGEST = "7bffbe46057e224145a7300aa1777419e76fe76b92bcf8f8eb1295f9471aab81"


def mean_columns(rows):
    return np.array([fsum(col) / len(rows) for col in zip(*rows)])


def errors(x, y, beta, intercept):
    if intercept:
        return [actual - fsum((beta[-1], *map(float, row * beta[:-1])))
                for row, actual in zip(x, y)]
    return [actual - fsum(map(float, row * beta)) for row, actual in zip(x, y)]


def near(value, expected):
    if not isclose(value, expected, rel_tol=1e-10, abs_tol=1e-12):
        raise AssertionError(f"{value} differs from {expected}")


def main():
    blob = subprocess.check_output(["git", "cat-file", "blob", PIN])
    if sha256(blob).hexdigest() != DIGEST:
        raise ValueError("Pace table digest mismatch")
    table = {}
    order = ("db_prev", "b_pace", "da_prev", "a_pace", "db_next")
    for row in csv.DictReader(io.StringIO(blob.decode("utf-8"))):
        date = row["encounter"]
        table.setdefault(date, []).append((int(row["bin"]), [float(row[name]) for name in order]))
    blocks = {date: np.array([values for _, values in entries]) for date, entries in table.items()}
    shifted = {date: block - mean_columns(block) for date, block in blocks.items()}
    score = Path(__file__).with_name("score.py")
    output = subprocess.check_output([sys.executable, "-I", str(score), "--json"], text=True)
    reports = {(row["date"], row["method"]): row for row in json.loads(output)}
    assert len(reports) == 2 * len(blocks) == 12
    for date, rows in table.items():
        min_bin, max_bin = min(b for b, _ in rows), max(b for b, _ in rows)
        early = sum(2 * b < 2 * ((min_bin + max_bin) // 2) for b, _ in rows)
        late = sum(2 * b > 2 * ((min_bin + max_bin) // 2) for b, _ in rows)
        for method, panels in (("anomaly", shifted), ("raw", blocks)):
            intercept = method == "raw"
            report = reports[(date, method)]
            assert (report["n"], report["early"], report["late"]) == (len(rows), early, late)
            training = np.vstack([p for name, p in panels.items() if name != date])
            test = panels[date]
            losses = []
            for i, size in enumerate((2, 4)):
                design = training[:, :size]
                if intercept:
                    design = np.column_stack((design, np.ones(len(training))))
                q, r = np.linalg.qr(design, mode="reduced")
                beta = np.linalg.solve(r, q.T @ training[:, -1])
                residuals = errors(test[:, :size], test[:, -1], beta, intercept)
                squared = [value ** 2 for value in residuals]
                losses.append(squared)
                near(fsum(squared), report["sse"][i])
                mean_edit = 0.01 * late / len(rows)
                for j, field in enumerate(order):
                    if intercept:
                        effect = 0.0
                    elif field == "db_next":
                        effect = mean_edit
                    elif j < size:
                        effect = abs(mean_edit * beta[j])
                    else:
                        effect = 0.0
                    count, amount = report["shifts"][f"{size}:{field}"]
                    assert count == (early if effect > 1e-12 else 0)
                    near(amount, effect)
            near(report["gain"], 1 - fsum(losses[1]) / fsum(losses[0]))
            assert report["lost"] == sum(a > b for a, b in zip(losses[1], losses[0]))
    print(f"PASS: {sum(len(rows) for rows in table.values())} rows, "
          f"{len(table)} encounters, QR losses and analytic suffix effects agree")


if __name__ == "__main__":
    main()
