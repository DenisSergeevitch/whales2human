"""python3 experiments/coda-shape-table/test_shape.py    needs NumPy, no data"""
import itertools, math, unittest
import numpy as np
import cells as C, engine as E, tables as T


class Engine(unittest.TestCase):
    def test_ranks_share_the_mean(self): self.assertEqual(E.ranks([3, 1, 3, 2]).tolist(), [1.0, -1.5, 1.0, -0.5])

    def test_rho_by_hand(self): self.assertAlmostEqual(float(E.rho([1, 2, 3, 4, 5], [2, 1, 4, 3, 5])), 0.8); self.assertTrue(np.isnan(E.rho([1, 1, 1], [1, 2, 3])))

    def test_rounding_dust_is_not_ranked(self):
        """A ratio that does not vary, but for its last binary digit, has no link. With the first version of ranks() this gave correlations up to .8"""
        rng = np.random.default_rng(2); pace = np.exp(rng.normal(size=(200, 12)) * .2); ratio = np.log((.13 * pace) / (.11 * pace)); self.assertGreater(np.ptp(ratio), 0); self.assertTrue(np.isnan(E.rho(pace, ratio)).all()); self.assertEqual(E.link(pace, ratio), 0)
        G = np.exp(np.log([[.2], [.1], [.3], [.15]]) + rng.normal(size=12) * .3 + rng.normal(size=(4, 12)) * np.array([[.3], [.3], [0], [0]])); C.FIT = {}; C.B = 100; self.assertLess(abs(C.fixed(G, rng)["rho", "duration", "gap 4 / gap 3"][2]), .05)

    def test_measures(self):
        G = np.array([[.1], [.2], [.4]]); v = lambda k: float(E.measure(k, G)[0])
        self.assertAlmostEqual(v("gap 3 / gap 2"), math.log(2)); self.assertAlmostEqual(v("last gap / first gap"), math.log(4)); self.assertAlmostEqual(v("edge gaps / inner gaps"), math.log(1.25)); self.assertAlmostEqual(v("share of last gap"), 12 / 7); self.assertAlmostEqual(v("mean step"), math.log(4) / 2)
        self.assertAlmostEqual(v("unevenness"), np.std([.1, .2, .4]) / np.mean([.1, .2, .4])); self.assertAlmostEqual(v("middle spread / median gap"), .75); self.assertAlmostEqual(v("last minus first share"), 3 / 7)

    def test_sign_flip_is_exact(self):
        rng = np.random.default_rng(3)
        for n in (8, 15, 17):
            v = rng.normal(.4, 1, n); s = np.array(list(itertools.product((1, -1), repeat=n))) @ v; self.assertAlmostEqual(E.signflip(v), (abs(s) >= abs(v.sum()) - 1e-12).mean(), delta=2e-4)

    def test_beyond_needs_more_than_the_slack(self): self.assertEqual(E.beyond([.04] * 30), 1.0); self.assertLess(E.beyond([.3] * 30), 1e-6)

    def test_student(self): self.assertAlmostEqual(E.tq(9), 2.262, 2); self.assertAlmostEqual(E.tq(100), 1.984, 2)

    def test_holm(self): self.assertTrue(np.allclose(E.holm([.01, .04, .03]), [.03, .06, .06]))

    def test_a_deal_keeps_the_gaps_of_each_position_but_no_link(self):
        rng = np.random.default_rng(1); G = np.exp(rng.normal(size=(1, 30)) * .3 + rng.normal(size=(4, 30)) * .1); Y = E.deal(G, 50, rng, False); self.assertTrue(np.allclose(np.sort(Y, -1), np.sort(G, -1)[None])); r = np.mean([np.corrcoef(np.log(y))[0, 1] for y in Y]); self.assertLess(abs(r), .1)
        r = np.mean([np.corrcoef(np.log(y))[0, 1] for y in E.deal(G, 50, rng)]); self.assertGreater(r, .7)


    def test_the_third_model_is_the_first_without_ties_and_ties_neighbours_with_them(self):
        rng = np.random.default_rng(1); pace = [np.exp(.3 * rng.normal(size=(1, 25)) + .1 * rng.normal(size=(5, 25)) - 1.5) for _ in range(60)]; f = E.fit_pace_and_ties(pace); self.assertLess(f["b"], .15); groups = []
        for _ in range(60):
            e = rng.normal(size=(5, 25))
            for k in range(1, 5): e[k] = .7 * e[k - 1] + .714 * e[k]
            groups.append(np.exp(.2 * e - 1.5))
        f = E.fit_pace_and_ties(groups); self.assertGreater(f["b"], .5); see, made = (np.mean([E.by_distance(y)[0] for y in q], 0) for q in (groups, [y for G in groups for y in E.pace_and_ties(G, 10, rng, f)])); self.assertLess(np.abs(see - made).max(), .1)

    def test_the_second_model_keeps_the_gaps_and_ties_neighbours(self):
        rng = np.random.default_rng(1); groups = []
        for _ in range(60):
            e = rng.normal(size=(5, 25))
            for k in range(1, 5): e[k] = .8 * e[k - 1] + .6 * e[k]
            groups.append(np.exp(.2 * e - 1.5))
        f = E.fit_ties(groups, rng); self.assertTrue(np.all(np.diff(f["P"]) < 0)); self.assertLess(np.abs(f["P"] - f["made"]).max(), .06); Y = E.tied(groups[0], 30, rng, f); self.assertTrue(np.allclose(np.sort(Y, -1), np.sort(groups[0], -1)[None]))


class Rows(unittest.TestCase):
    def test_dates(self):
        self.assertEqual({T.day(x) for x in ("31/03/2015", "31-03-2015", "2015-03-31", "20150331", "31-\u05de\u05e8\u05e5-2015")}, {"2015-03-31"}); self.assertIsNone(T.day("1992"))

    def test_gaps_stop_at_the_first_zero(self): self.assertEqual(T.gaps({"ICI1": ".1", "ICI2": ".2", "ICI3": "0", "ICI4": ".3"}, 5), (.1, .2))

    def test_signs_count_sets_of_one_number_of_clicks(self):
        import signs
        row = lambda codas, v, kind="relation": {"kind": kind, "measure_a": "duration", "measure_b": "share of first gap", "first_model": "common pace", "table": "S02", "codas": codas, "beyond_tied": v}
        rows = [row(f"{n} clicks", "+0.2" if n < 12 else "-0.1") for n in range(3, 13)] + [row("4+ clicks", "+0.5"), row("5 clicks", "+0.5", "level")]
        got = signs.sets(rows); self.assertEqual(len(got["share of first gap"]), 10); up, n, mean, low, high = signs.count(got["share of first gap"], "beyond_tied"); self.assertEqual((up, n, low, high), (9, 10, -0.1, 0.2)); self.assertAlmostEqual(mean, 0.17)

    def test_a_date_with_two_places(self):
        """Each place is ranked by itself, whatever the order of the rows. All other numbers do not move. Under 6 codas a place has no score"""
        self.addCleanup(setattr, C, "B", C.B); rng = np.random.default_rng(4); C.B = 20; rows = []
        for d in range(1, 11):
            for p, n in (("BAL", 9), ("HEL", 7 if d == 3 else 4 if d == 4 else 0)):
                for i in range(n):
                    for m in (3, 4) if p == "BAL" else (3,): rows.append(T.Coda(len(rows) + 2, f"2006-07-{d:02d}", p, "4R", tuple(np.exp(rng.normal(size=m) * .2 + (-1 if p == "BAL" else -2))), {}))
        run = lambda q: C.run("S782M", q, np.random.default_rng(1)); A, Z = run(rows), run(rows[::-1]); k = "S782M", "4 clicks", "rho", "gap 1", "gap 2"
        self.assertEqual({b: sorted(v) for b, v in A[k]["b"].items()}, {"BAL 2006": ["2006-07-03", "2006-07-04"], "HEL 2006": ["2006-07-03"]}); self.assertEqual({x: v["b"] for x, v in A.items() if x[2] == "rho" and x[3] == "gap 1"}.keys(), {x: v["b"] for x, v in Z.items() if x[2] == "rho" and x[3] == "gap 1"}.keys())
        for x in A: np.testing.assert_array_equal(*(np.array([y[s][d] for s in sorted(y) for d in sorted(y[s])], float) for y in (A[x]["b"], Z[x]["b"])))        # every filter, as it is and with made-up codas
        five = A["S782M", "5 clicks", "rho", "gap 1", "gap 2"]; self.assertEqual({b: sorted(v) for b, v in five["b"].items()}, {"BAL 2006": ["2006-07-03", "2006-07-04"]}); self.assertEqual(five["b"]["BAL 2006"]["2006-07-03"][:2], five["d"]["2006-07-03"][:2])  # one place has all codas of 5 clicks
        g = np.array([c.gaps for c in rows if c.date == "2006-07-03" and c.place == "HEL"]).T; self.assertAlmostEqual(A[k]["b"]["HEL 2006"]["2006-07-03"][0], float(E.rho(g[0], g[1])))
        both = np.array([c.gaps for c in rows if c.date == "2006-07-03" and len(c.gaps) == 3]).T; self.assertAlmostEqual(A[k]["d"]["2006-07-03"][0], float(E.rho(both[0], both[1])))

    def test_which_dates_can_pass(self):
        """Ten tests at 5%. The smallest p of 8 dates is .0078: it fails as the first of ten (.0050), passes if four others pass before it, and fails if these four fail"""
        import words as W
        self.assertFalse(W.could([.5] * 10, 0, 8)); self.assertTrue(W.could([1e-6] * 4 + [.5] * 6, 4, 8)); self.assertFalse(W.could([.006] * 4 + [.5] * 6, 4, 8)); self.assertTrue(W.could([.5] * 10, 0, 9))

    def test_one_table_from_start_to_end(self):
        """A made-up table: pace only. Every gap goes with duration beyond the plain deal, no ratio does beyond the pace deal"""
        rng = np.random.default_rng(5); U = np.log([.1, .12, .2, .3]); C.B = 60; rows = [T.Coda(0, f"2001-01-{d:02d}", "A" if d % 2 else "B", "5R", tuple(np.exp(U + .3 * rng.normal() + .08 * rng.normal(size=4))), {}) for d in range(1, 25) for _ in range(20)]
        R = C.run("S02", rows, rng); mean = lambda k: np.mean([x[1] - x[2] for x in R[("S02", "5 clicks", "rho", "duration", k)]["d"].values()]); self.assertGreater(mean("gap 2"), .2)
        for k in ("gap 3 / gap 2", "last gap / first gap", "share of last gap", "unevenness"): self.assertLess(abs(mean(k)), .1); self.assertLess(abs(np.mean([x[1] - x[4] for x in R[("S02", "5 clicks", "rho", "duration", k)]["d"].values()])), .1)
        self.assertEqual(set(R[("S02", "5 clicks", "level", "last gap / first gap", "")]["g"]), {"A", "B"})


if __name__ == "__main__": unittest.main()
