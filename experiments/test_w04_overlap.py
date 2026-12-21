"""Synthetic checks for the frozen W04 overlap audit."""
import io
from contextlib import redirect_stdout
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w04_overlap as w


def coda(row, times, rec="rec", role="1", date="day", tag="tag"):
    times = tuple(times)
    gaps = tuple(b - a for a, b in zip(times, times[1:]))
    return w.Coda(row=row, date=date, tag=tag, rec=rec, role=role,
                  nclicks=len(times), gaps=gaps, times=times)


class Checks(unittest.TestCase):
    def test_opening_gates(self):
        self.assertIs(w.opening((.30, .30, .09, .05)), True)
        self.assertIs(w.opening((.30, .30, .15, .05)), False)
        self.assertIsNone(w.opening((.30, .30, .160, .05)))
        self.assertIsNone(w.opening((.20, .30, .10, .05)))

    def test_overlap_is_strict_and_uses_intervals(self):
        a = coda(1, (0, 1))
        touching = coda(2, (1, 2))
        overlapping = coda(3, (.5, 1.5))
        self.assertEqual(w.overlap_rows([a, touching]), set())
        self.assertEqual(w.overlap_rows([a, overlapping]), {1, 3})

    def test_rejoin_uses_unique_times_and_roles(self):
        first = coda(1, (0, .1, .2), role="1")
        other = coda(2, (.5, .6), role="2")
        later = coda(3, (1.0, 1.1), role="1")
        any_voice = w.joined_counts([first, other, later], same_role=False)
        same_role = w.joined_counts([first, other, later], same_role=True)
        self.assertEqual(any_voice[1], 7)
        self.assertEqual(same_role[1], 3)

    def test_matching_uses_opening_gaps_and_peer_outcomes(self):
        sharp = coda(1, (0, .30, .60, .69, .75, .80, .85), role="1")
        peers = [
            coda(2, (0, .31, .60, .75, .80, .85, .90), role="1"),
            coda(3, (0, .32, .60, .75, .80, .85), role="1"),
            coda(4, (0, .29, .60, .75, .80, .85, .90), role="1"),
            coda(5, (0, .40, .80, .95, 1.0, 1.05, 1.10), role="1"),
        ]
        cases, mild = w.match({"day": [sharp, *peers]})
        self.assertEqual(len(cases), 1)
        self.assertEqual([p.row for p in cases[0].peers], [2, 4, 3])
        self.assertEqual(float(cases[0].expected), 2 / 3)
        self.assertEqual(len(mild), 4)

    def test_duplicate_view_screen(self):
        first = coda(1, (0, .3, .6, .7), tag="a")
        duplicate = coda(2, (0, .3, .6, .7), tag="b")
        different = coda(3, (0, .31, .62, .72), tag="b")
        self.assertTrue(w.duplicate_view(first, [first]))
        self.assertTrue(w.duplicate_view(duplicate, [first]))
        self.assertFalse(w.duplicate_view(different, [first]))

    def test_duplicate_view_is_an_overlap_partner(self):
        copy = coda(1, (0, .3, .6, .8, .85), rec="a", tag="a")
        duplicate = coda(2, (10.2, 10.5, 10.7, 10.9, 10.95), rec="b", tag="b")
        target = coda(3, (10, 10.301, 10.601, 10.701, 10.751), rec="b", tag="b")
        loaded = ({}, [copy, target], {}, [copy, duplicate, target])
        with patch.object(w, "load", return_value=loaded), patch.object(
                w, "overlap_rows", wraps=w.overlap_rows) as overlap, redirect_stdout(io.StringIO()):
            w.run_source("s01", Path("unused"))
        self.assertEqual(
            [{row.row for row in call.args[0]} for call in overlap.call_args_list],
            [{1, 2, 3}, {1, 3}])
        self.assertIn(3, w.overlap_rows([copy, duplicate, target]))


if __name__ == "__main__":
    unittest.main()
