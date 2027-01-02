"""Arrival arithmetic, grouping, matches and the HP6 cutoff."""
import csv
import sys
import tempfile
import unittest
from fractions import Fraction as F
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run
import review


class ShipClockTests(unittest.TestCase):
    def test_match_boundary_missing_and_ambiguity(self):
        self.assertEqual(run.match([10, 30, 50], [3, 37]), {0: 3, 1: 37})
        self.assertEqual(run.match([10, 20], [10, 15]), {})
        self.assertEqual(run.match([10], [10, 10]), {})

    def test_b_offset_and_bucket_order(self):
        rows = [dict(t_s=str(t), range_b_m="1500", son_b_s=s)
                for t, s in ((4300, "91|71"), (4320, ""))]
        self.assertEqual(run.align(rows, "b"), (2, {0: 4301, 1: 4321}))

    def test_residual_sign(self):
        row = dict(t_s="1", range_a_m="3000", range_b_m="1500", session="1", slot="1")
        p = run.points([(row, F("3.4"), F("2.1"))], 1500)[0][0]
        self.assertEqual((p.delay, p.z), (F("0.5"), F("0.3")))

    def test_select_before_and_after_an_empty_group(self):
        rows = [run.Point(i, F(i), F(1), F(0)) for i in (34, 12, 11, 1, 121)]
        self.assertEqual([r.slot for r in run.select(rows, True)], [1, 12, 34, 121])
        self.assertEqual([r.slot for r in run.select(rows, False)], [1])

    def test_known_rate_and_holds(self):
        def segment(t):
            return [run.Point(i, F(t+i), F(i), (t+i)*F(20, 1000000)) for i in range(1, 122)]
        models = run.fit(segment(0), segment(2000))
        for name in ("spread", "pooled"):
            self.assertEqual(models[name](9000), F("0.18"))
        self.assertEqual(models["spread hold"](9000), F(2056, 50000))
        self.assertEqual(models["pooled hold"](9000), F(2007, 50000))

    def test_cutoff(self):
        rows = [dict(t_s=str(5000 + 20*i), range_a_m="0", son_a_s=str(5000 + 20*i))
                for i in range(363)]
        _, train = run.align(rows[:242], "a")
        _, full = run.align(rows, "a")
        self.assertEqual(len(full), 363)
        self.assertEqual(train, {i: v for i, v in full.items() if i < 242})

    def test_text_hash_and_joint_matches(self):
        raw = run.CSV.read_bytes().replace(b"\r\n", b"\n")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "slots.csv"
            path.write_bytes(raw)
            pairs = run.read(path)
            path.write_bytes(raw.replace(b"\n", b"\r\n"))
            self.assertEqual(run.read(path), pairs)
            self.assertEqual(len(pairs), 267)
            path.write_bytes(raw.replace(b"HPC", b"HPD", 1))
            with self.assertRaisesRegex(ValueError, "pinned"):
                run.read(path)

    def test_coverage_guard(self):
        rows = [run.Point(i, F(i), F(i), F(i)) for i in range(1, 56)]
        with self.assertRaises(ValueError):
            run.errors([rows] * 3)


class ReviewTests(unittest.TestCase):
    def test_constant_window_includes_both_edges(self):
        self.assertEqual(review.constant_limits([F(0), F(1, 5)]), (2, run.LIMIT))
        hits, _ = review.constant_limits([F(0), F(1, 5) + F(1, 1000)])
        self.assertEqual(hits, 1)

    def test_line_limit_includes_a_single_shared_slope(self):
        # Only the line through the upper bounds of the endpoints hits all three.
        points = [run.Point(i, F(i), F(0), F(i) + z)
                  for i, z in enumerate((0, 2*run.LIMIT, 0))]
        self.assertEqual(review.line_limit(points), 3)
        points[1] = points[1]._replace(z=points[1].z + F(1, 1000))
        self.assertEqual(review.line_limit(points), 2)

    def test_drawn_groups_keep_their_multiplicity(self):
        first = [run.Point(i, F(i), F(i), F(i)) for i in range(1, 6)]
        last = [run.Point(12, F(12), F(12), F(12))]
        # 11 rows select two pooled representatives. Both are copies of slot 1.
        spread, pooled = review.anchors([first, last, first])
        self.assertEqual(spread, (1, 1))
        self.assertEqual(pooled, (1, 1))

    def test_all_group_medians(self):
        data = run.read(run.CSV)
        table = Path(__file__).with_name("group-medians.csv")
        with table.open(newline="", encoding="ascii") as f:
            rows = list(csv.reader(f))
        expected = [["speed_m_s", "group", "pairs", "spread_line_ms", "spread_hold_ms",
                     "pooled_line_ms", "pooled_hold_ms", "all_hold_ms", "zero_ms"]]
        for speed in (1500, 1450, 1550):
            sessions = run.points(data, speed)
            errors = run.errors(sessions)
            for g in run.groups(sessions[2]):
                ids = [i for i, p in enumerate(sessions[2]) if p.group == g]
                medians = [run.ms(median(e[i] for i in ids)) for e in errors.values()]
                expected.append([str(speed), str(g), str(len(ids)), *medians])
        self.assertEqual(rows, expected)


if __name__ == "__main__":
    unittest.main()
