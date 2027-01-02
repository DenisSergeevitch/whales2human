"""Synthetic block clocks, grouping, hashes, matched references and scoring checks."""

import sys
import unittest
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace as Record

sys.path.insert(0, str(Path(__file__).resolve().parent))


import inputs
import outcome as k
import recordings as r

FS = r.FS
BASE = r.Block(
    "Atlantic", "2007-W18", "2007-05-01", "station", "archive/b.flac", 62, "m", 0, "1970-01-01T00:00:00Z", 2, 4
)


def header(seconds, gap=0):
    return Record(
        sectors=[Record(utc=1000 * i + (gap if i >= 100 else 0), t=i * FS, size=FS) for i in range(seconds)]
    )


class Sample(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(r.choose([]), [])

    def test_week(self):
        q = replace(BASE, week="2007-W19")
        self.assertEqual(r.choose([q, BASE]), [BASE, q])

    def test_two_oceans(self):
        q = replace(BASE, ocean="Pacific")
        self.assertEqual(r.choose([q, BASE]), [BASE, q])

    def test_pairs_first(self):
        q = replace(BASE, key="z", pairs=10)
        self.assertEqual(r.choose([q, BASE]), [q])

    def test_name(self):
        q = replace(BASE, key="z/a.flac")
        self.assertEqual(r.choose([q, BASE]), [q])

    def test_index(self):
        q = replace(BASE, index=1)
        self.assertEqual(r.choose([q, BASE]), [q])

    def test_block_before_index(self):
        q = replace(BASE, index=1, number=1)
        self.assertEqual(r.choose([q, BASE]), [BASE])

    def test_locks(self):
        self.assertEqual(len(r.PINS), 5)
        self.assertEqual(len(r.pins()), 112)
        self.assertEqual(len(inputs.inventory()), 119)

    def test_range_count(self):
        files = r.pins()
        self.assertEqual(sum(f.name.endswith(".part") for f in files.values()), 56)
        self.assertEqual(sum(f.stop - f.start for f in files.values() if f.name.endswith(".part")), 3331980672)

    def test_parts(self):
        for p in r.pins().values():
            self.assertTrue(0 <= p.lo < p.hi < p.size)
            self.assertGreater(p.generation, 0)
            self.assertEqual(len(p.digest), 64)


class Clock(unittest.TestCase):
    def test_minimum(self):
        self.assertEqual(list(r.spans(header(89))), [])
        self.assertEqual(len(list(r.spans(header(90)))), 1)

    def test_full(self):
        self.assertEqual([(x.start, x.stop) for x in r.spans(header(689))], [(0, 300 * FS), (300 * FS, 600 * FS)])

    def test_split(self):
        q, cuts = r.locate(header(120, 1), BASE)
        self.assertEqual(q.stop, 120 * FS)
        self.assertEqual(cuts, ((0, 100 * FS), (100 * FS, 120 * FS)))

    def test_tolerance(self):
        self.assertEqual(len(list(r.pieces(header(132, 2000), 2_000_000))), 1)
        self.assertEqual(len(list(r.pieces(header(132, 2001), 2_000_000))), 2)

    def test_cut_twice(self):
        q, cuts = r.locate(header(395, -1), BASE)
        self.assertEqual(cuts, ((0, 100 * FS), (100 * FS, 300 * FS)))
        self.assertEqual(q.stop, 300 * FS)

    def test_wrong_utc(self):
        with self.assertRaises(ValueError):
            r.locate(header(100), replace(BASE, utc="1970-01-01T01:00:00Z"))

    def test_subsequent_utc(self):
        lst = list(r.spans(header(390, 1)))
        self.assertEqual(lst[1].stamp, "1970-01-01T00:05:00Z")
        self.assertEqual(lst[1].stop, 390 * FS)

    def test_on_frame(self):
        q = Record(points=[(5, 100), (15, 300), (25, 500), (35, 700)])
        self.assertEqual(r.bounds(q, r.Section(15, 35, "x")), (1, 3))

    def test_cross_frame(self):
        q = Record(points=[(5, 100), (15, 300), (25, 500), (35, 700)])
        self.assertEqual(r.bounds(q, r.Section(14, 26, "x")), (0, 3))

    def test_missing_frame(self):
        with self.assertRaises(AssertionError):
            r.bounds(Record(points=[(15, 300), (25, 500), (35, 700)]), r.Section(14, 26, "x"))


class Transfer(unittest.TestCase):
    def setUp(self):
        field = k.d.Field("transfer", "Atlantic", "site", "a", "2001-W01", 0, 2000, 11 * FS, ())
        self.first = k.Claim(field, (2 * FS, 3 * FS, 4 * FS, 5 * FS), "short", Record(delay=4000), None, None)
        self.hit = k.Arrival(0, -11, 0, 1.0, 0.76, 0.35)

    def test_same_week_label_different_ocean(self):
        x = self.first
        q = replace(x, field=replace(x.field, ocean="Pacific", section=1, file="b"))
        a = k.Result(x, {0: self.hit}, None, None, None)
        b = k.Result(q, {}, None, None, None)
        self.assertEqual(k.rates([a, b, b], 300, True), [0.5, 0, 0])
        self.assertEqual(k.exchange([x, q]), {})

    def test_rates_by_deployment(self):
        a = k.Result(self.first, {0: self.hit}, None, None, None)
        b = k.Result(self.first, {}, None, None, None)
        self.assertEqual(k.rates([a, b, b], 300, "station"), [1 / 3, 0, 0])

    def test_missing(self):
        self.assertEqual(k.rates([], 300, True), [])

    def test_signed(self):
        self.assertFalse(replace(self.hit, similarity=-1).ok)
        self.assertFalse(self.hit.other)
        self.assertTrue(self.hit.ok)

    def test_swap(self):
        a = self.first
        b = replace(a, field=replace(a.field, file="b", section=1, week="2001-W02"))
        self.assertEqual(k.exchange([a, b])[a.key].key, b.key)


if __name__ == "__main__":
    unittest.main()
