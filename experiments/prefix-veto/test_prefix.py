"""Synthetic decimal clocks. Run with python -I test_prefix.py."""
from decimal import Decimal as D
from math import floor
from pathlib import Path
import runpy
from typing import NamedTuple
import unittest

prefix = runpy.run_path(str(Path(__file__).with_name('run.py')))['prefix']


class Mark(NamedTuple):
    line: int
    role: str
    end: D
    gaps: tuple = (D('.1'),)*4

    @property
    def start(self):
        return self.end-sum(self.gaps)


class PrefixTests(unittest.TestCase):
    def check_edge(self, reverse, lag, accepted, ambiguous=False):
        offset = D('-2000.202')
        a_end = D('100.09') if reverse else D('2100.292')
        b_end = D('2100.292') if reverse else D('100.09')
        a, b = Mark(1, 'A', a_end), Mark(2, 'B', b_end)
        cutoff = D('2101.2') if reverse else D('101')
        rival = Mark(3, 'A', cutoff+D(lag))
        recipient = [b, rival]
        if ambiguous:
            recipient.append(Mark(4, '?', b_end+D('.5')))
        streams = (recipient, [a]) if reverse else ([a], recipient)
        logs = []
        result = prefix(*streams, offset, D('.5'), lambda x, y: x.gaps == y.gaps,
                        lambda m: floor(10*(m.end+1)), lambda *r: logs.append(r))
        edge = (b, a) if reverse else (a, b)
        self.assertEqual(result, [edge] if accepted else [])
        self.assertEqual(logs, [(*edge, rival, D(lag))] if accepted else [])

    def test_later_veto(self):
        for reverse in (False, True):
            self.check_edge(reverse, '.00001', True)

    def test_timely_veto_outside_clock_gate(self):
        for reverse in (False, True):
            self.check_edge(reverse, '-.01', False)

    def test_equality(self):
        for reverse in (False, True):
            self.check_edge(reverse, '0', False)

    def test_ambiguous_at_half_second(self):
        self.check_edge(False, '5', False, ambiguous=True)


if __name__ == '__main__':
    unittest.main()
