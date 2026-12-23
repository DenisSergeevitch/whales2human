"""Guards for joins, splitting, weights, shifts and decision boundaries."""

import csv
import runpy
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MODULE = runpy.run_path(str(HERE / "analysis.py"))
Design = MODULE["Design"]


class ModelChecks(unittest.TestCase):
    def setUp(self):
        self.d = Design()

    def test_exact_join_and_bins(self):
        d = self.d
        self.assertEqual(len(d.dates), 75)
        self.assertEqual(sum(d.n), 7927)
        self.assertEqual([len(x) for x in d.blocks], [14, 9, 12, 7, 6, 10, 8, 9])
        self.assertEqual(d.dates, [r["date"] for r in d.ocean])
        self.assertEqual(d.dates, [r["date"] for r in d.days])
        with self.assertRaises(ValueError):
            MODULE["keyed"](d.days + d.days[:1])
        for a, b, pair in zip(d.a, d.b, d.pairs, strict=True):
            self.assertEqual((d.dates[a], d.dates[b]), (pair["date_a"], pair["date_b"]))
        # Reconstruct a pair without using the analysis histogram routine.
        i = next(
            i
            for i, p in enumerate(d.pairs)
            if p["date_a"] == "1999-03-13" and p["date_b"] == "1999-04-06"
        )
        left = np.array([0, 72, 0, 1, 1, 2, 1, 1, 1]) / 79
        right = np.array([0, 0, 31, 5, 10, 4, 1, 2, 6]) / 59
        self.assertAlmostEqual(d.y[i], np.sum((np.sqrt(left) - np.sqrt(right)) ** 2) / 2)
        self.assertAlmostEqual(d.exposure()[i], 0.07815)

    def test_split_isolation_and_weights(self):
        for d in (self.d, Design(no_reg=True), Design(drop_year=1985), Design(drop_year=1987)):
            coverage = np.zeros(len(d.pairs))
            for year, train, test, w, v in d.folds:
                coverage += test
                self.assertFalse(set(d.day_ids(train)) & set(d.day_ids(test)))
                self.assertTrue(all(int(d.dates[i][:4]) == year for i in d.day_ids(test)))
                for mask, weights in ((train, w), (test, v)):
                    self.assertAlmostEqual(sum(weights), 1)
                    years = d.years[mask]
                    clans = np.array([p["clan"] for p in d.pairs])[mask]
                    for y in set(years):
                        self.assertAlmostEqual(sum(weights[years == y]), 1 / len(set(years)))
                        blocks = set(clans[years == y])
                        for clan in blocks:
                            inside = weights[(years == y) & (clans == clan)]
                            np.testing.assert_allclose(
                                inside, 1 / (len(set(years)) * len(blocks) * len(inside))
                            )
            np.testing.assert_array_equal(coverage, np.ones(len(d.pairs)))

    def test_holdout_cannot_change_training(self):
        d = self.d
        _, _, test, _, _ = d.folds[1]
        scores, pred = MODULE["score"](d, d.exposure())
        d.y[test] = 1.7
        again, other = MODULE["score"](d, d.exposure())
        np.testing.assert_array_equal(pred[test], other[test])
        self.assertEqual(scores[1]["slope_per_c"], again[1]["slope_per_c"])
        d.base[np.flatnonzero(test)[0]] += 1000
        _, last = MODULE["score"](d, d.exposure())
        np.testing.assert_array_equal(pred[test][1:], last[test][1:])

    def test_shift_preserves_each_block(self):
        d = self.d
        original = d.exposure()
        shifted = d.exposure(rng=np.random.default_rng(20261221))
        self.assertFalse(np.array_equal(original, shifted))
        for block in d.blocks:
            idx = np.isin(d.a, block)
            np.testing.assert_allclose(sorted(shifted[idx]), sorted(original[idx]))

    def test_ridge_penalty_and_constant(self):
        # Weighted x mean 2, variance 3. y=1+2x. Standardised slope shrinks by 1/1.1.
        x = np.array([[-1.0, 4.0], [3.0, 4.0]])
        pred, coef, sdcoef = MODULE["fit"](
            x[:, ::-1],
            np.array([-1.0, 7.0]),
            np.array([0.25, 0.75]),
            np.array([[10.0, 2.0], [10.0, 6.0]]),
        )
        np.testing.assert_allclose(pred, [5, 5 + 8 / 1.1])
        self.assertAlmostEqual(coef, 2 / 1.1)
        self.assertAlmostEqual(sdcoef, np.sqrt(3) * 2 / 1.1)

    def test_frozen_verdict(self):
        def verdict(years=7, gain=0.01, slope=0.1, wins=5, worst=0.01, beat=0.95):
            return MODULE["decide"](
                {"years": years, "gain": gain, "median_slope_per_c": slope, "wins": wins},
                [{"gain": worst}],
                {"fraction_beaten": beat},
            )

        self.assertEqual(verdict(), "promising association")
        self.assertEqual(verdict(years=6), "descriptive only")
        self.assertEqual(verdict(gain=0), "evidence against the specified prediction")
        self.assertEqual(verdict(slope=0), verdict(gain=0))
        for case in (verdict(wins=4), verdict(worst=0), verdict(beat=0.9499)):
            self.assertEqual(case, "inconclusive")

    def test_sensitivity_replay(self):
        # Every saved fold, including the seven fully refitted deletion analyses.
        with (HERE / "results/sensitivity_folds.csv").open(newline="", encoding="utf-8") as file:
            rows = list(csv.DictReader(file))
        self.assertEqual(len(rows), 74)
        for label in sorted({r["test"] for r in rows}):
            d = Design(
                drop_year=int(label[5:]) if label.startswith("drop_") else None,
                no_reg=label == "without_REG",
                unique=label == "unique_vectors",
                nonlinear=label == "nonlinear_space",
            )
            field = label[4:] if label.startswith("day_") else "prior3_c"
            folds, _ = MODULE["score"](d, d.exposure(field))
            for stored, new in zip([r for r in rows if r["test"] == label], folds, strict=True):
                for k, v in new.items():
                    np.testing.assert_allclose(float(stored[k]), v, rtol=1e-10, atol=1e-12)


if __name__ == "__main__":
    unittest.main()
