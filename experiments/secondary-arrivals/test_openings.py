"""Streaming, censoring, donor, and score checks using synthetic waveforms."""

import sys
import unittest
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace as Record

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))


import at_sea as c
import outcome as k
import waveform as w

M, F = c.MS, c.FS
BASE = c.Field("local", "Atlantic", "site", "here", "-", 0, 0, 9 * F, ())
DELAY = 17 * M
FIX = (2 * F, 2 * F + 90 * M, 2 * F + 183 * M, 2 * F + 286 * M)
KERNEL = np.random.default_rng(99).normal(size=w.PACK + 2 * c.LAG)


def claim(field=BASE, t=FIX, delay=DELAY):
    return k.Claim(field, t, "short", Record(delay=delay), None, None)


def atom(t, level=1, wave=KERNEL):
    return c.Atom(t, level, wave)


def planted():
    x = np.random.default_rng(392).integers(-7, 8, 3 * F, dtype=np.int16)
    for t in FIX:
        x[t] = 24000
        x[t + DELAY] = -7800
    return x


class Regions(unittest.TestCase):
    def test_touch_end(self):
        end = FIX[-1] + c.QUIET
        self.assertFalse(replace(BASE, masked=((end, end + 80),)).touches(FIX))
        self.assertTrue(replace(BASE, masked=((end - 1, end + 80),)).touches(FIX))

    def test_touch_start(self):
        end = FIX[0] - c.OLD
        self.assertFalse(replace(BASE, masked=((0, end),)).touches(FIX))
        self.assertTrue(replace(BASE, masked=((0, end + 1),)).touches(FIX))

    def test_absolute(self):
        field = replace(BASE, left=5 * F, masked=((5 * F, 6 * F),))
        self.assertTrue(field.touches(FIX))

    def test_require_sealed_forecast(self):
        with self.assertRaises(ValueError):
            k.sealed(k.HERE / "roster.txt", k.LOCK)


class Detector(unittest.TestCase):
    def test_packet_stops_at_issue_even_inside_a_batch(self):
        p = 3000
        raw = np.random.default_rng(907).integers(-1000, 1001, p + 2100, dtype=np.int16)
        stop = p + c.WAIT
        truncated = raw[:stop]
        y = np.convolve(truncated.astype(float), w.FIR, mode="same")
        expected = y[p - w.PRE - c.LAG : p - w.PRE + w.PACK + c.LAG]
        raw[stop:] = 32767
        np.testing.assert_allclose(c.packet_at(raw, p), expected, atol=1e-10)
        np.testing.assert_array_equal(c.packet_at(raw, p), c.packet_at(truncated, p))
        with self.assertRaises(ValueError):
            c.packet_at(raw[: stop - 1], p)

    def test_strict_order(self):
        with self.assertRaises(ValueError):
            list(c.group([atom(40), atom(40)]))

    def test_strength(self):
        self.assertIsNone(c.win([[atom(0)]], atom(100 * M, 8.0)))
        self.assertEqual(c.win([[atom(0)]], atom(100 * M, 7.9)), 0)

    def test_likeness(self):
        self.assertAlmostEqual(c.similar(atom(0), atom(1, wave=5 * KERNEL)), 1.0, 12)
        self.assertLess(c.similar(atom(0), atom(1, wave=-KERNEL)), 0.55)

    def test_signed(self):
        self.assertIsNone(c.win([[atom(0)]], atom(100 * M, wave=-KERNEL)))

    def test_first_anchor(self):
        self.assertIsNone(c.win([[atom(0, wave=-KERNEL), atom(50 * M)]], atom(100 * M)))

    def test_min_gap(self):
        self.assertIsNone(c.win([[atom(0)]], atom(35 * M - 1)))
        self.assertEqual(c.win([[atom(0)]], atom(35 * M)), 0)

    def test_max_gap(self):
        self.assertIsNone(c.win([[atom(0)]], atom(c.OLD + 1)))
        self.assertEqual(c.win([[atom(0)]], atom(c.OLD)), 0)

    def test_win(self):
        self.assertEqual(c.win([[atom(0)], [atom(1), atom(41 * M)]], atom(80 * M)), 1)
        self.assertEqual(c.win([[atom(1)], [atom(0)]], atom(80 * M)), 1)

    def test_order_and_reset(self):
        later = tuple(t - FIX[0] + FIX[-1] + c.QUIET for t in FIX)
        values = (*FIX, later[0] - 1, *later)
        self.assertEqual(list(c.group(map(atom, values))), [FIX, later])

    def test_short(self):
        self.assertEqual(c.scan(np.ones(400, dtype=np.int16)), ((), ()))

    def test_quiet(self):
        self.assertEqual(c.scan(np.zeros(2 * F, dtype=np.int16)), ((), ()))

    def test_invalid_inputs(self):
        for x in (np.zeros((20, 2), dtype=np.int16), np.zeros(20)):
            with self.assertRaises(ValueError):
                c.scan(x)

    def test_preferred_peak(self):
        z = np.zeros(3600)
        z[2600] = z[2700] = 26
        self.assertEqual(c.filter_candidates(z, 2550, 2720, 25), [2600])

    def test_nearby_flank(self):
        z = np.zeros(3600)
        z[600] = 10
        z[2600] = 26
        self.assertEqual(c.filter_candidates(z, 2550, 2720, 25), [])


class Stream(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = planted()
        cls.times, cls.groups = c.scan(cls.raw)

    def test_single_four(self):
        self.assertEqual(len(self.groups), 1)
        for t, r in zip(self.groups[0], FIX, strict=True):
            self.assertLessEqual(abs(t - r), 4)

    def test_future_cut(self):
        c.verify(self.raw, self.times, self.groups)
        t = self.groups[0]
        with self.assertRaises(ValueError):
            c.open_prefix(self.raw[: t[-1] + c.WAIT - 1], t)

    def test_whole_vs_batched(self):
        self.assertEqual(c.scan(self.raw, batch=1), (self.times, self.groups))

    def test_admit_and_hit(self):
        t = self.groups[0]
        first, calls = c.open_prefix(self.raw, t, verify=True)
        q = calls["short"]
        self.assertLessEqual(abs(q.delay - DELAY), 3)
        wave = k.template(self.raw, t[0] + q.template)
        z = k.assess(self.raw, k.Claim(BASE, t, "short", q, first, wave), None)
        self.assertTrue(z.score())
        self.assertFalse(z.score(300))
        self.assertFalse(z.score(-300))

    def test_censored(self):
        t = self.groups[0]
        self.assertEqual(c.predicted(self.raw[: t[-1] + c.QUIET - 1], t, False), ("no-future", {}))

    def test_manifest(self):
        text = c.manifest([(replace(BASE, right=len(self.raw)), self.raw)])
        self.assertIn("summary total outside all=1", text)
        self.assertIn("good=1 short=1", text)


class Comparisons(unittest.TestCase):
    def test_must_match_template(self):
        h = k.Arrival(0, -20, 6, 0.55, 0.01, None)
        self.assertTrue(h.ok)
        self.assertFalse(h.other)
        self.assertFalse(replace(h, similarity=0.54999).ok)
        self.assertTrue(replace(h, rival=0.55).other)

    def test_bounds(self):
        h = k.Arrival(1, 9, -6, 0.62, 0.9, 0.7)
        self.assertTrue(h.ok)
        self.assertFalse(replace(h, level=9.00001).ok)
        self.assertFalse(replace(h, level=-20.00001).other)
        self.assertFalse(replace(h, error=-6.0001).ok)

    def test_denominators(self):
        self.assertFalse(claim(delay=2599).valid(1600))
        self.assertTrue(claim(delay=2600).valid(1600))
        self.assertFalse(claim(delay=3379).valid(300, True))
        self.assertTrue(claim(delay=3380).valid(300, True))

    def test_donors(self):
        a = claim()
        b = claim(replace(BASE, section=1))
        z = claim(replace(BASE, section=2, file="there"))
        self.assertEqual(k.exchange([a, b]), {})
        donor = k.exchange([a, b, z])
        self.assertEqual(donor[a.key].key, z.key)
        self.assertEqual(donor[b.key].key, z.key)
        self.assertEqual(donor[z.key].key, a.key)

    def test_donor_strata(self):
        a = claim()
        b = claim(replace(BASE, section=1, file="away"))
        for q in (
            replace(b, arm="long"),
            claim(replace(b.field, ocean="Pacific")),
            claim(replace(b.field, masked=((1, 6 * F),))),
        ):
            self.assertEqual(k.exchange([a, q]), {})

    def test_file_averages(self):
        yes = k.Arrival(0, 0, 0, 1.0, 0.6, 0.7)
        a = k.Result(claim(), {0: yes}, None, None, None)
        b = k.Result(claim(replace(BASE, file="other")), {}, None, None, None)
        self.assertEqual(k.rates([a, a, b], 300, True), [0.5, 0, 0])
        self.assertEqual(k.rates([a, a, b], 300, False), [2 / 3, 0, 0])


if __name__ == "__main__":
    unittest.main()
