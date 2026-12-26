"""Challenge the new code via a full #3388 pass at specified annotation changes.

This reference intentionally delegates the core scoring and role reconstruction
to the original programs. It does not use the clip decomposition.
"""

import argparse
import contextlib
import csv
import io
import json
import math
from fractions import Fraction
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit
import baseline


class Reference:
    def __init__(self, bench, data, private, weights):
        run = self.run = baseline.load_code(bench)
        self.cu, self.may, self.oc = run.forecast.load(data)
        records, selected, _ = self.may.worksheets(self.oc, data / "S04")
        self.rows = [r for r in selected if r["date"] == "2018-05-23"]
        assert len(self.rows) == sum(r["date"] == "2018-05-23" for r in records)
        assert {r["tag"] for r in self.rows} == {"sw143a"}
        self.candidates = []
        with private.open() as f:
            for row in csv.DictReader(f):
                if row["record"].startswith("sw143a_") and row["review"] != "meta":
                    self.candidates.append(
                        (
                            int(row["record"].split("_")[-1]),
                            list(map(int, row["samples"].split())),
                        )
                    )
        assert len(self.candidates) == 5
        self.weights = weights

    def materialize(self, roles, delta):
        rows = self.rows.copy()
        for i, ((n, samples), role, d) in enumerate(
            zip(self.candidates, roles, delta, strict=True)
        ):
            if role == ".":
                continue
            # Integer round-to-nearest for the 60 kHz grid (no half-ties).
            times = [
                Fraction((s * self.oc.U + 30000) // 60000 + d, self.oc.U)
                for s in samples
            ]
            rows.append(
                self.may.make(self.oc, 10001 + i, "sw143a", n, times, int(role == "B"))
            )
        return rows

    def design(self, roles, delta):
        rows = self.materialize(roles, delta)
        dup = self.oc.flag_duplicates(rows, self.may.DATES)
        assert not dup
        waits, reason, ctx = self.oc.build(rows, self.may.DATES, dup, censor_flags=True)
        own = {
            "sw143a": sorted(
                r["end"] for r in rows if r["focal"] == 1 and r["complete"]
            )
        }
        with contextlib.redirect_stdout(io.StringIO()):
            designs, cases = self.run.designs(
                (rows, dup, waits, reason, ctx), own, self.cu, self.oc
            )
        return designs, cases

    def score(self, roles, delta):
        designs, cases = self.design(roles, delta)
        fc = self.run.forecast
        all_values = []
        for name in ["all", "omit"]:
            by_arm = []
            for arm in ["published", "strict", "both", "shift"]:

                def value(cols, beta):
                    compressed = fc.comp(self.oc, designs[arm], cols)
                    return math.fsum(x for _, x in fc.logp(compressed, beta))

                base, full = self.weights[name][arm]
                by_arm.append(
                    (value(fc.BANDS, full) - value(fc.BASE, base)) / len(cases)
                )
            all_values.append(by_arm)
        return len(cases), np.array(all_values)


def verify(bench, data, private, weights):
    f, x, _ = audit.read_data(data, private)
    ref = Reference(bench, data, private, weights)
    grid = audit.evaluate(f, x, weights)
    selected = {k for k in grid if all(len(code) == 1 for code in k)}
    assert len(selected) == 243
    # Include both endpoints of every metric, including the paired contrasts.
    for m in range(2):
        for dim in range(7):

            def metric(k):
                p, s, b, h = grid[k][1][m]
                return [p, s, b, h, b - h, min(b, b - h), s - b][dim]

            selected.update([min(grid, key=metric), max(grid, key=metric)])
    error = 0
    for key in sorted(selected):
        roles = "".join(c[0] for c in key)
        delta = [{"": 0, "-": -ref.oc.U // 50, "+": ref.oc.U // 50}[c[1:]] for c in key]
        count, test = ref.score(roles, delta)
        expected, stats = grid[key]
        assert count == expected and np.allclose(test, stats, rtol=0, atol=1e-11), key
        error = max(error, float(np.abs(test - stats).max()))
    return dict(
        central=243,
        selected=len(selected),
        scores=8 * len(selected),
        max_error=error,
        counts_equal=True,
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ["bench", "data", "private", "weights"]:
        ap.add_argument(k, type=Path)
    a = ap.parse_args()
    print(
        json.dumps(
            verify(
                a.bench.resolve(), a.data, a.private, json.loads(a.weights.read_text())
            ),
            indent=2,
            allow_nan=False,
        )
    )
