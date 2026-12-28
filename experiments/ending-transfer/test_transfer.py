"""Synthetic tests for transfer.py. No whale data."""

import unittest

import numpy as np

import transfer as t


def brute_crps(values, truth):
    values = np.asarray(values, float)
    return (np.abs(values - truth).mean()
            - 0.5 * np.abs(values[:, None] - values[None, :]).mean())


class Tests(unittest.TestCase):
    def test_crps_matches_the_definition(self):
        rng = np.random.default_rng(1)
        v, y = rng.random((5, 7)), rng.random(5)
        for i in range(5):
            self.assertAlmostEqual(t.crps(v, y)[i], brute_crps(v[i], y[i]), places=12)

    def test_crps_of_a_point_forecast_is_absolute_error(self):
        self.assertAlmostEqual(t.crps(np.full((1, 4), 0.3), np.array([0.5]))[0], 0.2)

    def test_pool_crps_with_and_without_a_mask(self):
        rng = np.random.default_rng(2)
        pool, y = rng.random(9), rng.random(4)
        got = t.crps_all(pool, y)
        for i in range(4):
            self.assertAlmostEqual(got[i], brute_crps(pool, y[i]), places=12)
        banned = rng.random((4, 9)) < 0.3
        got = t.crps_all(pool, y, banned)
        for i in range(4):
            self.assertAlmostEqual(got[i], brute_crps(pool[~banned[i]], y[i]), places=12)

    def test_nearest_breaks_ties_by_order_and_respects_bans(self):
        train = np.array([[0.0, 0.0], [1.0, 0.0], [-1.0, 0.0], [5.0, 5.0]])
        query = np.array([[0.0, 0.0]])
        self.assertEqual(list(t.nearest(query, train, 3)[0]), [0, 1, 2])
        banned = np.array([[True, False, False, False]])
        self.assertEqual(list(t.nearest(query, train, 2, banned)[0]), [1, 2])

    def test_eligibility(self):
        self.assertIsNone(t.eligible([0.1], 2))
        self.assertIsNone(t.eligible([0.1, 0.7, 0.1], 4))
        self.assertIsNone(t.eligible([0.1, 0.1, 0.0], 4))
        self.assertIsNone(t.eligible([0.1, 0.1], 4))
        self.assertEqual(t.eligible([0.1, 0.2, 0.9, 0.0], 4), [0.1, 0.2, 0.9])
        self.assertEqual(t.eligible([0.1, 0.2], 3), [0.1, 0.2])

    def test_outcome_is_time_after_click_three(self):
        tab = t.table([("d", [0.1, 0.2], {}), ("d", [0.1, 0.2, 0.3, 0.4], {})])
        self.assertEqual(list(tab["r"]), [0.0, 0.7])
        self.assertEqual(list(tab["clicks"]), [3, 5])

    def test_dates_weigh_equally_and_small_dates_drop(self):
        dates = np.array(["a"] * 10 + ["b"] * 30 + ["c"] * 9)
        score = {"full": np.r_[np.full(10, 1.0), np.full(30, 3.0), np.full(9, 100.0)],
                 "none": np.r_[np.full(10, 2.0), np.full(30, 2.0), np.full(9, 1.0)]}
        g = t.gain(dates, score, "full", "none", draws=0)
        self.assertEqual((g["dates"], g["better"]), (2, 1))
        self.assertAlmostEqual(g["gain"], 0.0)

    def test_decision(self):
        ok = dict(gain=6, low=1, better=6, dates=10)
        self.assertEqual(t.decide(ok, dict(gain=2, low=0.1, better=6, dates=10)), "HELD")
        self.assertEqual(t.decide(ok, dict(gain=1.9, low=0.1, better=6, dates=10)), "UNDECIDED")
        self.assertEqual(t.decide(ok, dict(gain=3, low=-0.1, better=6, dates=10)), "UNDECIDED")
        self.assertEqual(t.decide(ok, dict(gain=3, low=0.1, better=5, dates=10)), "UNDECIDED")
        self.assertEqual(t.decide(dict(gain=0, low=-1, better=1, dates=10), ok), "FAILED")

    def test_an_informative_opening_wins_and_a_useless_one_does_not(self):
        rng = np.random.default_rng(3)

        def make(n, linked):
            g1 = rng.uniform(0.05, 0.3, n)
            g2 = rng.uniform(0.05, 0.3, n)
            r = (3 * g2 if linked else rng.uniform(0.15, 0.9, n)) + rng.normal(0, 0.01, n) ** 2
            return dict(date=np.repeat(np.arange(n // 20), 20), r=r, span=np.log(g1 + g2),
                        x=np.column_stack([np.log(g1), np.log(g2)]))

        for linked in (True, False):
            s = t.forecasts(make(400, linked), make(2000, linked), local=False)
            g = t.gain(np.repeat(np.arange(20), 20), s, "full", "none", draws=200)
            self.assertEqual(g["gain"] > 20, linked)
            if not linked:
                self.assertLess(g["gain"], 1)

    def test_local_forecasts_never_use_the_same_date(self):
        import second
        target = dict(date=np.array(["a", "a", "b", "b"]), r=np.array([0.0, 0.0, 1.0, 1.0]),
                      x=np.zeros((4, 2)), span=np.zeros(4))
        s = second.local(target, k=2)
        for key in s:
            np.testing.assert_allclose(s[key], 1.0)

    def test_tempo_only_decision(self):
        import second
        self.assertEqual(second.decide_tempo(dict(gain=2.0, low=0.1, better=6, dates=10)), "HELD")
        self.assertEqual(second.decide_tempo(dict(gain=2.0, low=0.0, better=6, dates=10)), "NOT HELD")
        self.assertEqual(second.decide_tempo(dict(gain=1.9, low=0.5, better=9, dates=10)), "NOT HELD")

    def test_workbook_reader(self):
        import io, zipfile, tempfile, os, workbook
        ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
        rel = 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "t.xlsx")
            with zipfile.ZipFile(path, "w") as z:
                z.writestr("xl/workbook.xml", f'<workbook {ns} {rel}><sheets><sheet name="FULL" sheetId="1" r:id="rId1"/></sheets></workbook>')
                z.writestr("xl/_rels/workbook.xml.rels", '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Target="worksheets/sheet1.xml"/></Relationships>')
                z.writestr("xl/sharedStrings.xml", f'<sst {ns}><si><t>REC</t></si></sst>')
                z.writestr("xl/worksheets/sheet1.xml", f'<worksheet {ns}><sheetData><row><c r="A1" t="s"><v>0</v></c><c r="C1"><v>0.25</v></c></row></sheetData></worksheet>')
            self.assertEqual(workbook.sheets(path), {"FULL": [["REC", None, "0.25"]]})


if __name__ == "__main__":
    unittest.main()
