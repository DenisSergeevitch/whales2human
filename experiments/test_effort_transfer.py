"""Synthetic boundaries and guard rails for the T-1285 transfer."""
import runpy
import unittest
from pathlib import Path

r = runpy.run_path(str(Path(__file__).with_name("effort_transfer.py")))


class TestTransfer(unittest.TestCase):
    def test_digest_before_decode(self):
        with self.assertRaisesRegex(ValueError, "S148M"):
            r["load_test"](Path(__file__))

    def test_feature_width(self):
        a = {i*60000: r["r"]["Minute"](i, 120+i, i, i%2, True) for i in range(7)}
        h = r["r"]["history"](a, a, 300000, 0)
        v = r["extend"](h, a, 300000)
        self.assertEqual(v.own, h.own[:4] + (0, .2, .4, .6, .8, 0, 1, 0, 1, 0))
        self.assertEqual(v.other, h.other)

    def test_select_cutoff_and_gap(self):
        m = r["M"]
        series = {i*m: r["r"]["Minute"](i, 120, i, i%2, True) for i in range(8)}
        keep, counts = r["select"](series, series, "B", {5}, 7*m, False)
        self.assertEqual([(x.b, x.h.a, x.h.cue) for x in keep], [(5, 3, 1)])
        self.assertEqual((counts["cut"], counts["lost0"], counts["B gap"]), (1, 1, 5))
        a = dict(series)
        del a[3*m]
        keep, counts = r["select"](a, series, "B", {5}, 6*m, True)
        self.assertFalse(keep)
        self.assertEqual(counts["A gap"], 1)

    def test_one_source_per_target(self):
        forward = list(r["directions"](199, False))
        self.assertEqual(forward, [("199a", "199b"), ("199b", "199c"), ("199c", "199a")])
        self.assertEqual(set(r["directions"](199, True)), {(b, a) for a, b in forward})
        self.assertEqual(set(r["directions"](182, True)), {("182a", "182b"), ("182b", "182a")})

    def test_training_isolation(self):
        trial, h = r["r"]["Trial"], r["r"]["History"](1, 0, 0, 0, (0,), (0,))
        train = {1: [trial("241a", i, h, 5) for i in range(40)]}
        held = [trial("199a", 7, h, 101)]
        c, own = r["predict"](train, 199, held)
        self.assertEqual((c.item(), own.item()), (200, 200))
        with self.assertRaises(ValueError):
            r["predict"](train, 1, held)

    def test_minute_scores(self):
        trial, hist = r["r"]["Trial"], r["r"]["History"]
        held = [trial("199a", i, hist(i, i, 0, 0, (), ()), y) for i, y in enumerate((2, 4))]
        scores = r["minute_scores"](held, [80, 120], [80, 160])
        self.assertEqual(tuple(scores), (0.5, 0, 0))

    def test_group_mean(self):
        # Two groups point up by two and one; the largest points down by three.
        cases = {g: [(y, 0, 0, 0, 0)] * n for g, n, y in [(199, 100, -3), (182, 12, 2), (186, 10, 1)]}
        res = r["summary"](cases)
        self.assertAlmostEqual(res["C"], 14/3)
        self.assertAlmostEqual(res["gain"], -1)
        self.assertEqual(res["wins"], 2)
        self.assertEqual(res["bound"], 0)
        self.assertAlmostEqual(res["rank"], 2/3)
        self.assertEqual(res["omit"][199], 2)
        self.assertIsNone(r["summary"]({199: []}))

    def test_decision_priority(self):
        v = {"minimum": 10, "C": 10, "H": 10, "F": 9.9, "gain": .1,
             "wins": 2, "pre": 0, "target": 1, "omit": {1: .1}}
        args = ({"gain": 0}, [{"gain": .2}] * 3)
        self.assertEqual(r["verdict"](v, *args), "CANDIDATE")
        self.assertEqual(r["verdict"](dict(v, wins=1), *args), "RETIRE")
        self.assertEqual(r["verdict"](dict(v, wins=0, minimum=9), *args), "INCONCLUSIVE")
        self.assertEqual(r["verdict"](dict(v, gain=.099), *args), "RETIRE")
        self.assertEqual(r["verdict"](v, {"gain": .1}, args[1]), "INCONCLUSIVE")
        self.assertEqual(r["verdict"](v, args[0], [None]), "INCONCLUSIVE")

    def test_training_extension_preserves_split(self):
        x = r["r"]
        data = {"241a": {i*60000: x["Minute"](10+i, 115, i, 0, True) for i in range(7)}}
        h = x["history"](data["241a"], data["241a"], 300000, 0)
        rows = {1: [x["Trial"]("241a", 15, h, 5)]}
        alt = r["long_training"](data, rows)
        self.assertEqual(len(alt[1][0].h.own), 14)
        self.assertEqual((alt[1][0].b, alt[1][0].y), (15, 5))
        self.assertEqual(len(rows[1][0].h.own), 10)

    def test_clock_and_cycle(self):
        from contextlib import redirect_stdout
        from io import StringIO

        x = r["r"]
        tags = {t: {i*60000: x["Minute"](100*k+i, 150, 4, i%2, True)
                    for i in range(9)} for k, t in enumerate(r["GROUPS"][199])}
        with redirect_stdout(StringIO()):
            args = (tags, set(range(300)), 199)
            primary = r["collect"](*args, 0, False, False)
            moved = r["collect"](*args, 15000, False, False)
            reverse = r["collect"](*args, 0, True, False)
        self.assertEqual((len(primary), len({v.b for v in primary})), (12, 12))
        self.assertEqual([next(v.h.a for v in batch if v.b == 105)
                          for batch in (primary, moved, reverse)], [3, 2, 203])

    def test_primary_vs_rotated_and_detailed_output(self):
        from contextlib import redirect_stdout
        from io import StringIO

        parent = r["r"]
        t, h = parent["Trial"], parent["History"]

        def sample(i, flag):
            return t("199a", i, h(i+50, flag, 0, 0, (0,), (0,)), i)

        train = {1: [t("241b", i, h(i, 0, 0, 0, (0,), (0,)), 3) for i in range(40)]}
        held = [sample(i, int(i == 6)) for i in range(7)]
        output = StringIO()
        with redirect_stdout(output):
            original, rotated, minutes = r["compare"](train, 199, held, True)
        self.assertEqual(original, [(6, 0, 0, 0, 0)])
        self.assertEqual(rotated, [])
        self.assertIn("match 199a 6 56 0 50", output.getvalue())
        self.assertEqual(minutes[0], 4)

    def test_transfer_synthetic(self):
        from contextlib import redirect_stdout
        from io import StringIO

        parent = r["r"]
        h = parent["History"](1, 0, 0, 0, (0,)*10, (0,)*9)
        train = {1: [parent["Trial"]("241a", i, h, 5) for i in range(40)]}
        tags = {tag: {i*60000: parent["Minute"](j*100+i, 110, 5, i%2, True)
                      for i in range(40)} for j, tag in enumerate(sum(r["GROUPS"].values(), ()))}
        with redirect_stdout(StringIO()):
            v, rot, links = r["transfer"](train, tags, set(range(700)), "primary")
        self.assertEqual(len(links), 7*35)
        self.assertEqual((v["gain"], rot["gain"], v["tail"]), (-1, -1, 8))

    def test_bad_release_rejected(self):
        with self.assertRaisesRegex(ValueError, "S160W"):
            r["main"](Path(__file__), Path(__file__), False)


if __name__ == "__main__":
    unittest.main()
