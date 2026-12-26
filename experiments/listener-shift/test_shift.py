"""Synthetic edge checks. With ROOT, also compare two actual reconstructions."""

import contextlib
import csv
import io
import sys
import unittest
from decimal import Decimal
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import run


class Controls(unittest.TestCase):
    def test_equal_day_then_chain(self):
        w = run.weights(np.array(["a", "a", "a", "b"]), np.array([3, 3, 5, 6]))
        np.testing.assert_allclose(w, [0.125, 0.125, 0.25, 0.5])

    def test_future_changes_only_outcome(self):
        w = np.zeros((241, 4))
        w[220:231, 1] = np.deg2rad(np.arange(11))
        w[231:, 1] = np.deg2rad(10)
        args = ([], Decimal(20), 4, 0.2, True)
        x, y = run.movement(w, *args)
        np.testing.assert_allclose(y, [10, 0])
        w[207:] = 0
        x2, y2 = run.movement(w, *args)
        np.testing.assert_array_equal(x, x2)
        np.testing.assert_array_equal(y2, 0)
        self.assertIsNone(run.movement(w, *args[:-1], False)[1])

    def test_wrap(self):
        w = np.zeros((241, 4))
        w[:236, 1] = np.deg2rad(179)
        w[236:, 1] = np.deg2rad(-179)
        _, y = run.movement(w, [], Decimal(20), 4, -0.2, True)
        np.testing.assert_allclose(y, [-2, 0], atol=1e-10)

    def test_minute_alias(self):
        # Invented stroke times with arrival at 30 s. No animal observations.
        before = [2, 8, 14, 21, 25, 29, 35, 44, 49, 56]
        after = [60 - t for t in reversed(before)]
        self.assertEqual(len(before), len(after))

        def contrast(times):
            return sum(30 <= t < 40 for t in times) - sum(20 <= t < 30 for t in times)

        self.assertEqual((contrast(before), contrast(after)), (-2, 2))


def replay(root):
    if not __debug__:
        raise RuntimeError("Run without -O so the T-642 checksum asserts stay enabled")
    with contextlib.redirect_stdout(io.StringIO()):
        rows = list(run.cases(root, True))
    other = list(check.rebuild(root))
    assert len(rows) == len(other) == 497
    for case, (key, predictors, outcome) in zip(rows, other, strict=True):
        assert case.tag == key[0]
        np.testing.assert_allclose([*case.x[0], case.sign], predictors, atol=1e-8)
        np.testing.assert_allclose(case.y[0], outcome, atol=1e-8)
    day, chain, _, _ = run.arrays(rows)
    y = np.array([r.y[0] for r in rows])
    a, b, _ = run.predict(rows, y)
    for tags, (n, h, f) in zip(
        (run.parent.DEV, run.parent.LATER), check.recount(other), strict=True
    ):
        use = np.isin(day, tags)
        assert use.sum() == n
        w = run.weights(day[use], chain[use])
        mse = w @ np.column_stack((a[use] - y[use], b[use] - y[use])) ** 2
        np.testing.assert_allclose(mse, [h, f], rtol=1e-10)
    # Second H3 count. Use the actual Tag column and split at long pauses.
    import pandas as pd

    with (root / "retag.csv").open() as source:
        table = pd.DataFrame(csv.DictReader(source))
    table = table[table.Focal == "0.0"].copy()
    table["start"] = table.TsTo.map(Decimal)
    table["long"] = (table.guy_coda_type.str.strip() == "1+1+3") & (
        table.Duration.astype(float) >= 1.075
    )
    totals = np.zeros(3, dtype=int)
    primary = np.zeros(3, dtype=int)
    for (tag, _, _), g in table.groupby(["Tag", "REC", "Whale"]):
        g = g.sort_values("start", kind="stable")
        gaps = g.start.diff()
        spans = (~((gaps > 0) & (gaps <= 12))).cumsum()
        for _, seq in g.groupby(spans):
            sums = seq.long.rolling(4).sum()
            delta = sums.diff(4).dropna()
            counts = np.array([(delta < 0).sum(), (delta == 0).sum(), (delta > 0).sum()])
            totals += counts
            if tag[2:] in run.TAGS:
                primary += counts
    print("H3 decrease, unchanged, increase", primary, totals)
    assert primary.sum() == 561 and totals.sum() == 679


if __name__ == "__main__":
    if len(sys.argv) > 1:
        replay(Path(sys.argv.pop(1)))
    unittest.main()
