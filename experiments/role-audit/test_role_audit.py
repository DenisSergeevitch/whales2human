"""Data-free tests, including deliberate corruptions of the public witnesses."""

import json
import random
import sys
import tempfile
import unittest
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
from graph import edges_of, load_graph, minimal
from panel import select
from replay import fresh, verify_result
from score import B, CUT, T, Call, copied, windows
from stream import Score, check_coverage, edits, face
from sensitivity import compare_priority, conflict, cover, verify_screen


HERE = Path(__file__).resolve().parent


class Certificates(unittest.TestCase):
    def setUp(self):
        self.g, self.p = load_graph()

    def test_exact_risks(self):
        result = check.check(self.g, self.p)
        self.assertEqual(result, json.loads((HERE / "expected.json").read_text())["risk"])
        risks = list(map(F, result["risk_by_cap"]))
        # A second reading of the three active lines, with no common solver.
        expected = [
            F(50 - k, 50) if k <= 25 else F(101 - 2 * k, 102) if k <= 37 else F(51 - k, 53)
            for k in range(52)
        ]
        self.assertEqual(risks, expected)
        self.assertEqual(result["risk32_min5_min0"]["equal_and_ten"], ["11/15", 80, 80])
        self.assertEqual(result["triage"], "89/91")

    def test_correlated_misses(self):
        r = F(2, 53)
        cap = F(check.tolerance({49: r, 50: F(1, 53), 51: F(0)})["49"])
        self.assertEqual(cap, F(13, 1020))
        self.assertEqual(cap + (1 - cap) * r, F(1, 20))
        self.assertGreater(F(2, 100) + F(98, 100) * r, F(1, 20))

    def test_attack_graph(self):
        self.g["edges"].append(self.g["edges"][-1])
        with self.assertRaisesRegex(ValueError, "minimal graph"):
            edges_of(self.g)

    def test_missing_failure(self):
        edge = next(b for b in self.p["blocks"] if len(b) == 2)
        events = set(edges_of(self.g)) - {tuple(edge)}
        with self.assertRaisesRegex(ValueError, "missing failure"):
            check.packing(self.p["blocks"], events)

    def test_repeated_block(self):
        self.p["blocks"].append(self.p["blocks"][0])
        with self.assertRaisesRegex(ValueError, "overlap"):
            check.check(self.g, self.p)

    def test_broken_lottery(self):
        self.p["design"] = [self.p["design"][0]] * 15
        with self.assertRaisesRegex(ValueError, "balanced upper"):
            check.check(self.g, self.p)

    def test_k4_lower(self):
        self.assertEqual(
            check.packing([[0, 1, 2, 3]], set(combinations(range(4), 2))), (F(5, 2), F(3))
        )

    def test_bad_weights(self):
        with self.assertRaisesRegex(ValueError, "probabilities"):
            check.exact_risk(1, [(F(1, 2), ())], [0], {(0,)}, 1)

    def test_supersets(self):
        self.assertEqual(minimal([(0,), (0, 1), (1, 2)]), ({0}, {(1, 2)}))
        with self.assertRaisesRegex(ValueError, "passing original"):
            minimal({()})

    def test_blind_panel(self):
        groups = dict(enumerate(self.g["group"]))
        next_id = len(groups)
        for c, num in enumerate(self.g["sizes"]):
            for _ in range(num - self.g["group"].count(c)):
                groups[next_id] = c
                next_id += 1
        for size in (51, 80):
            selection, core = select(
                groups, list(range(next_id)), self.p, size, random.Random(12)
            )
            self.assertEqual(len(set(selection)), size)
            self.assertTrue(core <= set(selection))
            self.assertTrue(all(core.intersection(e) for e in edges_of(self.g)))
            if size == 80:
                self.assertEqual(
                    [sum(groups[v] == c for v in selection) for c in range(4)], [20] * 4
                )


def call(idx, w, s):
    return Call(idx, w, (s, s + T // 5, s + T // 2))


class ReviewChecks(unittest.TestCase):
    def test_screen_applies_both_edits_first(self):
        rows = [call(0, True, 0), call(1, False, T), call(2, False, 2 * T)]
        self.assertTrue(conflict(rows, (1,)))  # Equality at one second.
        self.assertFalse(conflict(rows, (0, 1)))  # The old W has gone.
        self.assertTrue(conflict(rows, (1, 2)))
        self.assertTrue(conflict(rows[1:], (1, 2)))  # Two new W series.
        self.assertFalse(conflict([rows[0], call(1, False, T + 1)], (1,)))

    def test_long_overlap_and_unchanged_pairs(self):
        rows = [Call(0, True, (0, T, 2 * T)), call(1, True, T)]
        self.assertFalse(conflict(rows, ()))
        self.assertTrue(conflict(rows + [call(2, False, 2 * T - 1)], (1, 2)))
        self.assertFalse(conflict(rows + [call(2, False, 2 * T)], (1, 2)))

    def test_cover_against_all_graphs_on_five_vertices(self):
        edges = list(combinations(range(5), 2))
        panels = [set(p) for n in range(6) for p in combinations(range(5), n)]
        for mask in range(1 << len(edges)):
            graph = [e for i, e in enumerate(edges) if mask & (1 << i)]
            direct = next(len(p) for p in panels if all(not p.isdisjoint(e) for e in graph))
            self.assertEqual(cover(graph), direct)

    def test_screen_rejects_duplicate_pair(self):
        graph = json.loads((HERE / "screen.json").read_text())
        graph["pairs"][-1] = graph["pairs"][-2]
        with self.assertRaises(AssertionError):
            verify_screen(graph)

    def test_priority_requires_exact_sheet_rows(self):
        clips = {"a": [Call(0, True, (), 2), Call(1, False, (), 4)]}
        header = "clip,sheet_row,crosses_below\n"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "targets.csv"
            path.write_text(header + "a,2,1\na,3,0\n")
            with self.assertRaisesRegex(ValueError, "worksheet roster"):
                compare_priority(path, clips, {(0,)})
            path.write_text(header + "a,2,0\na,4,1\n")
            with self.assertRaisesRegex(ValueError, "targets differ"):
                compare_priority(path, clips, {(0,)})


class Scoring(unittest.TestCase):
    def setUp(self):
        self.c = call(0, False, T)
        self.w = call(1, True, 3 * T)
        self.u = 4 * T + T // 5

    def first(self, rows, flips=()):
        return next((r for r in windows(rows, flips) if r[0] == 1), None)

    def test_edit_generator_consumed_once(self):
        self.assertEqual(list(edits(i for i in (2, 1))), [(), (1,), (2,), (1, 2)])
        self.assertEqual(sum(1 for _ in edits(iter(range(399)))), 79801)

    def test_issue_boundary(self):
        self.assertIsNone(self.first([self.c, self.w, call(2, False, self.u)]))
        self.assertEqual(self.first([self.c, self.w, call(2, False, self.u + 1)])[1], self.u)

    def test_no_lookahead_and_deadline(self):
        answers = [
            self.first([self.c, self.w, call(2, True, self.u + 3 * T + dt)])
            for dt in (-1, 0, 1)
        ]
        self.assertEqual(len({x[:3] for x in answers}), 1)
        self.assertEqual([x[3:] for x in answers], [(1, False), (1, True), (0, True)])

    def test_intervening_c(self):
        self.assertEqual(
            self.first([self.c, self.w, call(2, False, self.u + 1), call(3, True, 6 * T)])[3], 1
        )

    def test_near_tie(self):
        self.assertIsNotNone(self.first([call(0, False, 3 * T - T // 100), self.w]))
        self.assertIsNone(self.first([self.c, call(2, False, 3 * T - T // 100 + 1), self.w]))

    def test_duplicate_prefix(self):
        other = call(2, False, self.w.start + T // 20)
        self.assertTrue(copied(self.w, other, self.w.start + T))
        self.assertIsNone(self.first([self.c, self.w, other]))

    def test_latest_opener(self):
        self.assertIsNone(self.first([self.c, self.w, call(2, True, self.w.start + T)]))

    def test_unscored_clip_can_appear(self):
        rows = [call(0, True, T), self.w, call(2, True, 7 * T)]
        self.assertFalse(list(windows(rows)))
        self.assertEqual(self.first(rows, (0,))[3], 1)

    def test_zero_covered_day_guard(self):
        names = ["sw140a", "sw140b", "sw143a"]
        with self.assertRaisesRegex(ValueError, "empty-day"):
            check_coverage(names, dict.fromkeys(names, True))

    def test_empty_day_is_not_an_exact_tie(self):
        clips = {"sw140a": [self.c, self.w], "sw143a": [call(2, True, 6 * T)]}
        tie = Score(1, 0, CUT)
        states = {
            (rec, e): (tie, tie)
            for rec, rows in clips.items()
            for e in edits(r.index for r in rows)
        }
        states["sw140a", (0,)] = (Score(), tie)
        states["sw140a", (0, 1)] = (tie, Score())
        _, (listed, file, both) = face(clips, states)
        self.assertEqual(listed, {(0,), (0, 2)})
        self.assertEqual(file, {(0, 1)})
        self.assertEqual(both, listed | file)
        self.assertNotIn((), both)

    def test_empty_clip_can_leave_a_covered_day(self):
        clips = {"sw140a": [self.c], "sw140b": [self.w], "sw143a": [call(2, True, T)]}
        tie = Score(1, 0, CUT)
        states = {
            (rec, e): (tie, tie)
            for rec, rows in clips.items()
            for e in edits(r.index for r in rows)
        }
        states["sw140a", (0,)] = (Score(), tie)
        states["sw140b", (1,)] = (Score(), tie)
        self.assertEqual(face(clips, states)[1], [{(0, 1)}, set(), {(0, 1)}])

    def test_pair_not_sum_of_single_edits(self):
        rec = "sw140a"
        clips = {rec: [self.c, self.w], "sw143a": [call(2, True, 6 * T)]}
        ok = Score(1, 0, CUT)
        lose = Score(1, 0, CUT - 1)
        states = {(rec, e): (lose if len(e) == 2 else ok, ok) for e in edits(range(2))}
        states.update({("sw143a", e): (ok, ok) for e in edits([2])})
        _, (listed, file, both) = face(clips, states)
        self.assertEqual(listed, {(0, 1)})
        self.assertFalse(file)
        self.assertEqual(both, listed)
        self.assertEqual(CUT * 200, B * B)

    def test_drift_in_nested_result(self):
        with self.assertRaisesRegex(ValueError, "mismatch"):
            verify_result({"risk": {"n": 49}}, {"risk": {"n": 48}, "insertions": {}}, False)

    def test_never_overwrite_or_write_in_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp)
            for path in [HERE / "new-results", data, data / "results"]:
                with self.assertRaisesRegex(ValueError, "fresh output"):
                    fresh(path, data)


if __name__ == "__main__":
    unittest.main()
