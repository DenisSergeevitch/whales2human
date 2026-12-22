"""Synthetic and exhaustive checks of rhythm_exchange.py."""
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rhythm_exchange as ex


class TestExchange(unittest.TestCase):
    def test_strict_and_ties(self):
        a, b = (.2,.4,.7), (.3,.6,.8)
        self.assertEqual(ex.exchange(a,b,b,a), (1,1,1))
        self.assertEqual(ex.exchange(a,b,b,b), (1,0,0))
        self.assertEqual(ex.exchange(a,b,a,b), (0,0,0))
        self.assertEqual(ex.exchange(a,a,b,b), (0,0,0))

    def test_reversal(self):
        shapes = [(.15,.55,.78), (.1,.6,.75), (.2,.35,.87)]
        for d,p,a,b in product(shapes, repeat=4):
            scores = ex.assignment(dict(D=d,A=a), dict(P=p,B=b))
            self.assertEqual(scores[3], ex.exchange(b,a,p,d)[2])

    def test_unequal_date_denominators(self):
        def group(day, hits):
            return dict(day=day, n=len(hits), offsets=[[0,0,h,0] for h in hits])
        gs = [group('a',[2,1]), group('a',[0,0,2]), group('b',[1,0])]
        expected = sum(2*(x+y)+5*z >= 9 for x,y,z in product([2,1],[0,0,2],[1,0]))
        rank = ex.exact(gs)
        self.assertEqual((rank['hits'],rank['total']), (expected,12))


if __name__ == '__main__':
    unittest.main()
