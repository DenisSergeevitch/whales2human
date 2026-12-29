"""Checks for overlap.py against pinned summaries and constructed inputs."""
import argparse
from collections import Counter
from decimal import Decimal as D
from itertools import combinations
from math import comb
from tempfile import TemporaryDirectory
from pathlib import Path
import runpy
import unittest

api = runpy.run_path(str(Path(__file__).with_name("overlap.py")))
root = None


class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = api["snapshot"](root)
        cls.result = api["run"](cls.files)

    def test_deployments(self):
        panel = self.result["roster"]
        self.assertEqual((panel["study_dates"], len(panel["primary"]), panel["deployments"]), (16, 4, 8))
        self.assertEqual(len(panel["known_wearer_groups"]), 2)
        self.assertEqual(len(panel["with_supplement_dates"]), 8)

    def test_ledger_and_manifest(self):
        hits = self.result["referenced_W02_trips"]
        self.assertEqual([r["s01"] for r in hits if r["sound_hit"] and r["movement_hit"]], [3467, 2100])
        self.assertIn("not run", self.result["archive_check"])
        self.assertEqual(self.result["logging"]["strict"], [118, 42])
        self.assertEqual(self.result["unmatched_depth"], 12)

    def test_clock_sign(self):
        _, offsets, dates = api["rosters"](self.files)
        self.assertEqual(offsets["sw091b", "sw091a"], D("2000.202"))
        offsets["sw119a", "sw119b"] *= -1
        with self.assertRaisesRegex(ValueError, "silent end"):
            api["cues"](self.files, offsets, dates)

    def test_date_mismatch(self):
        key = "tools/encounters.csv"
        files = {**self.files, key: self.files[key].replace("2014-04-29,dm119", "2014-04-28,dm119")}
        with self.assertRaisesRegex(ValueError, "registry"):
            api["rosters"](files)

    def test_click_pattern_and_ambiguity(self):
        source = dict(Tag="sw001a", TsTo="1.200", nClicks="3", ICI1="0.13", ICI2="0.14")
        target = dict(source, REC="sw001a001", TsTo="1.2")
        other = dict(target, ICI2="0.140000000001")
        join = api["dialogue_line"]
        self.assertEqual(join(source, {2: other, 3: target}), 3)
        for candidates in ({2: other}, {2: target, 3: target}, {2: dict(target, REC="sw002a001")}):
            with self.assertRaises(ValueError):
                join(source, candidates)

    def test_end_is_not_start(self):
        row = dict(Tag="sw001b", Focal="1.0", TsTo="12", Duration="0.41")
        args = ({8: row}, "sw001b", D("12.4"), 1, D("0.05"))
        self.assertEqual(api["nearby"](*args, end=True), 8)
        with self.assertRaises(ValueError):
            api["nearby"](*args)

    def test_span_and_double_precedence(self):
        row = dict(Tag="a", TsTo="60", nClicks="2", ICI1="0.1", Focal="1.0")
        peer = dict(row, Tag="b", TsTo="61", ICI1="0.102")
        bounds = {"a": (0, 90), "b": (1, 91)}
        self.assertEqual(api["stage"](row, [peer], 1, bounds), "double")
        peer["Focal"] = "0.0"
        self.assertEqual(api["stage"](row, [peer], 1, bounds), "pre_depth")
        self.assertEqual(api["stage"](row, [peer], 0, bounds), "outside")

    def test_wrong_archive_rejected(self):
        with TemporaryDirectory() as tmp:
            dest = Path(tmp) / api["ORIGINALS"][0]
            dest.parent.mkdir()
            dest.write_bytes(b"wrong")
            with self.assertRaisesRegex(ValueError, "unexpected"):
                api["originals"](Path(tmp), self.files["experiments/inputs.sha256"])

    def test_small_subsets(self):
        pool = [(0, 1), (1, 0), (1, 0), (2, 1), (0, 0), (1, 1)]
        for n in range(len(pool) + 1):
            for total in range(7):
                brute = Counter(sum(w for _, w in choice) for choice in combinations(pool, n)
                                if sum(h for h, _ in choice) == total)
                self.assertEqual(api["count_exclusions"](pool, n, total), dict(brute))

    def test_frequency_crosscheck(self):
        # Count by multiplicity of identical items instead of taking one row at a time.
        paths = {(0, 0, 12): 1}
        for (h, shared), freq in Counter(api["histogram"]()).items():
            nxt = Counter()
            for (size, total, kept), n in paths.items():
                for j in range(min(10 - size, freq) + 1):
                    if total + j*h <= 94:
                        nxt[size+j, total+j*h, kept-j*shared] += comb(freq, j)*n
            paths = nxt
        counts = {w: n for (s, t, w), n in paths.items() if (s, t) == (10, 94)}
        self.assertEqual(counts, self.result["rosters_by_w02_count"])
        self.assertEqual(counts, {8: 376439, 9: 7626388, 10: 57306134, 11: 183247466, 12: 200277139})

    def test_unverified_roster_rejected(self):
        k = "experiments/one-response/roster.py"
        with self.assertRaisesRegex(ValueError, "pinned roster"):
            api["membership"]({**self.files, k: "pass"}, None, None, None, None, None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path)
    opts, extra = parser.parse_known_args()
    root = opts.snapshot
    unittest.main(argv=[__file__, *extra])
