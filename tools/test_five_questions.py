"""Checks of five_questions.py on answers worked out by hand. python3 -I tools/test_five_questions.py"""

import contextlib
import csv
import io
import math
import pathlib
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import five_questions as q


class Worlds(unittest.TestCase):
    def test_shares_against_exact_binomial(self):
        r = q.try_rule(q.beats_silence, {"real": q.warnings(.4)}, n=20000)["real"]
        exact = sum(math.comb(11, k) * .4 ** k * .6 ** (11 - k) for k in range(6, 12))
        self.assertAlmostEqual(r[0], exact, delta=.012)
        self.assertTrue(r[1] <= r[0] <= r[2])

    def test_no_verdict_is_not_a_pass(self):
        r = q.try_rule(lambda s: None, {"perfect": lambda rng: 0}, n=50)
        self.assertEqual((r["perfect"][0], r["perfect"][3]), (0, 1))
        self.assertTrue(q.remarks(r)[0].startswith("1"))

    def test_rule_must_answer(self):
        with self.assertRaises(ValueError):
            q.try_rule(lambda s: .3, {"real": lambda rng: 0}, n=5)

    def test_numpy_like_answer_counts(self):
        class Bool:  # like numpy.bool_: equal to True or False, but another object
            def __init__(self, v): self.v = v
            def __eq__(self, other): return self.v == other
            def __bool__(self): return self.v
        for v in (True, False):
            r = q.try_rule(lambda s: Bool(v), {"perfect": lambda rng: 0}, n=50)["perfect"]
            self.assertEqual((r[0], r[3]), (float(v), 0))
        try:
            import numpy as np
        except ImportError:
            return
        self.assertEqual(q.try_rule(lambda s: np.mean([1, 1]) > .5, {"perfect": lambda rng: 0}, n=50)["perfect"][0], 1)

    def test_good_rule_gets_no_remark(self):
        r = q.try_rule(lambda s: s, {"perfect": lambda g: True, "nothing": lambda g: g.random() < .05, "real": lambda g: g.random() < .9})
        self.assertEqual(q.remarks(r), ["no remark on questions 1 to 3"])

    def test_same_seed_same_answer(self):
        w = {"real": q.warnings(.4)}
        self.assertEqual(q.try_rule(q.beats_silence, w), q.try_rule(q.beats_silence, w))

    def test_perfect_forward_never_passes(self):
        self.assertEqual(q.try_rule(q.forward_wins, {"p": q.perfect_forward}, n=200)["p"][0], 0)


class Constant(unittest.TestCase):
    def test_by_hand(self):
        # a: 1, 1. b: 0. Constant for a is 0, for b is 1: every case is wrong by 1
        r = q.constant([("a", 1, .5), ("a", 1, .5), ("b", 0, .5)])
        self.assertEqual(r["constant"], (1, 1))
        self.assertEqual(r["baseline"], (.25, .25))

    def test_own_group_is_not_used(self):
        one = q.constant([("a", 1, None), ("b", 0, None), ("b", 1, None)])["constant"][1]
        self.assertAlmostEqual(one, (.25 + .5) / 2)  # a gets 1/2, b gets 1

    def test_real_case_4001(self):
        rows = [(y, int(i < k), None) for y, (k, n) in q.YES.items() for i in range(n)]
        self.assertAlmostEqual(q.constant(rows)["constant"][0], .048916, places=6)

    def test_refuses(self):
        for rows, kind in (([("a", 1, .5)], "square"), ([("a", 2, .5), ("b", 1, .5)], "log"), ([("a", 1, .5), ("b", 1, None)], "square")):
            with self.assertRaises(ValueError):
                q.constant(rows, kind)


    def test_refuses_nan_and_infinity(self):
        for bad in (math.nan, math.inf):
            for rows in ([("a", 0, bad), ("b", 1, 0.)], [("a", bad, .5), ("b", 1, .5)]):
                with self.assertRaises(ValueError):
                    q.constant(rows)
        with self.assertRaises(ValueError):  # finite numbers whose loss is not
            q.constant([("a", 0, 1e200), ("b", 1, -1e200)])


class Carried(unittest.TestCase):
    def test_refuses_nan_and_infinity(self):
        for bad in (math.nan, math.inf):
            with self.assertRaises(ValueError):
                q.carried([("a", bad), ("b", 1)])

    def test_by_hand(self):
        r = q.carried([("a", 1), ("a", 1), ("a", 1), ("b", -2)])
        self.assertEqual((r["cases"], r["groups"]), (.25, -.5))
        self.assertEqual(r["without"]["a"], (-2, -2))
        self.assertEqual(sorted(r["flips"]), ["a", "b"])

    def test_refuses_means_that_overflow(self):
        for rows in ([("a", 1e308), ("a", 1e308), ("b", 1)], [("a", 1e308), ("b", 1e308), ("c", -1e308), ("d", -1e308)]):
            try:
                r = q.carried(rows)
            except ValueError:
                continue
            self.assertTrue(all(math.isfinite(x) for v in (r["without"].values()) for x in v))
        with self.assertRaises(ValueError):
            q.carried([("a", 1e308), ("a", 1e308), ("b", 1)])

    def test_ties(self):
        self.assertEqual(q.carried([("a", 0), ("b", 0)])["flips"], [])
        r = q.carried([("a", .1), ("a", .2), ("b", -.1), ("b", -.2), ("c", 0)])  # a tie that sum() misses
        self.assertEqual((r["cases"], r["groups"], sorted(r["flips"])), (0, 0, ["a", "b"]))
        self.assertEqual(q.carried([("a", 1), ("b", 0)])["flips"], ["a"])  # a gain that becomes a tie

    def test_tiny_gains_keep_their_sign(self):
        self.assertEqual(q.carried([(g, 1e-200) for g in "abc"])["flips"], [])  # a product of two would be 0

    def test_steady_gain(self):
        self.assertEqual(q.carried([(g, 1) for g in "abc"])["flips"], [])


class Shell(unittest.TestCase):
    def run_it(self, *args):
        return subprocess.run([sys.executable, "-I", str(HERE / "five_questions.py"), *args], capture_output=True, text=True)

    def test_rows_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "t.csv"
            p.write_text("group,outcome,baseline,cue\na,1,.6,.9\na,0,.4,.1\nb,1,.6,.9\nb,0,.4,.1\n")
            r = self.run_it("rows", str(p))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("The baseline beats one constant number.", r.stdout)
            self.assertIn("No single group decides the sign.", r.stdout)
            self.assertEqual(self.run_it("rows", str(p), "--log").returncode, 0)
            p.write_text("group,outcome,baseline\na,0,nan\nb,1,0\n")
            r = self.run_it("rows", str(p))
            self.assertNotEqual(r.returncode, 0)
            self.assertNotIn("beats", r.stdout)
            self.assertIn("finite", r.stderr)
            p.write_text("group,outcome\na,1\n")
            self.assertIn("baseline", self.run_it("rows", str(p)).stderr)

    def test_rows_refuses_a_bad_cue_before_any_verdict(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "t.csv"
            for up, down, args in (("inf", "-inf", ["--log"]), ("inf", "-inf", []), ("nan", ".5", ["--log"]), ("5", "-3", ["--log"])):
                p.write_text(f"group,outcome,baseline,cue\na,1,.5,{up}\nb,0,.5,{down}\n")
                r = self.run_it("rows", str(p), *args)
                self.assertNotEqual(r.returncode, 0)
                self.assertEqual(r.stdout, "")
                self.assertIn("cue", r.stderr)
            p.write_text("group,outcome,baseline\na,1,5\nb,0,.5\n")
            self.assertIn("baseline", self.run_it("rows", str(p), "--log").stderr)

    def test_rows_reports_a_tie(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "t.csv"
            p.write_text("group,outcome,baseline,cue\na,1,.5,.5\nb,0,.5,.5\n")
            for args in ([], ["--log"]):
                r = self.run_it("rows", str(p), *args)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertIn("A tie with both weightings", r.stdout)
                self.assertIn("No single group decides the sign.", r.stdout)
                self.assertNotIn("disagree", r.stdout)
                self.assertNotIn("sign turns", r.stdout)

    def test_page_shows_what_the_program_prints(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            q.cases()
        page = (HERE / "five-questions.md").read_text(encoding="utf-8")
        for number in ("24.7%", "0.048916", "0.050955"):
            self.assertIn(number, out.getvalue())
            self.assertIn(number, page)

    def test_table_counts_on_the_page(self):
        with open(HERE / "five-questions-cases.csv", newline="") as f:
            rows = list(csv.DictReader(f))
        page = (HERE / "five-questions.md").read_text(encoding="utf-8")
        self.assertEqual(len({r["pull_request"] for r in rows}), 193)
        same = [r["reader_1"] for r in rows if r["reader_1"] == r["reader_2"]]
        self.assertIn(f"{len(same)} of 193", page)
        self.assertIn(f"{sum(c != '0' for c in same)} of 193", page)
        for c in "12345":
            a, b = (sum(r[k] == c for r in rows) for k in ("reader_1", "reader_2"))
            self.assertIn(f"| {same.count(c)} ({a}, {b}) |", page)


if __name__ == "__main__":
    unittest.main()
