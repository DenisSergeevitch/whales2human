"""Public synthetic regressions. Run directly with python3 -I."""
import runpy
import unittest
from pathlib import Path

api = runpy.run_path(str(Path(__file__).with_name("audit.py")))


def row(tag, d, number):
    return dict(REC=tag + "00", Date=d, codaNUM2018=str(number), TsTo=str(number))


def pair(table, flag="", part="0"):
    return dict(table=table, line="2", other_line="3", click_twice=flag, part=part)


class GuardTests(unittest.TestCase):
    def setUp(self):
        self.rows = {}
        for t in "RDC":
            self.rows[t, 2] = row("sw090a", "31-03-2015", 1)
            self.rows[t, 3] = row("sw090b", "31-03-2015", 2)
            self.rows[t, 4] = row("sw091a", "01-04-2015", 3)
            self.rows[t, 5] = row("sw114a", "24-04-2014", 4)
            self.rows[t, 6] = row("sw090a", "31-03-2015", 5)
        self.pairs = [pair("S19A", "2"), pair("dialogues"), pair("DominicaCodas")]

    def test_different_views(self):
        g, v, reasons, retained, joint = next(api["build"]("RDC", self.rows, self.pairs))
        self.assertFalse(reasons)
        self.assertEqual(joint, 3)
        self.assertNotIn(retained, v.values())
        self.assertEqual(retained, {("R", 3), ("D", 2), ("C", 2)})

    def split(self, *args):
        items = [dict(table=t, line=n, split=str(i)) for i, (t, n) in enumerate(args)]
        return api["guard"](self.rows, self.pairs, items)

    def test_unassigned_bridge(self):
        self.assertEqual(self.split("D2", "C3")["split_groups"], 1)

    def test_date_and_midnight(self):
        self.assertEqual(self.split("D2", "C6")["split_encounters"], 1)
        self.assertEqual(self.split("D2", "R4")["split_encounters"], 1)
        self.assertFalse(api["rejected"](self.split("D2", "R5")))

    def test_uncertain(self):
        self.pairs[0]["part"] = "1"
        self.assertEqual(self.split("D2", "R5")["flagged_groups"], 1)
        self.rows["D", 6] = self.rows["D", 2]
        self.assertEqual(self.split("D6", "R5")["flagged_groups"], 1)
        self.rows["D", 6] = row("sw999a", "01-01-2018", 9)
        self.assertTrue(api["rejected"](self.split("D6", "R5")))

    def test_reject_bad_input(self):
        for args in ((), ("X2",), ("C1",), ("D4", "D4")):
            with self.assertRaises(ValueError):
                self.split(*args)


if __name__ == "__main__":
    unittest.main()
