"""Focused adversarial checks. Pass the external CSV and Lean bin directory."""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import replay
import numpy as np

import decisions
import enclose
import oracle
import proof
from study import Cases, FULL, HERE, HUGE, Scores, agree, calculate, operators, predict


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = Cases(CSV)
        cls.panels, cls.fail = calculate(cls.d)

    def test_version(self):
        with TemporaryDirectory() as folder:
            p = Path(folder)/"wrong.csv"
            p.write_text("wrong version\n")
            with self.assertRaisesRegex(ValueError, "Wrong version"):
                Cases(p)

    def test_support(self):
        self.assertEqual(len(self.fail), 4)
        self.assertEqual(sum(map(len, self.fail.values())), 6)
        self.assertEqual(self.fail["2014-04-29"][HUGE], [17, 9])
        self.assertNotIn(HUGE, self.panels["retained_both"])
        self.assertIn(HUGE, self.panels["retained_eval"])

    def test_group_isolation(self):
        d = self.d
        held = d.date == "2015-03-31"
        forbidden = held | (d.date == "2015-04-01") | (d.date == HUGE)
        pool = np.ones(45, bool)
        op, _ = operators(d, pool, HUGE, True)
        self.assertFalse(op[:, held][:, :, forbidden].any())
        alternative = d.ref.copy()
        alternative[forbidden] = 1-alternative[forbidden]
        agree(predict(op, d.ref[None])[:, :, held], predict(op, alternative[None])[:, :, held],
              "Linked leakage", 0)
        # A removed feature cannot move training centering or standardization.
        altered = [np.where((d.date == HUGE)[:, None], 1e6, x) for x in d.x]
        with patch.object(d, "x", altered):
            after, _ = operators(d, pool, HUGE, True)
        agree(op, after, "Scaling leakage", 0)
        ordinary, _ = operators(d, pool, FULL, False)
        self.assertGreater(abs(ordinary[:, held][:, :, d.date == HUGE]).max(), .001)

    def test_paired_counterexample(self):
        w = self.d.worlds["40"]
        p = self.panels
        self.assertGreater(p["refit_eval"][enclose.MARCH].gain[w][0], .20)
        self.assertLess(p["refit_both"][enclose.MARCH].gain[w][0], -.039)
        self.assertEqual((p["refit_both"][HUGE].gain[w] < 0).sum(), 16)
        self.assertEqual((p["refit_both"][enclose.MARCH].gain[w] < 0).sum(), 24)

    def test_one_world(self):
        d = self.d
        for name in ("refit_both", "linked_both"):
            panel = self.panels[name]
            for r in (0., .02):
                passed = np.min([s.margin(r) for s in panel.values()], axis=0) > 1e-10
                good = passed[d.worlds["40"]]
                need = decisions.decisive(d, good)
                self.assertEqual(need, {"required": [1211, 3147, 3391], "sets": 4})
                self.assertEqual(np.flatnonzero(good).tolist(), [8, 12, 24, 28])
                self.assertFalse(passed[d.worlds["41"]].any())
                self.assertTrue(all(s.margin(r)[d.worlds["40"]].max() > 0 for s in panel.values()))
                self.assertFalse(all(s.margin(r)[d.worlds["40"]].min() > 0 for s in panel.values()))

    def test_reviews_and_errors(self):
        d = self.d
        bad = d.worlds["40"]
        self.assertEqual(decisions.protect(d, bad)["0"]["sets"], 0)
        first = np.flatnonzero(d.eight)[0]
        differs = d.y[:, first] != d.ref[first]
        answer = decisions.protect(d, differs)
        self.assertEqual(answer["0"]["example"], [d.ids[first]])
        self.assertEqual(answer["1"]["sets"], 0)

    def test_nonpositive_slope(self):
        s = Scores(np.array([1.]), np.array([-.1]), np.array([.2]))
        self.assertEqual(oracle.envelope({FULL: s}, 0.)["step"], 0.)
        self.assertLess(s.margin(0., 1e-6)[0], 0.)

    def test_tangent_switch(self):
        s = Scores(np.array([1., 1.]), np.array([.5, 1.]), np.array([.25, 1.25]))
        result = oracle.envelope({FULL: s}, 0.)
        self.assertAlmostEqual(result["step"], .5)
        self.assertAlmostEqual(result["upper"], .1875)

    def test_oracle_interior_and_flat(self):
        y = np.array([[1., 0., 0., 0., 1., 0.]])
        p = np.array([[1., 1., 1., 0., 0., 0.]])
        a = 1-p
        z = np.zeros_like(p)
        wt = np.ones(6)/6
        b, low, high, *_ = oracle.simplex(y, p, a, z, wt)
        self.assertAlmostEqual(low[0], 2/9)
        self.assertAlmostEqual(high[0], low[0])
        self.assertAlmostEqual(b[0], 2/3)
        self.assertEqual(oracle.simplex(y, z, z, z, wt)[2][0], 0)

    def test_residual_rejects_bad_solve(self):
        d = self.d
        _, mask, _ = next(d.folds(np.ones(45, bool), HUGE, False))
        inv = enclose.weights(d.date[mask].tolist())
        with patch.object(enclose, "corrected", lambda a, k: np.zeros_like(k)):
            with self.assertRaisesRegex(ValueError, "residual accuracy"):
                enclose.certify_operator(enclose.integers(d.x[0]), mask, inv)

    def test_expected_guard(self):
        with self.assertRaises(ValueError):
            replay.check_reference({"wins": 32}, {"wins": 4})
        with self.assertRaises(ValueError):
            replay.check_reference({}, {"count": 0})
        with self.assertRaisesRegex(ValueError, "Stale"):
            proof.build(SDK, "changed")

    def test_lean_negative_controls(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            env = {"PATH": str(SDK)+os.pathsep+os.defpath, "LEAN_PATH": folder,
                   "HOME": folder, "LEAN_NUM_THREADS": "1"}

            def compile_one(module, edit=None, error=None):
                src = (HERE/(module+".lean")).read_text()
                if edit:
                    was, now = edit
                    self.assertIn(was, src)
                    src = src.replace(was, now, 1)
                (root/(module+".lean")).write_text(src)
                proc = subprocess.run([str(SDK/"lean"), "-j1", "-o", module+".olean", module+".lean"],
                                      cwd=root, env=env, capture_output=True, text=True, timeout=90)
                log = proc.stdout+proc.stderr
                self.assertNotIn("PANIC", log)
                if error:
                    self.assertNotEqual(proc.returncode, 0)
                    self.assertIn(error.lower(), log.lower())
                else:
                    self.assertEqual(proc.returncode, 0, log[:500])
                return log

            compile_one("Opener")
            compile_one("OpenerData", ("⟨28367,", "⟨(-28367),"))
            compile_one("OpenerCases", error="decide")
            compile_one("OpenerData", ("66181045906", "96181045906"))
            compile_one("OpenerCases", error="grind")
            compile_one("OpenerData")
            compile_one("OpenerCases")
            compile_one("CheckOpener", ("r < (b-a)/b", "r > (b-a)/b"), "type mismatch")
            log = compile_one("CheckOpener")
            proof.check_axioms(log)
            for bad in (log.replace("Opener.relative", "Opener.count"), log.replace("propext", "sorryAx"),
                        log+"\nPANIC at", "\n".join(log.splitlines()[:-1])):
                with self.assertRaisesRegex(ValueError, "Lean report"):
                    proof.check_axioms(bad)


if __name__ == "__main__":
    CSV = Path(sys.argv[1]).resolve()
    SDK = Path(sys.argv[2]).resolve()
    unittest.main(argv=[sys.argv[0]], verbosity=2)
