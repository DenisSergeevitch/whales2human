"""Synthetic checks for paired_transfer.py. Run directly with python -I."""
from pathlib import Path
import runpy
import unittest

import numpy as np

p = runpy.run_path(str(Path(__file__).with_name('paired_transfer.py')))
D = p['D']


def mark(t, line=1, gaps=(1, 1, 1, 1)):
    return p['q']['swing']['Mark'](line, D(t), None, tuple(map(D, gaps)), 'A', '')


class Interruption(unittest.TestCase):
    def test_reference(self):
        choose = p['reference']
        pair = mark(0), mark(1)
        self.assertEqual(choose(mark(64), mark(5), [pair], 60), pair)
        self.assertIsNone(choose(mark(64.001), mark(5), [pair], 60))
        self.assertIsNone(choose(mark(64), mark(4.999), [pair], 60))
        self.assertIsNone(choose(mark(35), mark(5), [pair], 30))
        later = mark(0), mark(2, 3)
        pool = [pair, (mark(0), mark(2, 4)), later]
        self.assertEqual(choose(mark(10), mark(10), pool, 60), later)

    def test_clocks(self):
        ref = mark(2, gaps=(1, 4, 1, 1)), mark(3, gaps=(1, 5, 1, 1))
        pair = mark(10, gaps=(1, 3, 1, 1)), mark(11, gaps=(1, 2, 1, 1))
        streams = ([mark(9, 2), mark(10, 3)], [mark(8, 4)])
        for clock, elapsed, ratio, lines in [('A', 8, 3, [2]), ('B', 8, 2, [])]:
            x, now, prior, dt, counted, late, effective, bc, fp = p['timing'](pair, ref, streams, clock)
            self.assertEqual(counted, dict.fromkeys(lines, 1))
            self.assertEqual(dt, elapsed)
            self.assertAlmostEqual(now[1], np.log(ratio))
            self.assertAlmostEqual(prior[1], np.log(4 if clock == 'A' else 5))
            self.assertEqual(late, 0)
            self.assertEqual(effective, len(lines))
            expected = now[1]-.5**(len(lines)/5)*prior[1]
            np.testing.assert_allclose(x[1:3], [expected, -expected])

    def test_all_starts(self):
        ref = (mark(0), mark(0))
        pair = (mark(6), mark(6))
        Mark = p['q']['swing']['Mark']
        stream = [mark('3.999'), mark(4, 2), Mark(3, D(4), None, (), '?', 'other'),
                  Mark(4, D('5.999'), None, (D(1), D(1)), 'B', ''), mark(6, 5)]
        for weight in (.25, .5, .75):
            x, now, prior, _, lines, late, effective, bc, fp = p['timing'](pair, ref, ([], stream), retention=weight)
            self.assertEqual(lines, {2: 2, 3: 1, 4: 1})
            self.assertEqual(late, 2.999)
            self.assertEqual((bc, fp), (4, 4))
            self.assertAlmostEqual(effective, 1+1.999**2/(1+.999**2))
            np.testing.assert_allclose(x, now-weight**(bc/5)*prior)

    def test_decimal_cutoff(self):
        stream = [mark('4.1', 2, ('.1', '.1', '.1', '.1'))]
        for cutoff, expected in [('4.3', 2), ('4.3000000000001', 3), ('5', 5)]:
            x, c, r, _, counts, late, effective, bc, fp = p['timing']((None, mark(cutoff)), (None, mark(0)),
                                              ([], stream))
            self.assertEqual(counts, {2: expected})
            self.assertAlmostEqual(late, float(D('.1')*expected*(expected+1)/(D(cutoff)-4)))
            self.assertEqual(effective, expected)
            np.testing.assert_allclose(x, c-2**(-expected/5)*r)

    def test_concentration(self):
        count = p['effective_count']
        self.assertEqual(count([]), 0)
        self.assertEqual(count([4, 4, 4]), 1)
        self.assertEqual(count([4, 4, 6]), 2)
        self.assertEqual(count([4, 5, 6, 7]), 4)
        for times in ([0, 1, 4, 6], [6, 5, 2, 0], [12, 14, 20, 24]):
            self.assertAlmostEqual(count(times), 1+36/14)

    def test_coincident_rows(self):
        stream = [mark(4, i, ()) for i in range(3)]
        for start, expected in [(4, 0), (5, 1)]:
            x, c, r, _, counts, late, effective, bc, fp = p['timing'](
                (None, mark(start)), (None, mark(0)), ([], stream))
            self.assertEqual(sum(counts.values()), 3*expected)
            self.assertEqual((bc, fp), (3*expected, 3*expected))
            self.assertEqual(late, 0)
            self.assertEqual(effective, expected)
            np.testing.assert_allclose(x, c-.5**(3*expected/5)*r)

    def test_row_order_and_rotation(self):
        # [4,6,8], [4], [5,7] becomes [6,8,4], [5], [7,4].
        stream = [mark(5, 1, (2,)), mark(4, 3, ()), mark(4, 2, (2, 2))]
        result = p['timing']((None, mark(9)), (None, mark(0)), ([], stream))
        self.assertEqual(list(result[4].items()), [(2, 3), (3, 1), (1, 2)])
        self.assertEqual(result[-3:], (5, 6, 6))
        # [4,5,6], [10,11] becomes [5,6,10], [11,4].
        stream = [mark(10, 1, (1,)), mark(4, 2, (1, 1))]
        result = p['timing']((None, mark(12)), (None, mark(0)), ([], stream))
        self.assertEqual(result[-2], 5)
        self.assertAlmostEqual(result[-1], 3+25/17)
        np.testing.assert_allclose(result[0], result[1]-.5*result[2])

    def test_fixed_location(self):
        def placed(gaps):
            return p['timing']((None, mark(14)), (None, mark(0)), ([], [mark(5, 2, gaps)]))
        even = placed((2, 2, 2, 2))
        clustered = placed((1, 3, 3, 1))
        self.assertEqual(even[4:6], clustered[4:6])
        self.assertEqual(even[-1], 5)
        self.assertEqual(clustered[-1], 4.2)
        self.assertGreater(even[0][0], clustered[0][0])

    def test_separation(self):
        rows = np.array([0, 1, 2])
        result = p['subsets'](rows >= 2, np.array([1., 3., -1.]), ('clear', 'interrupted'))
        self.assertEqual(result, dict(clear_n=2, clear_gain=2., interrupted_n=1, interrupted_gain=-1.))

    def test_retention(self):
        c = np.array([1., -4, -3, 2, 0, 2, 0, -2, 1e-15])
        r = np.array([4., -1, 3, -1, 2, 0, 0, -2, 0])
        x = p['proportional'](c, r)
        np.testing.assert_equal(x, [-.6, -.6, -1, 1, -1, 1, 0, 0, 1])
        shared = p['overlap'](c, r)
        np.testing.assert_equal(c-shared, [0, -3, -3, 2, 0, 2, 0, 0, 1e-15])
        np.testing.assert_equal(r-shared, [3, 0, 3, -1, 2, 0, 0, 0, 0])
        np.testing.assert_equal((c-shared)-(r-shared), c-r)

    def test_stronger_ties(self):
        a = np.array
        controls = p['signed_controls'](a([[-1]]), a([[2]]), a([[-2, 1, 4]]),
                                        a([[2, -3, 1]]), a([1]), a([0]), a([0]), a([0]), a([0]), a([0]), a([0]))
        np.testing.assert_equal(controls['shared'], [[0, 0, -2]])
        np.testing.assert_equal(controls['discarded'], [[-4, 6, 0]])
        np.testing.assert_equal(controls['average'], [[0, 2, -5]])
        np.testing.assert_equal(controls['stronger'], [[4, 6, -8]])

    def test_signed_controls(self):
        a = np.array
        controls = p['signed_controls'](a([[-1]]), a([[2, 3]]), a([[1, 5]]),
                                        a([[3, 1]]), a([2]), a([1]), a([5]), a([7.5]), a([3]), a([4]), a([3.5]))
        np.testing.assert_equal(controls['fixed'], [[1, 1.5, -9, -13.5]])
        np.testing.assert_allclose(controls['proportional'], [[1, 1.5, -4/3, -2]])
        np.testing.assert_allclose(controls['count'], a([[-2, -3]])*.5**.8)
        np.testing.assert_equal(controls['uniform'], controls['fixed'])
        np.testing.assert_allclose(controls['mirror'],
                                   [[(c-.5**.5*r)*m for c,r in [(1,3),(5,1)] for m in (-2,-3)]])
        np.testing.assert_allclose(controls['time'],
                                   [[(c-2**(-2/5)*r)*m for c,r in [(1,3),(5,1)] for m in (-2,-3)]])
        np.testing.assert_equal(controls['calls'], controls['fixed'])
        for key, exponent in [('late', 1.5), ('cluster', 1.4), ('pooled', .6), ('false_boundary', .7)]:
            np.testing.assert_allclose(controls[key],
                                       [[(c-.5**exponent*r)*m for c,r in [(1,3),(5,1)] for m in (-2,-3)]])
        weight = 1-.5**.8
        np.testing.assert_allclose(controls['growing'],
                                   [[(c-weight*r)*m for c,r in [(1,3),(5,1)] for m in (-2,-3)]])
        np.testing.assert_equal(controls['introduced'], [[0, 0, -8, -12]])
        np.testing.assert_equal(controls['direction'], [[2, 3, -2, -3]])
        np.testing.assert_equal(controls['change'], [[4, 6, -8, -12]])
        np.testing.assert_equal(controls['size'], [[-4, -6, -8, -12]])
        np.testing.assert_equal(controls['rate'], [[2, 3, -4, -6]])
        np.testing.assert_equal(controls['pace'], [[-1, -1.5]])

    def test_direction(self):
        split = p['by_direction']
        gains = np.array([1., -5., 2., 3.])
        self.assertEqual(split(np.array([1e-15, 0., -1., 1.]), gains),
                         dict(positive_n=2, positive_gain=2., zero_n=1, zero_gain=-5.,
                              negative_n=1, negative_gain=2.))
        self.assertIsNone(split(abs(gains), gains)['negative_gain'])

    def test_windows(self):
        data = np.arange(101., dtype=float)
        data[100] = np.nan
        windows = p['windows']
        self.assertIsNone(windows(data, 98, 2))
        self.assertIsNone(windows(data, 100, 2))
        np.testing.assert_equal(windows(data, 99, 2).ravel(), np.arange(4.5, 100, 10))
        self.assertEqual(p['ctx']['tick'](mark('1.0999')), 60)
        self.assertEqual(p['ctx']['tick'](mark('1.1')), 61)

    def test_forecast(self):
        now = np.arange(5.)[None, :]
        np.testing.assert_allclose(p['projection'](now), [[5, 6, 7, 8, 9]])
        np.testing.assert_allclose(p['projection'](now, now*0), [[5.2, 6.6, 8.2, 10, 12]])
        travel = p['travel'](now, np.array([[3, 5, 5, 4, 7]]))
        np.testing.assert_equal(travel.reshape(4, 5)[:, [0, 4]], [[0,5],[1,2],[1,7],[-1,3]])

    def test_weighted_fit_and_score(self):
        dates = np.array([0, 1, 1, 2])
        y = np.repeat(np.array([[20.], [2.], [4.], [7.]]), 20, axis=1)
        z = np.array([[-1.], [1.], [1.], [2.]])
        pred, mean, bad = p['fit'](dates, z, y*0, y)
        self.assertFalse(bad.any())
        np.testing.assert_equal(mean[0], 5.)
        np.testing.assert_equal(pred[0, :15], 0.)
        self.assertAlmostEqual(pred[0, 15], -2.4)
        errors = p['mae'](pred, y)
        self.assertAlmostEqual(errors[0, 15], 22.4)
        self.assertAlmostEqual(p['balanced'](y, dates)[0], 10.)

    def test_two_dates_must_agree(self):
        dates = np.arange(3)
        z = np.ones((3,1))
        y = np.repeat(np.array([[8.], [-2.], [-4.]]), 20, axis=1)
        def predict(name):
            return p['fit'](dates, z, y*0, y, clip=False, method=name)[0][:, 0]
        np.testing.assert_allclose(predict('agree'), [-1.6, 0, 0])
        np.testing.assert_allclose(predict('original'), [-2.4, 1.6, 2.4])
        np.testing.assert_allclose(predict('half'), [-1.2, .8, 1.2])
        np.testing.assert_allclose(predict('larger'), [-3.2, 0, 0])
        z[1] = 0
        np.testing.assert_array_equal(predict('larger'), [0, 0, 0])

    def test_joint_rotation(self):
        x = np.arange(50).reshape(5, 10)
        tags = np.array(list('babba'))
        shifted, _ = p['roll'](x, tags)
        np.testing.assert_equal(shifted, x[[3, 4, 0, 2, 1]])
        rng = np.random.default_rng(3525)
        rotated, offsets = p['roll'](x, tags, np.random.default_rng(3525))
        for tag, idx in [('a', [1, 4]), ('b', [0, 2, 3])]:
            step = rng.integers(len(idx))
            self.assertEqual(offsets[tag], step)
            np.testing.assert_equal(rotated[idx], x[np.roll(idx, step)])
        self.assertEqual(p['fractions'](np.array([[.1,.3],[.2,.1]]), 0, .2), (1., 2/3))

    def test_control_indexing(self):
        scores = {k: np.arange(n) for k, n in [('x',200), ('m',200), ('pace',200), ('count',200), ('time',2000),
                                              ('size',2000), ('change',2000), ('rate',2000), ('sign',20)]}
        # Feature 7, motion 3, target 14 (all zero-based).
        self.assertEqual(p['select'](scores, 1474),
                         dict(x=154, m=74, pace=74, count=74, time=1474, size=1474, change=1474, rate=1474, sign=14))
        self.assertTrue({'time', 'count', 'calls', 'uniform', 'mirror', 'late', 'cluster', 'pooled', 'false_boundary', 'fixed', 'growing', 'proportional', 'direction', 'introduced', 'shared', 'discarded', 'average', 'stronger', 'change', 'size', 'rate', 'pace'} <= set(p['RIVALS']))

    def test_single_dates(self):
        model = np.zeros((4, 1))
        current = np.array([[-1.], [2.], [1e-10], [1.]])
        reference = np.array([[2.], [-1.], [1.], [-1.]])
        np.testing.assert_equal(p['single_wins'](np.array([0, 0, 1, 2]), model,
                                                 current, reference), [1])

    def test_signs_and_earlier(self):
        w = np.array([0, 3, -2, 1, 4])[:, None]*np.arange(5.)
        aw = np.array([-1, 2])[:, None]*np.arange(5.)
        rows = {0: ('078c', [1], w, aw, [1], [1], 1, 0, 0, 0., 0., 0., 0.)}
        signs = p['inputs'](rows)[4]
        np.testing.assert_equal(signs[:, 0], [1,1,1,1,1,1,1,1,1,1])
        earlier = p['inputs'](rows, True)[4]
        np.testing.assert_equal(earlier[:, 0], [-1,1,-1,1,1,-1,1,-1,-1,-1])
        dates = np.repeat(np.arange(3), 3)
        counts, ok = p['sign_support'](dates, np.tile([-1, 0, 1], 3))
        self.assertTrue(ok)
        self.assertEqual(counts[0], [1, 1, 1])

    def test_verdict(self):
        decide = p['verdict']
        self.assertEqual(decide(False, .05, 1, [.04], [.02], [.01], .05), 'candidate')
        self.assertEqual(decide(False, .05, 1, [.05-1e-11], [0], [1], .01), 'retire')
        self.assertEqual(decide(False, .05, 1, [0], [0], [0], .01), 'inconclusive')
        self.assertEqual(decide(True, .05, 1, [0], [0], [1], .01), 'insufficient')
        self.assertFalse(p['sign_support'](np.arange(3), np.array([-1,1,1]))[1])


if __name__ == '__main__':
    unittest.main()
