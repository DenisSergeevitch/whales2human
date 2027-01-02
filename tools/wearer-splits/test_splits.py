"""Offline checks for splits.py. Use the same --snapshot option as the audit."""
import argparse
from pathlib import Path
import runpy
import tempfile
import unittest

api = runpy.run_path(str(Path(__file__).with_name("splits.py")))
root = None


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = api["snapshot"](root)
        cls.dates, cls.names, cls.scopes = api["inventory"](cls.files)
        cls.result = api["audit"](cls.files, "pairs")["scopes"]

    def test_pinned_inputs(self):
        self.assertEqual(len(self.files), 13)
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "SOURCES.md").write_text("a later use log", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "SOURCES.md"):
                api["snapshot"](Path(directory))

    def test_catalog(self):
        self.assertEqual(self.names, {
            "FORK": {"078a", "085a", "090b"}, "TBB": {"119b", "091a", "097a"},
            "SOPH": {"114a", "100b"}, "JOCASTA": {"114b", "133a"}, "LAIUS": {"100a", "134a"},
        })
        self.assertEqual(self.scopes["register"] - self.scopes["w02_planned"],
                         {"061a", "061c", "090c", "114a", "115a"})
        self.assertEqual(self.scopes["w02_planned"] - self.scopes["w02_development"],
                         set("091a 091b 097a 100a 100b 103a 115b 133a 133b 134a".split()))

    def test_counts(self):
        counts = {key: (v["deployments"], v["dates"], len(v["blocks"]), v["preserving"], v["possible"])
                  for key, v in self.result.items()}
        self.assertEqual(counts, {"register": (27, 14, 7, 126, 16382),
                                  "w02_development": (12, 7, 5, 30, 126),
                                  "w02_planned": (22, 14, 8, 254, 16382),
                                  "pairs": (8, 4, 2, 2, 14)})

    def test_complete_inventory(self):
        blocks = self.result["register"]["blocks"]
        self.assertEqual(blocks, [["106"], ["114", "100", "133", "134"], ["119", "091", "097"],
                                  ["061"], ["078", "085", "090"], ["103"], ["115"]])
        restored = api["partitions"](self.scopes["w02_planned"] | {"114a"}, self.names, self.dates)
        self.assertEqual(restored["blocks"], blocks)

    def test_primary_pairs(self):
        self.assertEqual(api["pair_roster"](self.files, self.dates),
                         {("119a", "119b"), ("078a", "078c"), ("090a", "090b"), ("091a", "091b")})
        self.assertEqual(self.result["pairs"]["second_sides"], [["119", "091"], ["078", "090"]])
        path = "experiments/companion-coda-depth/plan.md"
        edited = self.files[path].replace("sw15_078c", "sw15_078b")
        with self.assertRaisesRegex(ValueError, "Plans disagree"):
            api["pair_roster"]({**self.files, path: edited}, self.dates)

    def test_forward_order(self):
        for scope, expected in {"register": ["106"], "w02_development": ["106", "114", "119", "061"],
                                "w02_planned": ["106"], "pairs": []}.items():
            # Walk each boundary independently and intersect the actual wearer names.
            tags = self.scopes[scope]
            ordered = sorted({self.dates[t[:3]] for t in tags})
            valid = []
            for cutoff in ordered[:-1]:
                left = {t for t in tags if self.dates[t[:3]] <= cutoff}
                if all(not worn & left or not worn & (tags-left) for worn in self.names.values()):
                    valid.append(next(d for d in self.dates if self.dates[d] == cutoff))
            self.assertEqual(valid, expected)
            self.assertEqual(self.result[scope]["posthoc"]["chronological"],
                             dict(possible=len(ordered)-1, preserving=len(expected), cut_after=expected))

    def test_whole_years(self):
        for scope, total in zip(api["SCOPE"], [6, 2, 6, 2], strict=True):
            eligible = [[2014], [2015]] if scope == "w02_development" else []
            self.assertEqual(self.result[scope]["posthoc"]["whole_years"],
                             dict(possible=total, preserving=len(eligible), second_side_years=eligible))

    def test_restrictions_are_separate(self):
        # Include reversed and interleaved years. Allow chronological cuts inside a year.
        dates = {"001": "2014-01-01", "002": "2014-01-02", "003": "2015-01-03", "004": "2016-01-04"}
        checks = api["partitions"]({key + "a" for key in dates}, {}, dates)["posthoc"]
        self.assertEqual(checks["chronological"]["cut_after"], ["001", "002", "003"])
        self.assertEqual(checks["whole_years"]["preserving"], 6)
        self.assertIn([2014, 2016], checks["whole_years"]["second_side_years"])

    def test_synthetic_chain(self):
        dates = {"001": "2014-01-01", "002": "2014-01-02", "003": "2014-01-03"}
        names = {"one": {"001a", "002a"}, "two": {"002b", "003a"}}
        tags = {"001a", "002a", "002b", "003a"}
        self.assertEqual(api["partitions"](tags, names, dates)["second_sides"], [])
        self.assertEqual(api["partitions"](tags - {"002a"}, names, dates)["second_sides"],
                         [["001"], ["002", "003"]])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path)
    args, remaining = parser.parse_known_args()
    root = args.snapshot
    unittest.main(argv=[__file__, *remaining])
