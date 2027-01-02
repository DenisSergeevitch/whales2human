"""Synthetic gates for H11 and H13. No field data."""

from dataclasses import replace
from math import log2
from pathlib import Path
import sys
import unittest

sys.path[:0] = [str(Path(__file__).resolve().parent)] + [str(Path(__file__).resolve().parents[1] / d) for d in ("anticipated-ending", "second-gap-surprise")]
import context as c


def call(i, ms, role=1, gaps=(90, 110), rec="sw106a001"):
    return c.s.Call(i, rec, role, ms * 1000, tuple(g * 1000 for g in gaps))


def cases(*seq):
    return c.select(seq, {v.row: len(v.gaps) for v in seq})


U, A, B = call(1, 0), call(2, 2000, 2, (110, 90, 200, 300)), call(3, 2800)


class Tests(unittest.TestCase):
    def test_inclusive_half_second(self):
        self.assertEqual(c.count(B), 0)
        self.assertEqual(c.count(replace(A, gaps=A.gaps + (1,))), 2)
        self.assertEqual(c.count(replace(A, gaps=A.gaps[:-1] + (300001,))), 1)

    def test_history_and_overlap(self):
        self.assertEqual(len(cases(U, A, B)[2]["H13"]), 1)
        for bad in (
            call(4, 2799, 3),
            call(4, 2700, 1, (1,)),
            call(4, 2800, 2),
            call(4, 2860, 2),
            call(4, 2000, 3),
        ):
            self.assertFalse(cases(U, A, B, bad)[2]["H13"])
        self.assertFalse(cases(U, A, replace(B, start=B.start - 1))[2]["H13"])

    def test_collision_and_echo(self):
        self.assertFalse(c.prefix(B, [B, call(5, 2892, 2)]))
        self.assertFalse(c.prefix(B, [B, call(5, 1800, 2)]))
        self.assertTrue(c.prefix(B, [B, call(5, 3001, 2)]))

    def test_segments(self):
        x = [replace(v, row=v.row + 10, rec="sw106a002") for v in (U, A, B)]
        _, _, trials, n = cases(*x, U, A, B)
        self.assertEqual(n["106a"]["prefix_A"], 2)
        self.assertEqual(n["106a"]["prefix_B"], 4)
        self.assertFalse(trials["H11"])
        self.assertEqual(len(trials["H13"]), 2)

    def test_complete_and_release(self):
        self.assertFalse(c.select([U, A, B], {1: 2, 2: 4, 3: 3})[2]["H13"])
        last = replace(B, start=30625 * c.s.SEC - 700000)
        self.assertFalse(c.prefix(last, [last]))
        self.assertTrue(c.prefix(replace(last, start=last.start - 1), []))

    def test_adjacent_same_shape(self):
        b1, b2, b3 = [call(k, 2000 * k, 1, (80 * k, 100 * k)) for k in (2, 3, 4)]
        self.assertEqual(c.shape(b1.gaps), "+")
        self.assertEqual(c.shape(b1.gaps[::-1]), "-")
        events, _, trials, _ = cases(U, b3, b2, call(5, 5000, 1, (80, 100, 100)), b1)
        self.assertEqual(len(events), 4)
        self.assertEqual([(t.event.b.row, t.other.b.row) for t in trials["H11"]], [(3, 2), (4, 3)])
        self.assertFalse(cases(U, b1, call(7, 5500, 1, (10,)), b2)[2]["H11"])

    def test_smoothing(self):
        e = c.Event(B, U, (1, 0))
        model = c.Cues([e], [])
        p, q = model.bits(e, ("106a",))
        self.assertAlmostEqual(p, -log2(1.5 / 2))
        self.assertAlmostEqual(q, -log2(4 / 5))
        self.assertEqual(
            model.bits(c.Event(B, call(7, 0, 1, (80, 200)), (1, 0)), ("106a",)), (p, p)
        )

    def test_role_wearer_and_ties(self):
        x = replace(B, rec="sw133a001")
        bank = [replace(B, row=i, rec="sw114b001", gaps=A.gaps) for i in range(10, 44)]
        bank += [replace(B, row=i, rec="sw119a001") for i in range(45, 77)]
        bank += [
            replace(A, row=77, rec="sw119a001"),
            replace(B, row=78, gaps=B.gaps + A.gaps[2:], rec="sw119a001"),
        ]
        model = c.Cues([], list(reversed(bank)) + [x])
        with self.assertRaises(ValueError):
            model.expected(x, ("114b", "119a"))
        self.assertEqual(model.expected(x, c.allowed(("114b", "119a"), x.tag)), (0, 2 / 33))

    def test_future_changes_only_target(self):
        bank = [replace(v, rec="sw119a001", row=10 + v.row) for v in (A, B)]

        def design(b):
            e, library, trials, _ = cases(U, A, b, *bank)
            return c.Cues(e, library).design(trials["H13"][0], ("119a",))

        x, y, m = design(B)
        xx, yy, mm = design(replace(B, gaps=B.gaps + A.gaps[2:]))
        self.assertEqual((x, m), (xx, mm))
        self.assertEqual((y, yy), (0, 2))

    def test_planted_and_null(self):
        class Model:
            def design(self, r, tags):
                return (1, r.other), 2 * r.other, {}

        rows = [c.Trial(c.Event(B, U, ()), v) for v in (-1, 1) * 20]
        base, (full, w) = c.fit(Model(), rows, ("106a",), True)
        self.assertGreater(w, 1.5)
        self.assertGreater(full((1, 1)), base((1,)))

        class Null:
            def design(self, r, tags):
                return (1, r.other), 1, {}

        self.assertEqual(c.fit(Null(), rows, ("106a",), False)[1][1], 0)

    def test_equal_date_weight(self):
        r = dict(tag="106a", base=1, full=0, y=0)
        result = c.comparison([r] * 10 + [dict(r, tag="119a", full=2)])
        self.assertEqual(result["gain"], -100)
        self.assertEqual(result["delete"], [-3, 1])


if __name__ == "__main__":
    unittest.main()
