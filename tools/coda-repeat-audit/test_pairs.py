"""Run from the repository root. Optionally pass a directory holding both pinned T-3074 files."""
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import sys
import unittest

module = runpy.run_path(str(Path(__file__).with_name("pairs.py")))
audit, load = module["audit"], module["load"]
folder = Path("tools")
if __name__ == "__main__" and len(sys.argv) == 2 and not sys.argv[1].startswith("-"):
    folder = Path(sys.argv.pop())


def pair(a, b, tags="ab", part=False, twice=""):
    return dict(line=str(a), other_line=str(b), tag="sw078" + tags[0],
                other_tag="sw078" + tags[1], part=str(int(part)), click_twice=str(twice))


class Synthetic(unittest.TestCase):
    def test_triangle(self):
        data = [pair(2, 3), pair(2, 4, "ac"), pair(3, 4, "bc")]
        s, omit = audit(data)
        self.assertEqual(omit, {3, 4})
        self.assertEqual(s["picked_more_than_once"], {4: 2})
        self.assertEqual((s["components"], s["swapped_pairs"]), (1, 0))

    def test_two_calls_share_a_row(self):
        s, omit = audit([pair(2, 4, part=True), pair(3, 4, part=True)])
        self.assertEqual(omit, {4})
        self.assertEqual(s["one_per_component_would_omit"], 2)
        self.assertEqual(s["exceptions"], [dict(group=[2, 3, 4], kept=[2, 3])])

    def test_swap_only_unflagged_isolated_pairs(self):
        s, omit = audit([pair(5, 4), pair(2, 3, twice=2), pair(6, 7, part=True)])
        self.assertEqual(omit, {2, 5, 7})
        self.assertEqual(s["swapped_pairs"], 1)
        self.assertEqual(s["omit_by_tag"], {"sw078a": 2, "sw078b": 1})
        self.assertEqual(s["reversed_omit_by_tag"], {"sw078a": 1, "sw078b": 2})

    def test_ambiguous_input(self):
        for rows in ([pair(2, 3, twice=4)], [pair(2, 3), pair(3, 2, "ba")],
                     [pair(2, 3), pair(3, 4)], [pair(2, 3, "aa")],
                     [pair(2, 3) | {"other_tag": "sw090b"}]):
            with self.assertRaises(ValueError):
                audit(rows)


class Pinned(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (folder / "coda-pairs.csv").read_bytes()
        cls.tables = load(cls.raw)
        cls.results = {t: audit(rows) for t, rows in cls.tables.items()}

    def test_wrong_digest(self):
        with self.assertRaises(ValueError):
            load(self.raw + b"\n")

    def test_original_omission_sets(self):
        # Only invoke second(), the published link reader. No original observations.
        helper = folder / "coda_pairs.py"
        self.assertEqual(sha256(helper.read_bytes()).hexdigest(),
                         "035eefd4eb9d22699957376f16b18397bf36d0d5a08e6cc4f4ae45c5d610122b")
        original = runpy.run_path(str(helper))
        for table, (_, omit) in self.results.items():
            self.assertSetEqual(omit, original["second"](table))

    def test_independent_component_check(self):
        # Merge intersecting sets directly from CSV positions, without graph traversal.
        expected = {"S19A": (461, 454, 450), "dialogues": (462, 457, 452),
                    "DominicaCodas": (448, 445, 442)}
        self.assertEqual(self.results.keys(), expected.keys())
        for table, counts in expected.items():
            groups = []
            for row in csv.reader(self.raw.decode().splitlines()):
                if row[0] == table:
                    new = {int(row[2]), int(row[4])}
                    hit = [g for g in groups if g & new]
                    groups = [g for g in groups if not g & new] + [new.union(*hit)]
            result, omit = self.results[table]
            self.assertEqual((result["pairs"], len(omit), result["components"]), counts)
            self.assertEqual(len(groups), result["components"])
            self.assertEqual(sum(map(len, groups)), result["linked_rows"])
            self.assertEqual([sorted(g) for g in groups if len(g - omit) != 1],
                             [e["group"] for e in result["exceptions"]])
            self.assertEqual(result["omit_by_date"], result["reversed_omit_by_date"])

    def test_dialogue_extra_gap(self):
        rows = [r for r in self.tables["dialogues"]
                if "3514" not in (r["line"], r["other_line"])]
        s, omit = audit(rows)
        self.assertEqual((s["pairs"], s["linked_rows"], len(omit), s["components"]),
                         (461, 907, 456, 451))
        self.assertEqual(s["exceptions"], [])
        self.assertEqual((s["swapped_pairs"], s["omit_by_tag"]["sw090b"],
                          s["reversed_omit_by_tag"]["sw090b"]), (443, 256, 2))

    def test_s19a(self):
        s, _ = self.results["S19A"]
        self.assertEqual(s["linked_rows"], 906)
        self.assertEqual(s["picked_more_than_once"], {1458: 2, 1469: 2, 1471: 2,
                                                      1472: 2, 1473: 3, 2452: 2})
        self.assertEqual(s["exceptions"], [
            dict(group=[1331, 1332, 1458, 1473], kept=[1331, 1332]),
            dict(group=[2164, 2165, 2452], kept=[2164, 2165])])
        self.assertEqual(s["swapped_pairs"], 433)
        self.assertEqual(s["omit_by_date"]["2015-03-31"], 255)
        for tag, before, after in [("sw090a", 3, 248), ("sw090b", 252, 7)]:
            self.assertEqual((s["omit_by_tag"][tag], s["reversed_omit_by_tag"][tag]),
                             (before, after))


if __name__ == "__main__":
    unittest.main()
