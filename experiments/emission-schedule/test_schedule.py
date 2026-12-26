"""No field observations. Schedule ran before scoring. Diagnostic came afterward."""
import unittest
from fractions import Fraction as F
from itertools import product
from math import ceil, floor
from random import Random

from model import Budget, Mark, Problem, RAYS, TICK, graph, independent_pairs, potentials, root_up
from obstruction import obstruction


def toy(times, cap, budget=Budget()):
    return Problem([Mark(tuple(map(F, row)), (cap, cap)) for row in times], budget)


IDEAL = Budget(U=0, V=0, mu=F(0), drift=F(0))


class Schedule(unittest.TestCase):
    def test_reflection(self):
        # Source and both stationary tags are 3 m deep, 4.5 m horizontal range.
        # Direct 4.5 m, image 7.5 m. Emit at 0 and 20 ms.
        p = toy([(x, x) for x in (3, 5, 23, 25)], 3000)
        labels = dict(enumerate([0, 3, 0, 3]))
        rank = dict(enumerate([0, 0, 1, 1]))
        n, edges = graph(p, labels, rank, 20*TICK)
        v = [TICK*x for time in (0, 0, 20, 20) for x in (-time, 3, 5, 3, 5)]
        self.assertTrue(all(v[j]-v[i] <= c for i, j, c in edges))
        self.assertIsNotNone(potentials(n, edges))
        self.assertFalse(obstruction(p, range(4), 20*TICK)[0])
        self.assertTrue(obstruction(p, range(4), 20*TICK, copies=False)[0])
        self.assertFalse(p.pairs[0, 1].window(0, 0, 0, 20*TICK))

    def test_spacing_tie(self):
        p = toy([(0, 0), (10, 10)], 0, IDEAL)
        self.assertFalse(obstruction(p, range(2), 10*TICK)[0])
        self.assertTrue(obstruction(p, range(2), 10*TICK+1)[0])
        self.assertEqual(root_up(F(4)), 2)
        self.assertEqual(root_up(F(4)+F(1, 10**25)), 2+F(1, 10**9))

    def test_accumulation(self):
        # Each 9.2 ms gap can stretch to 10. All eight cannot do so together.
        p = toy([(F(46*i, 5),)*2 for i in range(9)], 2500)
        self.assertTrue(independent_pairs(p, range(9), [0]*9, 10*TICK))
        self.assertTrue(obstruction(p, range(9), 10*TICK, latent=False)[0])

    def test_four_lags(self):
        # With stationary bodies the four lags for one source form a rectangle.
        p = toy([(0, 0), (100, 102), (200, 204), (300, 308)], 10000, IDEAL)
        self.assertTrue(independent_pairs(p, range(4), [2, 0, 3, 1], 25*TICK))
        self.assertTrue(obstruction(p, range(4), 25*TICK)[0])
        self.assertFalse(obstruction(p, [0, 1, 2], 25*TICK)[0])

    def test_cycles(self):
        self.assertIsNone(potentials(3, [(0, 1, 2), (1, 2, 2), (2, 0, -5)]))
        self.assertIsNotNone(potentials(3, [(0, 1, 2), (1, 2, 2), (2, 0, -4)]))


class Diagnostic(unittest.TestCase):
    def test_latent_constraints(self):
        # Upper bounds can differ on a stationary receiver. Each path delay is constant.
        p = Problem([Mark((F(0), F(0)), (3000, 3000)),
                     Mark((F(100), F(217, 2)), (4000, 4000))], IDEAL)
        self.assertFalse(obstruction(p, range(2), 50*TICK, latent=False)[0])
        self.assertTrue(obstruction(p, range(2), 50*TICK, latent=True)[0])


    def test_moving(self):
        # Vertical motion. Solve the interception equations on both paths.
        rng = Random(19)
        for _ in range(200):
            us = rng.randint(-10, 10)
            tags = [(z, rng.randint(-10, 10), F(rng.randint(-1, 1), 10000), b)
                    for z, b in ((5000, -130000), (7000, -340000))]
            labels = {i: rng.randrange(4) for i in range(8)}
            events, exact = [], []
            for i in range(8):
                t = F(11*i)
                source = 24000+us*t
                exact.append(-t)
                times, caps = [], []
                for j, (z, v, drift, origin) in enumerate(tags):
                    direct = (source-z-v*t)/(1500+v)
                    echo = (source+z+v*t)/(1500-v)
                    delay = echo if RAYS[labels[i]][j] == 'R' else direct
                    error = F(rng.randint(-1, 1), 2)
                    stamp = (t+delay-origin-error)/(1+drift)
                    bias = origin+stamp*drift
                    exact.extend([direct-bias, echo-bias])
                    times.append(stamp)
                    caps.append(ceil(z+v*(t+delay)))
                events.append(Mark(tuple(times), tuple(caps)))
            rank = {i: i for i in range(8)}
            n, edges = graph(Problem(events), labels, rank, 11*TICK, copies=False)
            v = [floor(x*TICK) for x in exact]
            self.assertTrue(all(v[j]-v[i] <= c for i, j, c in edges))
            self.assertIsNotNone(potentials(n, edges))

    def test_exhaustive(self):
        # Compare branch pruning to every assignment and weak order on three nodes.
        rng = Random(12)
        g = 7*TICK
        seen = set()
        for k in range(45):
            t = [(F(rng.randrange(240), 10), F(rng.randrange(240), 10)) for _ in range(3)]
            if k % 3 == 0:
                t = [(F(x), F(x)) for x in (0, 8, 16)]
            p = toy(t, rng.randint(1000, 5000))
            latent, copies = bool(k % 2), bool(k % 4 < 2)
            excluded, _ = obstruction(p, range(3), g, latent, copies)
            found = False
            for states in product(range(4), repeat=3):
                for ranks in product(range(3), repeat=3):
                    if not copies and len(set(ranks)) != 3:
                        continue
                    rank, labels = dict(enumerate(ranks)), dict(enumerate(states))
                    try:
                        n, edges = graph(p, labels, rank, g, latent, copies)
                    except AssertionError:  # an incompatible order or pair of rays
                        continue
                    if potentials(n, edges) is not None:
                        found = True
                        break
                if found:
                    break
            seen.add(found)
            self.assertNotEqual(excluded, found)
        self.assertEqual(seen, {True, False})


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    unittest.main()

