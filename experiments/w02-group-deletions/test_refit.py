"""Checks for refit.py against pinned summaries and constructed inputs."""
import argparse
from collections import Counter
from fractions import Fraction as F
import tempfile
from pathlib import Path
import runpy
import unittest

api = runpy.run_path(str(Path(__file__).with_name("refit.py")))
root = None


class Small(unittest.TestCase):
    def test_empty_and_tie(self):
        for d in (0,1):
            self.assertEqual(api["predict"](Counter(),d,1),(d,F(1,2),0))
            cells = Counter({(d,1,0):2,(d,1,1):2})
            self.assertEqual(api["predict"](cells,d,1),(d,F(1,2),4))

    def test_probability_fallback(self):
        cells = Counter({(1,None,0):3})
        self.assertEqual(api["predict"](cells,1,1), (1,F(1,5),0))

    def test_integrity(self):
        with tempfile.TemporaryDirectory() as rootdir:
            path = Path(rootdir) / next(iter(api["PINS"]))
            path.parent.mkdir(parents=True)
            path.write_bytes(b"unexpected data")
            with self.assertRaises(ValueError):
                api["snapshot"](Path(rootdir))


class Pinned(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        files = api["snapshot"](root)
        cls.rows = api["inputs"](files)
        cls.out = api["run"](files)

    def test_leak_check(self):
        broken = [r._replace(block=r.date) for r in self.rows]
        with self.assertRaisesRegex(ValueError, "overlap"):
            api["validate"](broken)
        with self.assertRaisesRegex(ValueError, "two folds"):
            api["validate"](self.rows[:1])

    def test_per_row(self):
        # Recompute training peers separately for each row without fitted cells.
        for axis in ("block","date"):
            raw = api["validate"](self.rows, axis)
            for j in (0,1):
                errors, sq = [], Counter()
                for row in self.rows:
                    peers = [r for r in self.rows if getattr(r,axis) != getattr(row,axis)
                             and r.down == row.down]
                    subset = [r for r in peers if not j or r.fast == row.fast]
                    vote = sum(2*r.away-1 for r in subset)
                    if (vote > 0 if vote else row.down) != row.away:
                        errors.append(row.row)
                    sample = subset or peers
                    q = F(sum(r.away for r in sample)+1,len(sample)+2)
                    sq[row.date] += (q-row.away)**2
                sizes = Counter(r.date for r in self.rows)
                self.assertEqual(sorted(errors),raw["misses"][j])
                self.assertEqual(sum(err/sizes[d] for d,err in sq.items())/7,raw["brier"][j])

    def test_margins(self):
        self.assertEqual(self.out["fixed_hits"], [42,43])
        r = self.out["grouped"]
        self.assertEqual(r["misses"], [[232,2472],[514,2472]])
        self.assertEqual(sorted(r["disagreement_cell_sizes"].values()), [1,1,1,1,2])
        self.assertAlmostEqual(r["gain"], 0.01393489312228, places=12)
        self.assertEqual(self.out["disputed_removed"]["misses"],r["misses"])

    def test_subsets(self):
        for k,total,counts in (("date",127,(86,25,5,11)), ("wearer",1023,(732,241,27,23)),
                               ("block",31,(20,4,2,5))):
            r = self.out["subsets"][k]
            self.assertEqual(r["fixed_sound_vs_descent"], {"tie":total//2,"worse":total//2+1})
            self.assertEqual(r["fitted_joint_vs_motion"], {"tie":total-counts[3]})
            self.assertEqual(r["joint_probability_vs_motion"],
                             dict(zip(("better","tie","worse","unavailable"),counts)))
            self.assertEqual(r["first"]["tie"]["removed"], 2)
            self.assertTrue(all(case["gain"]>0 for case in r["single_deletions"].values()))

    def test_deleted_disagreements(self):
        keep = [r for r in self.rows if r.date not in {"2015-03-02","2015-03-31"}]
        self.assertEqual(len(keep),24)
        self.assertTrue(all(r.down == r.fast for r in keep))
        self.assertEqual(api["validate"](keep)["gain"],0)
        self.assertEqual(self.out["subsets"]["wearer"]["first"]["worse"]["removed"],4)

    def test_exchange(self):
        for k in ("exchange","disputed_exchange"):
            self.assertEqual((self.out[k]["at_least"],self.out[k]["arrangements"]), (32,80))
            self.assertEqual(sorted(self.out[k]["distribution"].values()), [32,48])

    def test_later_cells(self):
        r = self.out["later_margin_replay"]
        self.assertEqual(r["all"]["hits"],[16,18])
        for k in ("no_FORK","no_March_31","no_linked"):
            self.assertEqual(r[k]["fast_below_cutoff_training"],[1,1])
            self.assertEqual(r[k]["hits"],[16,16])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path)
    opts, extra = parser.parse_known_args()
    root = opts.snapshot
    unittest.main(argv=[__file__, *extra])
