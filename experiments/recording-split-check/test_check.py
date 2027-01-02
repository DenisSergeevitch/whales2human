"""Offline #207 tests with synthetic proposals and public metadata."""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

HERE = Path(__file__).resolve().parent
TOOL = HERE / "check.py"
API = runpy.run_path(str(TOOL))
ROOT = API["ROOT"]


def proposal(train="S01:119b", test="S06:091a", claim="different_date", **extra):
    return dict({"claim": claim, "train": [train] if train else [], "test": [test] if test else [],
                 "discovery": [], "tuning": [], "control": [], "control_use": "none"}, **extra)


def sweep(catalog, labels=None):
    """Compare the runtime graph to fixed tag and date classes for every ordered pair."""
    views, names, _, _ = catalog
    identities = [set(s.split()) for s in ("078a 085a 090b", "091a 097a 119b", "100b 114a",
                                          "100a 134a", "114b 133a")]
    families = [set(s.split()) for s in ("078 085 090", "091 097 119", "100 114 133 134")]
    days = {k: day for k, (day, *_rest) in views.items()}
    if set(names) != set.union(*identities):
        raise AssertionError("identity map")
    result, date_pairs, linked = Counter(), set(), set()
    coverage = Counter()
    for x, y in product(views, repeat=2):
        date_result = API["screen"](proposal(x, y), catalog, labels)
        wearer = API["screen"](proposal(x, y, "new_wearer"), catalog, labels)
        t, u = x.split(":")[1], y.split(":")[1]
        pair = {t[:3], u[:3]}
        if views[x][2] == "spent":
            reason = "SPENT_FOR_SELECTION"
        elif days[x] == days[y]:
            reason = "SAME_VIEW" if x == y else "SAME_DEPLOYMENT" if t == u else "SAME_DATE"
        else:
            date_pairs.add((days[x], days[y]))
            if any(pair <= family for family in families):
                linked.add((days[x], days[y]))
                if any({t, u} <= family for family in identities):
                    reason = "SAME_WEARER"
                elif any(pair <= {tag[:3] for tag in family} for family in identities):
                    reason = "LINKED_DATES"
                else:
                    reason = "TRANSITIVE_LINK"
            elif t in names and u in names:
                reason = "NO_KNOWN_CONFLICT"
            else:
                reason = "REVIEW"
        date_conflict = reason in {"SPENT_FOR_SELECTION", "SAME_VIEW", "SAME_DEPLOYMENT", "SAME_DATE"}
        want = "BLOCK" if date_conflict else "NO_KNOWN_CONFLICT"
        if date_result["screen"] != want:
            raise AssertionError((x, y, "date", date_result))
        want = reason if reason in ("REVIEW", "NO_KNOWN_CONFLICT") else "BLOCK"
        codes = {f["code"] for f in wearer["findings"] if f["level"] == "block"}
        if wearer["screen"] != want or (want == "BLOCK" and reason not in codes):
            raise AssertionError((x, y, reason, wearer))
        if reason == "REVIEW" and labels is not None:
            left, right = (v["wearer_name"] for v in wearer["matched_views"])
            if left and right:
                coverage["same" if left == right else "different"] += 1
            else:
                coverage["one" if left or right else "neither"] += 1
        result[reason] += 1
    summary = dict(counts=dict(result), linked_date_pairs=len(linked), distinct_date_pairs=len(date_pairs))
    if labels is not None:
        summary["review_names"] = {k: coverage[k] for k in ("different", "same", "one", "neither")}
    return summary


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = API["catalog"](ROOT)

    def check(self, doc, expected, *codes):
        result = API["screen"](doc, self.catalog)
        self.assertEqual(result["screen"], expected, result)
        self.assertEqual({f["code"] for f in result["findings"]}, set(codes))
        return result

    def test_all_pairs(self):
        self.assertEqual(sweep(self.catalog), dict(
            counts=dict(SPENT_FOR_SELECTION=2584, SAME_VIEW=42, SAME_DEPLOYMENT=78, SAME_DATE=152,
                        SAME_WEARER=90, LINKED_DATES=258, TRANSITIVE_LINK=18,
                        REVIEW=2122, NO_KNOWN_CONFLICT=432),
            linked_date_pairs=11, distinct_date_pairs=112))

    def test_all_prior_uses(self):
        self.assertEqual(len(self.catalog[0]), 76)
        for token in self.catalog[0]:
            self.check(proposal(None, token, "unseen"), "BLOCK", "PRIOR_USE")

    def test_date_and_wearer_distinction(self):
        self.check(proposal(), "NO_KNOWN_CONFLICT", "SAME_WEARER")
        self.check(proposal(claim="new_wearer"), "BLOCK", "SAME_WEARER")
        self.check(proposal("S01:114b", "S06:100a", "new_wearer"), "BLOCK", "LINKED_DATES")

    def test_example(self):
        doc = json.loads((HERE / "example.json").read_text(encoding="utf-8"))
        result = self.check(doc, "BLOCK", "TRANSITIVE_LINK", "SAME_WEARER")
        self.assertEqual(result["findings"][0]["path"],
                         ["2014-04-24", "SOPH", "2015-04-10", "LAIUS", "2016-05-13"])
        self.assertEqual(result["findings"][1]["positions"], ("tuning[0]", "control[0]"))

    def test_preparation(self):
        self.check(proposal("S06:114a", discovery=["S19A:114a"]), "BLOCK", "SAME_DEPLOYMENT")
        self.check(proposal("S06:114a", tuning=["S19A:114b"]), "BLOCK", "SAME_DATE")
        self.check(proposal("S06:114a", discovery=["S05:birth"]), "BLOCK", "SPENT_FOR_SELECTION")

    def test_control_uses(self):
        args = dict(train="S01:114b", test="S06:078a", control=["S01:078b"])
        self.check(proposal(**args, control_use="matched"), "REVIEW", "CHECK_CONTROL_WINDOWS")
        self.check(proposal(**args, control_use="selection"), "BLOCK", "SAME_DATE")
        self.check(proposal(control=["S04:140a"], control_use="selection"),
                   "BLOCK", "SPENT_FOR_SELECTION", "SAME_WEARER")
        self.check(proposal(None, "X:new", "unseen", control=["S04:140a"], control_use="matched"),
                   "BLOCK", "UNLISTED_VIEW", "PRIOR_USE")

    def test_tuning_control(self):
        doc = proposal(None, "S04:140b", control=["S19A:114b"], control_use="selection")
        self.check(doc, "NO_KNOWN_CONFLICT")
        doc["tuning"] = ["S01:114a"]
        self.check(doc, "REVIEW", "CHECK_CONTROL_WINDOWS")
        doc["train"] = ["S06:114b"]
        self.check(doc, "BLOCK", "SAME_DATE", "SAME_DEPLOYMENT", "CHECK_CONTROL_WINDOWS")

    def test_same_partition(self):
        self.check(proposal(None, "S04:143a", discovery=["S01:114b", "S06:114b"]),
                   "NO_KNOWN_CONFLICT", "SHARED_DATE_WITHIN_PARTITION")

    def test_unverified_identity(self):
        for key, status in [("S06:103a", "UNID"), ("S06:061c", "NO_WEARER_MAP"),
                            ("S01:106b", "NO_REPEAT_LISTED"), ("S04:143a", "NO_WEARER_MAP")]:
            got = self.check(proposal(test=key, claim="new_wearer"), "REVIEW", "IDENTITY_UNVERIFIED")
            self.assertEqual(got["findings"][0]["status"], status)

    def test_names_are_display_only(self):
        doc = proposal("S01:085a", "S06:106b", "new_wearer")
        base = self.check(doc, "REVIEW", "IDENTITY_UNVERIFIED")
        self.assertEqual([v["wearer_name"] for v in base["matched_views"]], ["FORK", None])
        labels = {"106b": "EXAMPLE"}
        richer = API["screen"](doc, self.catalog, labels)
        self.assertEqual([(v["wearer_name"], v["name_source"]) for v in richer["matched_views"]],
                         [("FORK", "ledger"), ("EXAMPLE", "S19A_Focal")])
        self.assertEqual(richer["findings"], base["findings"])
        self.assertEqual(richer["screen"], "REVIEW")
        unknown = proposal("S06:061c", "S06:103a", "new_wearer")
        result = API["screen"](unknown, self.catalog, labels)
        self.assertEqual([v["wearer_name"] for v in result["matched_views"]], [None, None])

    def test_synthetic_name_coverage(self):
        # Synthetic labels on all S19A tags except the unidentified and unflagged tags.
        labels = {tag: "example-" + tag for key, (_, tag, *_) in self.catalog[0].items()
                  if key.startswith("S19A:") and tag not in {"103a", "133b"}}
        summary = sweep(self.catalog, labels)
        self.assertEqual(summary.pop("review_names"), dict(different=1458, same=0, one=630, neither=34))
        self.assertEqual(summary, sweep(self.catalog))

    def test_bad_optional_file(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "changed.csv"
            for data in (None, b"Tag,Focal,Name\nsw106b,1.0,EXAMPLE\n"):
                if data:
                    path.write_bytes(data)
                got = subprocess.run([sys.executable, "-IB", str(TOOL), str(HERE / "example.json"),
                                      "--snapshot", str(ROOT), "--s19a", str(path)],
                                     cwd=tmp, capture_output=True)
                self.assertEqual(got.returncode, 2)
                self.assertEqual(got.stdout, b"")
                if data:
                    self.assertIn(b"checksum mismatch", got.stderr)

    def test_unlisted(self):
        self.check(proposal(test="S01:103a"), "REVIEW", "UNLISTED_VIEW")
        self.check(proposal(None, "X:fake", "unseen"), "REVIEW", "UNLISTED_VIEW")
        self.check(proposal("X:fake", "X:fake"), "BLOCK", "UNLISTED_VIEW", "REPEATED_UNLISTED_VIEW")

    def test_bad_shape(self):
        for doc in (proposal(None), proposal(test=None), proposal(claim="later"),
                    proposal(control=["S06:061a"]), proposal(control_use="matched"),
                    proposal(tuning=["S06:061a"] * 2), proposal(other=1), proposal(discovery=None),
                    proposal(test="091a"), proposal(control_use=[]), []):
            with self.assertRaises(ValueError):
                API["screen"](doc, self.catalog)

    def test_update_and_reservation(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "tools").mkdir()
            file = root / "tools/encounters.csv"
            data = (ROOT / "tools/encounters.csv").read_bytes()
            reserve = b"2027-01-01,test,reserved,@holder,X:1,plan\n"
            file.write_bytes(data + reserve)
            with self.assertRaises(ValueError):
                API["catalog"](root)
            ledger = root / "SOURCES.md"
            ledger.write_bytes((ROOT / "SOURCES.md").read_bytes())
            live = API["catalog"](root, live=True)
            for doc, decision in [(proposal(None, "X:1", "unseen"), "REVIEW"),
                                  (proposal("X:1"), "BLOCK")]:
                self.assertEqual(API["screen"](doc, live)["screen"], decision)
            ledger.write_text("changed")
            with self.assertRaises(ValueError):
                API["catalog"](root, live=True)

    def test_cli(self):
        cases = [(json.dumps(proposal()), 0), (json.dumps(proposal(test="S06:119b")), 1),
                 ('{"claim":"new_wearer",' + json.dumps(proposal())[1:], 2),
                 (json.dumps(proposal(test="X:fake")), 3)]
        with TemporaryDirectory() as tmp:
            filename = Path(tmp) / "split.json"
            for data, status in cases:
                filename.write_text(data, encoding="utf-8")
                got = subprocess.run([sys.executable, "-IB", str(TOOL), str(filename),
                                      "--snapshot", str(ROOT)], cwd=tmp, capture_output=True)
                self.assertEqual(got.returncode, status, got.stderr)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, default=ROOT)
    parser.add_argument("--summary", action="store_true", help="print exhaustive sweep instead of tests")
    parser.add_argument("--s19a", type=Path, help="include local S19A name coverage in --summary")
    opts, extra = parser.parse_known_args()
    ROOT = opts.snapshot.resolve()
    if opts.s19a and not opts.summary:
        parser.error("--s19a requires --summary")
    if opts.summary:
        inventory = API["catalog"](ROOT)
        try:
            labels = API["focal_names"](opts.s19a, inventory[1]) if opts.s19a else None
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
        print(json.dumps(sweep(inventory, labels), sort_keys=True, indent=2))
    else:
        unittest.main(argv=[__file__, *extra])
