"""Offline unit tests for tools/null_bench.py.

Requires Python 3.11+ and NumPy (matching tools/null_bench.py). Uses only the
standard library unittest runner and needs no network access or data files.

Usage:
    python3 -I tools/test_null_bench.py -v
"""
from __future__ import annotations

import contextlib
import io
import subprocess
import sys
import unittest
from pathlib import Path

import numpy as np

TOOLS_DIR = Path(__file__).resolve().parent
TOOL = TOOLS_DIR / "null_bench.py"
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import null_bench as nb  # noqa: E402


class TestConstantsAndWorlds(unittest.TestCase):
    def test_constants_and_bench_schema(self):
        self.assertEqual(nb.SETS, 999)
        self.assertEqual(len(nb.PER_DATE), 13)
        self.assertEqual(sum(nb.PER_DATE), 75)
        self.assertEqual(len(nb.GROUPS), 118)
        self.assertEqual(sum(nb.GROUPS), 195)
        self.assertEqual(nb.LISTED, (0.25, 0.80))
        self.assertEqual(len(nb.BENCH), 8)
        for name, world, usual, fixed, effect in nb.BENCH:
            self.assertIsInstance(name, str)
            self.assertTrue(callable(world))
            self.assertTrue(callable(usual))
            self.assertTrue(callable(fixed))
            self.assertGreater(effect, 0.0)
        self.assertEqual(nb.HEAD.count("|"), 6)

    def test_ar_length_moments_and_determinism(self):
        one = nb.ar(np.random.default_rng(1), 1, 0.8)
        self.assertEqual(one.shape, (1,))

        a = nb.ar(np.random.default_rng(42), 50, 0.65)
        b = nb.ar(np.random.default_rng(42), 50, 0.65)
        np.testing.assert_array_equal(a, b)

        white = nb.ar(np.random.default_rng(7), 2000, 0.0)
        corr_white = float(np.corrcoef(white[:-1], white[1:])[0, 1])
        self.assertLess(abs(corr_white), 0.1)

        smooth = nb.ar(np.random.default_rng(7), 2000, 0.8)
        corr_smooth = float(np.corrcoef(smooth[:-1], smooth[1:])[0, 1])
        self.assertGreater(corr_smooth, 0.65)
        self.assertGreater(float(smooth.std()), 0.7)
        self.assertLess(float(smooth.std()), 1.3)

    def test_exchanges_and_tempo_worlds(self):
        self.assertEqual(nb.exchanges(np.random.default_rng(1), per_date=()), [])

        study = nb.exchanges(np.random.default_rng(3), per_date=(1, 2))
        self.assertEqual([d for d, _, _ in study], [0, 1, 1])
        for _, x, y in study:
            self.assertEqual(x.shape, y.shape)
            self.assertGreaterEqual(len(x), 6)
            self.assertLessEqual(len(x), 180)
            self.assertTrue(set(np.unique(x)).issubset({0.0, 1.0}))
            self.assertTrue(set(np.unique(y)).issubset({0.0, 1.0}))

        # Full binary effect forces listener slot to 1 whenever caller slot is 1.
        forced = nb.exchanges(np.random.default_rng(5), effect=1.0, per_date=(4,))
        for _, x, y in forced:
            self.assertTrue(np.all(y[x > 0] == 1.0))

        # drift=False produces a valid but distinct study under the same seed.
        no_drift = nb.exchanges(np.random.default_rng(3), drift=False, per_date=(1, 2))
        self.assertEqual(len(no_drift), 3)

        # tempo() wrapper is identical to exchanges(..., tempo=True).
        t1 = nb.tempo(np.random.default_rng(9), effect=0.2)
        t2 = nb.exchanges(np.random.default_rng(9), effect=0.2, tempo=True)
        self.assertEqual(len(t1), len(t2))
        for (d1, x1, y1), (d2, x2, y2) in zip(t1, t2):
            self.assertEqual(d1, d2)
            np.testing.assert_array_equal(x1, x2)
            np.testing.assert_array_equal(y1, y2)

    def test_files_world(self):
        self.assertEqual(nb.files(np.random.default_rng(1), count=0), [])

        capped = nb.files(np.random.default_rng(2), count=10, most=3)
        self.assertEqual(len(capped), 10)
        for true_lag, turned in capped:
            self.assertIsInstance(float(true_lag), float)
            self.assertEqual(len(turned), 3)

        # With smear=0, positive effect lifts only the true lag, leaving turned lags unchanged.
        base = nb.files(np.random.default_rng(11), effect=0.0, count=8, smear=0.0)
        lifted = nb.files(np.random.default_rng(11), effect=5.0, count=8, smear=0.0)
        for (t0, b0), (t1, b1) in zip(base, lifted):
            self.assertGreater(t1, t0)
            np.testing.assert_allclose(b1, b0)

        # With smear > 0, turned lags also rise.
        smeared = nb.files(np.random.default_rng(11), effect=5.0, count=8, smear=0.5)
        for (t0, b0), (t1, b1) in zip(base, smeared):
            self.assertGreater(t1, t0)
            self.assertTrue(np.all(b1 > b0))

        # Shared drift lifts true lag more than the farthest turned lag.
        shared = nb.files(np.random.default_rng(11), shared=2.0, count=8)
        for (t0, b0), (t1, b1) in zip(base, shared):
            self.assertGreater(t1 - t0, b1[-1] - b0[-1])

    def test_dives_world(self):
        empty = nb.dives(np.random.default_rng(1), dates=0)
        self.assertEqual(empty.shape, (0,))

        rows = nb.dives(np.random.default_rng(4), dates=5)
        self.assertEqual(rows.ndim, 2)
        self.assertEqual(rows.shape[1], 5)
        self.assertTrue(np.issubdtype(rows.dtype, np.integer))
        self.assertTrue(set(rows[:, 0]).issubset(set(range(5))))
        self.assertTrue(set(np.unique(rows[:, 1:3])).issubset({0, 1}))
        for _, _, _, b2, a2 in rows:
            if b2 == -1:
                self.assertEqual(a2, -1)
            else:
                self.assertIn(b2, (0, 1))
                self.assertIn(a2, (0, 1))

        # Zero listing probability produces no listed calls.
        none_listed = nb.dives(np.random.default_rng(4), dates=5, listed=(0.0, 0.0))
        self.assertTrue(np.all(none_listed[:, 1:3] == 0))
        comp = none_listed[none_listed[:, 3] >= 0]
        if len(comp):
            self.assertTrue(np.all(comp[:, 3:5] == 0))

        # Full listing probability means companion tags list the exact same calls.
        all_listed = nb.dives(np.random.default_rng(4), dates=8, listed=(1.0, 1.0))
        comp = all_listed[all_listed[:, 3] >= 0]
        self.assertGreater(len(comp), 0)
        np.testing.assert_array_equal(comp[:, 1:3], comp[:, 3:5])

    def test_dated_world(self):
        enc0, lab0, val0 = nb.dated(np.random.default_rng(6), effect=0.0, groups=(1, 2, 3))
        enc1, lab1, val1 = nb.dated(np.random.default_rng(6), effect=10.0, groups=(1, 2, 3))
        np.testing.assert_array_equal(enc0, enc1)
        np.testing.assert_array_equal(lab0, lab1)
        self.assertEqual(len(enc0), 6)
        self.assertEqual(sorted(np.bincount(enc0).tolist()), [1, 2, 3])
        # Label is constant within each encounter and half of encounters (floor) are True.
        enc_labels = []
        for e in np.unique(enc0):
            vals = np.unique(lab0[enc0 == e])
            self.assertEqual(len(vals), 1)
            enc_labels.append(bool(vals[0]))
        self.assertEqual(sum(enc_labels), 1)
        np.testing.assert_allclose(val1[lab0] - val0[lab0], 10.0)
        np.testing.assert_allclose(val1[~lab0], val0[~lab0])


class TestPrimitivesAndHelpers(unittest.TestCase):
    def test_above_exact_ties_and_empty(self):
        self.assertAlmostEqual(nb.above(10.0, np.array([1.0, 2.0, 3.0])), 1 / 4)
        self.assertAlmostEqual(nb.above(0.0, np.array([1.0, 2.0, 3.0])), 1.0)
        # Ties within 1e-9 count against a finding; values below seen - 1e-9 do not.
        self.assertAlmostEqual(nb.above(1.0, np.array([1.0 - 5e-10, 0.0])), 2 / 3)
        self.assertAlmostEqual(nb.above(1.0, np.array([1.0 - 1e-6, 0.0])), 1 / 3)
        self.assertAlmostEqual(nb.above(5.0, np.array([])), 1.0)

    def test_pooled_extremes_and_determinism(self):
        pools = [np.array([0.0, 1.0, 2.0]), np.array([-1.0, 0.0, 1.0])]
        self.assertAlmostEqual(
            nb.pooled([10.0, 10.0], pools, np.random.default_rng(1)),
            1 / (nb.SETS + 1),
        )
        self.assertAlmostEqual(
            nb.pooled([-10.0, -10.0], pools, np.random.default_rng(1)),
            1.0,
        )
        p1 = nb.pooled([1.0, 0.5], pools, np.random.default_rng(123))
        p2 = nb.pooled([1.0, 0.5], pools, np.random.default_rng(123))
        self.assertEqual(p1, p2)

    def test_turns_exact_circular_covariance(self):
        x = np.array([1.0, 3.0, -2.0, 4.0, 0.5])
        y = np.array([2.0, -1.0, 5.0, 0.0, 1.5])
        got = nb.turns(x, y)
        xc, yc = x - x.mean(), y - y.mean()
        expected = np.array([np.roll(xc, -k) @ yc for k in range(len(x))])
        np.testing.assert_allclose(got, expected, atol=1e-12)
        np.testing.assert_allclose(nb.turns(np.ones(5), y), np.zeros(5), atol=1e-12)

    def test_level_detrending(self):
        np.testing.assert_allclose(nb.level(np.full(8, 3.5)), np.zeros(8), atol=1e-12)
        np.testing.assert_allclose(nb.level(2.0 + 3.0 * np.arange(8)), np.zeros(8), atol=1e-12)
        z = np.array([1.0, 4.0, 2.0, 8.0, 5.0, 7.0])
        out = nb.level(z)
        t = np.arange(len(z)) - (len(z) - 1) / 2
        self.assertAlmostEqual(float(out.mean()), 0.0, places=12)
        self.assertAlmostEqual(float(t @ out), 0.0, places=12)

    def test_by_date_sorts_and_groups(self):
        self.assertEqual(list(nb.by_date([])), [])
        a, b, c = np.array([1.0]), np.array([2.0]), np.array([3.0])
        study = [(2, a, b), (0, b, c), (2, c, a)]
        grouped = list(nb.by_date(study))
        self.assertEqual(len(grouped), 2)
        np.testing.assert_array_equal(grouped[0][0][0], b)
        np.testing.assert_array_equal(grouped[0][1][0], c)
        self.assertEqual(len(grouped[1][0]), 2)
        np.testing.assert_array_equal(grouped[1][0][0], a)
        np.testing.assert_array_equal(grouped[1][0][1], c)

    def test_signs_exact_values(self):
        self.assertEqual(nb.signs(0, 0), 1.0)
        self.assertAlmostEqual(nb.signs(5, 0), 1 / 32)
        self.assertAlmostEqual(nb.signs(0, 5), 1.0)
        self.assertAlmostEqual(nb.signs(1, 1), 0.75)
        self.assertAlmostEqual(nb.signs(2, 1), 0.5)
        self.assertAlmostEqual(nb.signs(6, 0), 1 / 64)

    def test_limits_wilson_bounds_and_symmetry(self):
        for k, n in ((0, 100), (5, 100), (50, 100), (95, 100), (100, 100)):
            lo, hi = nb.limits(k, n)
            self.assertGreaterEqual(lo, -1e-12)
            self.assertLessEqual(lo, k / n + 1e-12)
            self.assertGreaterEqual(hi, k / n - 1e-12)
            self.assertLessEqual(hi, 1.0 + 1e-12)
        lo1, hi1 = nb.limits(17, 200)
        lo2, hi2 = nb.limits(183, 200)
        self.assertAlmostEqual(lo1, 1.0 - hi2, places=12)
        self.assertAlmostEqual(hi1, 1.0 - lo2, places=12)
        with self.assertRaises(ZeroDivisionError):
            nb.limits(0, 0)


class TestNullMethods(unittest.TestCase):
    def _signal_study(self):
        rng = np.random.default_rng(101)
        out = []
        for d in range(4):
            for _ in range(3):
                x = rng.standard_normal(20)
                out.append((d, x, x.copy()))
        return out

    def test_rotate_variants_and_band_fallback(self):
        study = self._signal_study()
        for fn in (nb.rotate, nb.rotate_band, nb.rotate_whole, nb.rotate_date):
            p1 = fn(study, np.random.default_rng(7))
            p2 = fn(study, np.random.default_rng(7))
            self.assertEqual(p1, p2)
            self.assertGreaterEqual(p1, 1 / (nb.SETS + 1))
            self.assertLessEqual(p1, 1.0)
            self.assertLess(p1, 0.05)

        # Band larger than maximum circular shift falls back to [c[0]], giving p == 1.0.
        short = [(0, np.arange(6, dtype=float), np.arange(6, dtype=float))]
        self.assertEqual(nb.rotate(short, np.random.default_rng(1), band=10), 1.0)

    def test_flips_and_flip_exchanges(self):
        self.assertEqual(nb.flips([0.0, 0.0, 0.0], np.random.default_rng(1)), 1.0)
        p_pos = nb.flips([1.0] * 12, np.random.default_rng(1))
        self.assertLess(p_pos, 0.01)

        # Pure linear drift is removed by level(), leaving zero scores -> p == 1.0.
        t = np.arange(10, dtype=float)
        drift_only = [(0, t, 2.0 * t + 1.0), (1, -t, 3.0 * t)]
        self.assertEqual(nb.flip_exchanges(drift_only, np.random.default_rng(1)), 1.0)

        p1 = nb.flip_exchanges(self._signal_study(), np.random.default_rng(12))
        p2 = nb.flip_exchanges(self._signal_study(), np.random.default_rng(12))
        self.assertEqual(p1, p2)
        self.assertLess(p1, 0.05)

    def test_shuffle_methods(self):
        x = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        seen, null = nb.shuffles(x, x, np.random.default_rng(3))
        self.assertEqual(null.shape, (nb.SETS,))
        self.assertAlmostEqual(seen, float((x - x.mean()) @ (x - x.mean())))
        s0, n0 = nb.shuffles(np.ones(5), x, np.random.default_rng(3))
        self.assertEqual(s0, 0.0)
        np.testing.assert_array_equal(n0, np.zeros(nb.SETS))

        study = self._signal_study()
        for fn in (nb.shuffle_date, nb.shuffle_exchange):
            p1 = fn(study, np.random.default_rng(19))
            p2 = fn(study, np.random.default_rng(19))
            self.assertEqual(p1, p2)
            self.assertLess(p1, 0.05)

        # Single-element exchanges have zero centered variance -> p == 1.0.
        singleton = [(0, np.array([3.0]), np.array([5.0]))]
        self.assertEqual(
            nb.shuffle_exchange(singleton, np.random.default_rng(19), block=4),
            1.0,
        )
        # Larger blocks preserve more local structure and remain deterministic.
        pb1 = nb.shuffle_exchange(study, np.random.default_rng(19), block=4)
        pb2 = nb.shuffle_exchange(study, np.random.default_rng(19), block=4)
        self.assertEqual(pb1, pb2)
        p_large = nb.shuffle_exchange(study, np.random.default_rng(19), block=100)
        self.assertGreater(p_large, nb.shuffle_exchange(study, np.random.default_rng(19), block=1))

        # One exchange per date -> centered per-date means are all 0 -> p == 1.0.
        one_per_date = [(d, np.array([1.0, 2.0]), np.array([3.0, 4.0])) for d in range(4)]
        self.assertEqual(nb.shuffle_date_units(one_per_date, np.random.default_rng(1)), 1.0)

        # Multiple correlated exchange means per date -> small p.
        means_study = [
            (0, np.full(4, float(k)), np.full(4, float(k))) for k in range(10)
        ]
        self.assertLess(nb.shuffle_date_units(means_study, np.random.default_rng(1)), 0.05)

    def test_turned_files_methods(self):
        strong = [(10.0, np.array([0.0, 1.0, -1.0])) for _ in range(8)]
        self.assertAlmostEqual(
            nb.turned_files(strong, np.random.default_rng(5)),
            1 / (nb.SETS + 1),
        )
        p_kept1 = nb.turned_files_kept(strong, np.random.default_rng(5))
        p_kept2 = nb.turned_files_kept(strong, np.random.default_rng(5))
        self.assertEqual(p_kept1, p_kept2)
        self.assertLess(p_kept1, 0.01)

    def test_dive_sign_and_flip_methods(self):
        # Rows: (date, before, after, before2, after2)
        # Dates 0..4 have after > before (5 up, 0 down -> p = 1/32); date 5 is tied (excluded).
        # Companion rows exist on dates 0, 1, 2 (3 up, 0 down -> p = 1/8).
        rows = np.array([
            [0, 0, 1, 0, 1],
            [1, 0, 1, 0, 1],
            [2, 0, 1, 0, 1],
            [3, 0, 1, -1, -1],
            [4, 0, 1, -1, -1],
            [5, 1, 1, -1, -1],
        ], dtype=int)
        self.assertAlmostEqual(nb.date_signs(rows, 1, 2), 1 / 32)
        self.assertAlmostEqual(nb.sign_dates(rows, np.random.default_rng(1)), 1 / 32)
        self.assertAlmostEqual(nb.sign_dates_even(rows, np.random.default_rng(1)), 1 / 8)

        p_flip1 = nb.flip_dates_even(rows, np.random.default_rng(8))
        p_flip2 = nb.flip_dates_even(rows, np.random.default_rng(8))
        self.assertEqual(p_flip1, p_flip2)
        self.assertGreaterEqual(p_flip1, 1 / (nb.SETS + 1))
        self.assertLessEqual(p_flip1, 1.0)

        # No companion tags (-1 everywhere) and empty table both return 1.0 cleanly.
        no_comp = rows[rows[:, 3] == -1]
        self.assertEqual(nb.sign_dates_even(no_comp, np.random.default_rng(1)), 1.0)
        self.assertEqual(nb.flip_dates_even(no_comp, np.random.default_rng(1)), 1.0)
        empty = np.zeros((0, 5), dtype=int)
        self.assertEqual(nb.sign_dates(empty, np.random.default_rng(1)), 1.0)
        self.assertEqual(nb.sign_dates_even(empty, np.random.default_rng(1)), 1.0)
        self.assertEqual(nb.flip_dates_even(empty, np.random.default_rng(1)), 1.0)

    def test_split_and_permute_methods(self):
        label = np.array([True] * 8 + [False] * 8)
        value = np.array([5.0] * 8 + [0.0] * 8)
        p_pos = nb.split(label, value - value.mean(), np.random.default_rng(4))
        p_neg = nb.split(label, -(value - value.mean()), np.random.default_rng(4))
        p_inv = nb.split(~label, value - value.mean(), np.random.default_rng(4))
        self.assertEqual(p_pos, p_neg)
        self.assertEqual(p_pos, p_inv)
        self.assertLess(p_pos, 0.01)

        study = nb.dated(np.random.default_rng(10), effect=3.0, groups=(1,) * 12 + (2,) * 6)
        pd1 = nb.permute_dates(study, np.random.default_rng(15))
        pd2 = nb.permute_dates(study, np.random.default_rng(15))
        self.assertEqual(pd1, pd2)
        self.assertLess(pd1, 0.05)

        pe1 = nb.permute_encounters(study, np.random.default_rng(15))
        pe2 = nb.permute_encounters(study, np.random.default_rng(15))
        self.assertEqual(pe1, pe2)
        self.assertLess(pe1, 0.05)


class TestBenchAndCLI(unittest.TestCase):
    def test_pvalues_rates_and_false_alarm(self):
        p1 = nb.pvalues(nb.turned_files_kept, nb.files, studies=6, seed=3, count=5, most=3)
        p2 = nb.pvalues(nb.turned_files_kept, nb.files, studies=6, seed=3, count=5, most=3)
        self.assertEqual(p1.shape, (6,))
        np.testing.assert_array_equal(p1, p2)

        sample = np.array([0.01, 0.05, 0.07, 0.10, 0.50, 0.90, 0.95, 0.99, 1.0, 1.0])
        r = nb.rates(sample)
        self.assertEqual(set(r.keys()), {0.05, 0.10})
        self.assertAlmostEqual(r[0.05][0], 0.2)
        self.assertAlmostEqual(r[0.10][0], 0.4)
        self.assertEqual(r[0.05][1:], nb.limits(2, 10))
        self.assertEqual(r[0.10][1:], nb.limits(4, 10))

        fa = nb.false_alarm(nb.turned_files_kept, nb.files, studies=6, seed=3, count=5, most=3)
        self.assertEqual(fa, nb.rates(p1))

    def test_honest_power(self):
        # Too few studies for any cut to have <= 5% alarms -> None.
        self.assertIsNone(nb.honest_power(np.array([0.01, 0.2, 0.5, 0.9]), np.array([0.005, 0.5])))

        # 20 studies: smallest p occurs once (1/20 = 5%), so cut is 0.002.
        none = np.array([0.002] + [0.5] * 19)
        planted = np.array([0.001, 0.002, 0.01, 0.5])
        self.assertAlmostEqual(nb.honest_power(none, planted), 0.5)

    def test_line_formatting(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            nb.line("smoke row", nb.files, nb.turned_files, nb.turned_files_kept, 0.5, 4)
        out = buf.getvalue().strip()
        parts = out.split("|")
        self.assertEqual(len(parts), 7)
        self.assertTrue(parts[0].startswith("smoke row"))
        # With studies=4, honest_power is None for both columns -> "- to -".
        self.assertIn("- to   -", parts[5])

    def test_cli_subprocess_isolated(self):
        # 1. Verify --quick and default CLI banners and table headers via python3 -I.
        for extra_args, expected_banner in (
            (["--quick"], "Made-up worlds, 200 studies a cell"),
            ([], "Made-up worlds, 2000 studies a cell"),
        ):
            with subprocess.Popen(
                [sys.executable, "-I", "-u", str(TOOL), *extra_args],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            ) as proc:
                try:
                    assert proc.stdout is not None
                    banner = proc.stdout.readline().rstrip("\n")
                    header = proc.stdout.readline().rstrip("\n")
                finally:
                    proc.terminate()
                    try:
                        proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                        proc.wait(timeout=5)
            self.assertEqual(banner, expected_banner)
            self.assertEqual(header, nb.HEAD)

        # 2. Verify full end-to-end exit-0 execution in isolated Python (-I).
        snippet = (
            f"import sys; sys.path.insert(0, {str(TOOLS_DIR)!r}); "
            "import null_bench as nb; "
            "nb.line('cli smoke', nb.files, nb.turned_files, nb.turned_files_kept, 0.5, 4)"
        )
        res = subprocess.run(
            [sys.executable, "-I", "-c", snippet],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        self.assertIn("cli smoke", res.stdout)
        self.assertEqual(res.stdout.strip().count("|"), 6)


if __name__ == "__main__":
    unittest.main()
