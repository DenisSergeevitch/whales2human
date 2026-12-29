"""Check source locators and independently reconstruct the pair sets."""
import argparse
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import runpy
import unittest

api = runpy.run_path(str(Path(__file__).with_name("cards.py")))
root = None


def inverse(cards, key, skip=None):
    groups = defaultdict(set)
    for idx, card in cards.items():
        for source in card[key]:
            if source != skip:
                groups[source].add(idx)
    return {pair for members in groups.values() for pair in combinations(sorted(members), 2)}


class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot = api["snapshot"](root)
        cls.text = api["CARDS"].read_text(encoding="utf-8")
        cls.cards = api["checked_cards"](cls.text, *cls.snapshot)

    def test_completeness(self):
        result = api["audit"](self.cards)
        self.assertEqual(result["cards"], 48)
        self.assertEqual(sum(result["pairs"].values()), 1128)
        for k, triple in [("linked", (46, 45, 96)), ("selected", (48, 32, 71))]:
            m = result["metrics"][k]
            self.assertEqual((m["rows"], m["distinct"], m["assignments"]), triple)

    def test_two_counting_methods(self):
        for skip in (None, "SADEON"):
            paired = api["compare"](self.cards, skip)
            for key in ("linked", "selected"):
                self.assertEqual(inverse(self.cards, key, skip),
                                 {(p["a"], p["b"]) for p in paired["pairs"] if p[key]})
        self.assertEqual(api["compare"](self.cards)["counts"],
                         dict(both=121, selected_only=52, links_only=41, neither=914))
        self.assertEqual(api["compare"](self.cards, "SADEON")["counts"],
                         dict(both=43, selected_only=10, links_only=28, neither=1047))

    def test_same_pair_can_have_different_witnesses(self):
        rows = [p for p in api["compare"](self.cards)["pairs"]
                if p["category"] == "both" and set(p["linked"]).isdisjoint(p["selected"])]
        self.assertEqual([(r["a"], r["b"], r["linked"], r["selected"]) for r in rows],
                         [("D19", "D31", ["S06"], ["S19A"])])

    def test_ship_calibration_after_review(self):
        revised = api["checked_cards"](self.text, *self.snapshot, post_review=True)
        self.assertEqual([k for k in revised if revised[k] != self.cards[k]], ["D47"])
        self.assertEqual(self.cards["D47"]["selected"], ["S-AEON", "S-GOMOFS"])
        self.assertEqual(revised["D47"]["selected"], ["S-AEON", "S-GOMOFS", "S3356A"])
        result = api["audit"](revised)
        m = result["metrics"]["selected"]
        self.assertEqual((m["distinct"], m["assignments"], m["counts"]["S3356A"]), (32, 72, 2))
        self.assertEqual(result["omitted_id"], "SADEON")
        for skip, field in [(None, "pairs"), ("SADEON", "without_dominant_id")]:
            self.assertEqual(result[field], api["compare"](self.cards, skip)["counts"])
            for key in ("linked", "selected"):
                self.assertEqual(inverse(revised, key, skip), inverse(self.cards, key, skip))

    def test_ship_input_needs_cross_report_evidence(self):
        paths, ledger, reports = self.snapshot
        path = "discoveries/gulf-water.md"
        broken = {**reports, path: reports[path].replace("The ships are the same in both", "")}
        with self.assertRaisesRegex(ValueError, "D47"):
            api["checked_cards"](self.text, paths, ledger, broken, post_review=True)
        no_credit = [s.replace("[S3356A]", "ships") for s in ledger]
        with self.assertRaisesRegex(ValueError, "D46"):
            api["checked_cards"](self.text, paths, no_credit, reports, post_review=True)

    def test_source_role(self):
        self.assertEqual(self.cards["D13"]["linked"], ["S397G"])
        self.assertEqual(self.cards["D13"]["selected"], ["SRHGOM"])
        self.assertIn(("D12", "D13"), inverse(self.cards, "selected"))
        self.assertNotIn(("D12", "D13"), inverse(self.cards, "linked"))

    def test_archive_alias_false_negative(self):
        for key in ("linked", "selected"):
            self.assertNotIn(("D21", "D25"), inverse(self.cards, key))

    def test_reject_wrong_anchor_or_report(self):
        for old, new in [("[S01]", "[S06]"), ("## D01", "## D48"), ("closing.md", "dive.md"),
                         ("README.md#L66)", "README.md#L67)"), ("**Caution**", "**Next check**")]:
            changed = self.text.replace(old, new, 1)
            self.assertNotEqual(self.text, changed)
            with self.assertRaises(ValueError):
                api["checked_cards"](changed, *self.snapshot)

    def test_require_use_row_for_added_source(self):
        paths, ledger, reports = self.snapshot
        broken = [line.replace("[SRHGOM]", "[S397G]") if "discoveries/before-sunrise.md" in line
                  else line for line in ledger]
        with self.assertRaisesRegex(ValueError, "D13"):
            api["checked_cards"](self.text, paths, broken, reports)

    def test_unknown_heading(self):
        paths, ledger, reports = self.snapshot
        broken = {**reports, paths[0][1]: "[credit](../SOURCES.md#missing)"}
        with self.assertRaisesRegex(ValueError, "Unresolved"):
            api["checked_cards"](self.text, paths, ledger, broken)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshot", type=Path)
    opts, rest = parser.parse_known_args()
    root = opts.snapshot
    unittest.main(argv=[__file__, *rest])
