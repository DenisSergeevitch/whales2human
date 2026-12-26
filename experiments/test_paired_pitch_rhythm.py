"""Synthetic tests for T-1689. No research files needed."""
from contextlib import redirect_stdout
from io import StringIO
from types import SimpleNamespace
import unittest

import numpy as np

import paired_pitch_rhythm as p


class RhythmTest(unittest.TestCase):
    def test_project_a_sloped_wave_across_fractional_clock_offset(self):
        def wave(t):
            return 7. + t / 4 + 3. * np.sin(.46 * np.pi * t + .7)

        model = p.fit(wave(p.HISTORY))
        self.assertEqual(model.hz, .23)
        self.assertTrue(model.clear)
        expected = p.unit(p.detrend(wave(p.FUTURE + 1.037)))
        np.testing.assert_allclose(model.forecast(1.037), expected, atol=1e-12)

    def test_constant_or_linear_pitch_has_no_phase(self):
        with self.assertRaises(p.Unscorable):
            p.fit(2 * p.HISTORY + 5)
        with self.assertRaises(p.Unscorable):
            p.unit(p.detrend(np.ones(50)))

    def test_no_samples_at_or_after_cutoff_enter_fits(self):
        t = np.arange(600) / 10
        x = np.column_stack((t, np.sin(2 * np.pi * .25 * t)))
        y = x.copy()
        models = p.histories(x, y, 300, 310)
        x[300:] = np.nan
        y[310:] = np.nan
        self.assertEqual(models, p.histories(x, y, 300, 310))
        with self.assertRaises(p.Unscorable):
            p.histories(x, y, 301, 310)

    def test_different_offsets_and_amplitudes_give_the_same_shape(self):
        wave = np.sin(2 * np.pi * .2 * p.FUTURE)
        a = p.unit(p.detrend(wave))
        b = p.unit(p.detrend(7 * wave + 12 - 2 * p.FUTURE))
        np.testing.assert_allclose(p.mix(a, b), a, atol=1e-12)

    def test_exact_deadlines_and_thinning_on_one_tag(self):
        t = np.arange(600) / 10
        tag = np.column_stack((t, np.sin(.4 * np.pi * t)))
        data = {day: [] for day in p.DATES}
        for start, gaps in [(35., (.5, .5)), (39.9, (.1, .1)),
                            (40., (.1, .4)), (45., (.5, .5001))]:
            mark = SimpleNamespace(start=start, gaps=gaps, rec="sw119a00",
                                   line=2 + len(data["14_119a"]))
            data["14_119a"].append((mark, mark, tag, tag, 0., False))
        with redirect_stdout(StringIO()):
            cases = p.collect(data, False)
        self.assertEqual([c.row for c in cases], [2, 4])
        self.assertEqual([c.flag for c in cases], [1, 0])
        self.assertEqual(cases[1].scores[2], 0.)

    def test_adjacent_dates_share_one_vote(self):
        a, b, c, d = p.DATES.values()
        rows = [SimpleNamespace(date=day) for day in (a, a, b, c, d, d)]
        np.testing.assert_allclose(p.weights(rows), [1/6, 1/6, 1/3, 1/6, 1/12, 1/12])
