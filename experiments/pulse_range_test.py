"""Synthetic T-853 recorder selection checks. Run beside the two replay files."""
from contextlib import redirect_stdout
from importlib.util import module_from_spec, spec_from_file_location
from io import StringIO
from pathlib import Path
import unittest


def load(name):
    spec = spec_from_file_location(name, Path(__file__).with_name(name + ".py"))
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class RecorderRanking(unittest.TestCase):
    def check_winner(self, identities, expected):
        primary, independent = {}, {}
        for tag, ids in identities.items():
            primary[tag], independent[tag] = [], []
            for i, identity in enumerate(ids, 2):
                rec = {"IDN": str(identity), "REC": tag + "_001"}
                gaps = (900000, 950000, 940000, 920000)
                wearer = identity > 0  # Both input readers flag 9999 as focal.
                primary[tag].append((i, rec, list(gaps), wearer))
                independent[tag].append((i, rec, wearer, gaps))
        with self.subTest(replay="primary"):
            self.assertEqual(load("pulse_range").select_tag(list(primary), primary), expected)
        with self.subTest(replay="independent"):
            self.assertEqual(load("pulse_range_check").choose_receiver(independent), expected)

    def test_unknowns_cannot_outvote_known_wearers(self):
        # Counting all focal rows would elect a by three votes to two.
        self.check_winner({"sw001a": [11, 9999, 9999], "sw001b": [22, 22]}, "sw001b")

    def test_tie_after_excluding_unknowns(self):
        # Reverse insertion order to expose an accidental first-seen tie break.
        self.check_winner({"sw001b": [22, 9999], "sw001a": [11]}, "sw001a")

    def test_single_row_survives_cross_tag_veto(self):
        def row(tag, identity, start, gap):
            return {"Date": "01-01-2016", "Tag": tag, "REC": tag + "_001",
                    "Whale": "1", "Focal": "1.0", "IDN": str(identity),
                    "TsTo": str(start), "nClicks": "5",
                    **{f"ICI{i}": gap for i in range(1, 5)},
                    **{f"IPI{i}": "4" for i in range(1, 6)}}

        # Unknown wearers cannot win the vote but can veto a duplicate.
        # Only CSV line 3 is unambiguous. A single row still counts.
        records = [row("sw001b", 22, 1, "0.10"), row("sw001b", 22, 2, "0.15"),
                   row("sw001a", 9999, 1, "0.10"), row("sw001a", 9999, 3, "0.20")]
        for name in ("pulse_range", "pulse_range_check"):
            with self.subTest(replay=name), redirect_stdout(StringIO()):
                selected = load(name).select_rows(records)
                self.assertEqual([item[1] for item in selected], [3])


if __name__ == "__main__":
    unittest.main()
