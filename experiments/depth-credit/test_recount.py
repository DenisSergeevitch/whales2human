import unittest
from decimal import Decimal as D

from recount import certificate, witness


class Recount(unittest.TestCase):
    def test_zero_step_ratio_and_forbidden_win(self):
        rows = [
            (D(".5"), D(300), D(400), D(400), D(400)),
            (D(".5"), D(300), D(400), None, D(400)),
        ]
        self.assertEqual(certificate(rows, D("0.5")), (0, 0))
        self.assertTrue(all(x < 0 for x in certificate(rows, D("0.51"))))
        self.assertTrue(all(x > 0 for x in certificate(rows, D("0.49"))))

    def test_missing_successor_adverse_witness(self):
        rows = [
            (D(".5"), D(300), D(400), D(400), None),
            (D(".5"), D(300), D(300), D(300), D(300)),
        ]
        self.assertEqual(witness(rows, D(50)), (0, D(10000)))
