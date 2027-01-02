"""Made-up records for the pair-world figure. These tests do not read the extract."""

import math
import re
import sys
import unittest
from pathlib import Path

# python -I does not put the script directory on sys.path.
_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
for _path in (_HERE, _ROOT):
    if str(_path) not in sys.path:
        sys.path.insert(0, str(_path))

import pairs
import tools.tag_onset_bench as bench


def tag(name, g0, length, hunts, events, t0=None):
    made = bench.Tag(name, g0, [0.0] * length, [0.0] * length, hunts, float(g0 if t0 is None else t0))
    made.events = list(events)
    return made


def buzzes(seconds, hunt=0):
    return [(float(second), int(second), hunt) for second in seconds]


def flat_worlds(w0_hi=0.0):
    def worlds_for(_name, _prefix_end):
        return {
            "n": 1, "skip0": 0, "skip1": 0,
            "w0_mean": 0.0, "w0_lo": 0.0, "w0_hi": w0_hi,
            "w1": 1.0, "w1_not_1": 0,
        }
    return worlds_for


def row_index(rows):
    return {(caller, listener): row for caller, listener, row, _pos, _den, _worlds in rows}


class HuntShareTests(unittest.TestCase):
    def test_identical_hunts_give_one(self):
        hunts = [(400.0, 2500.0)]
        events = buzzes((500, 800, 1100, 1400, 1700, 2000))
        caller = tag("call", 0, 5000, hunts, events)
        listener = tag("hear", 0, 5000, hunts, events)
        row = pairs._ordered(caller.events, listener, 0.0, 5000.0, False)
        self.assertEqual(row["seconds"], 6)
        self.assertEqual(row["share"], 1.0)

    def test_buzzes_in_the_listener_silence_give_zero(self):
        events = buzzes((500, 800, 1100, 1400, 1700, 2000))
        # The caller is hunting at these buzzes. The listener is not.
        caller = tag("call", 0, 5000, [(400.0, 2500.0)], events)
        listener = tag("hear", 0, 5000, [(3000.0, 4500.0)], [])
        row = pairs._ordered(caller.events, listener, 0.0, 5000.0, False)
        self.assertEqual(row["seconds"], 6)
        self.assertEqual(row["share"], 0.0)

    def test_swapping_caller_and_listener_changes_the_share(self):
        # aa's buzzes sit in bb's hunt. bb's buzzes sit in aa's silence.
        aa = tag("aa", 0, 5000, [(100.0, 200.0)], buzzes((500, 600, 700)))
        bb = tag("bb", 0, 5000, [(400.0, 900.0)], buzzes((2000, 2100, 2200)))
        forward = pairs._ordered(aa.events, bb, 0.0, 5000.0, False)
        backward = pairs._ordered(bb.events, aa, 0.0, 5000.0, False)
        self.assertEqual(forward["seconds"], 3)
        self.assertEqual(backward["seconds"], 3)
        self.assertEqual(forward["share"], 1.0)
        self.assertEqual(backward["share"], 0.0)
        self.assertNotEqual(forward["share"], backward["share"])


class WindowTests(unittest.TestCase):
    def test_window_drops_both_ends_of_the_shared_grid(self):
        events = buzzes((119, 120, 9880, 9881), hunt=-1)
        kept, last = pairs.kept_seconds(events, 0.0, 10000.0, 0, 10000, False)
        self.assertEqual(last, 10000)
        self.assertEqual(kept, [120, 9880])

    def test_a_shift_onto_the_edge_is_still_counted(self):
        # Grid 0..7199. The buzz at 5400 is kept. A shift of 1800 s lands on second 0.
        # Second 0 would fail the window. The shift must still count it.
        listener = tag("hear", 0, 7200, [(0.0, 100.0)], [])
        self.assertEqual(pairs.count_inside([5400], listener), 0)
        self.assertEqual(pairs.count_inside([0], listener), 1)
        summary = pairs.shift_summary([5400], listener, 0, 7200)
        self.assertEqual(summary["hi"], 1.0)


class ShiftTests(unittest.TestCase):
    def test_known_shifts_on_a_7200_second_grid(self):
        # Hunts cover 0..1500 and 4600..5000. Buzzes at 1000, 1100, 1200.
        # The seven shifts are 1800 through 5400 by 600. Only +3600 lands all three
        # in the second hunt, so the mean is 1/7 and one shift meets the real share.
        listener = tag("hear", 0, 7200, [(0.0, 1500.0), (4600.0, 5000.0)], [])
        seconds = [1000, 1100, 1200]
        self.assertEqual(
            pairs.shift_offsets(7200),
            [1800, 2400, 3000, 3600, 4200, 4800, 5400],
        )
        self.assertEqual(pairs.shift_offsets(3600), [1800])
        # 7000 is not a multiple of 600, so a step back lands between the steps forward.
        # Forward: 1800 through 4800. Backward: 7000 - 1800 = 5200 down to 7000 - 4800 = 2200.
        self.assertEqual(
            pairs.shift_offsets(7000),
            [1800, 2200, 2400, 2800, 3000, 3400, 3600, 4000, 4200, 4600, 4800, 5200],
        )
        self.assertEqual(pairs.shift_offsets(3599), [])
        share, total = pairs.hunt_share(seconds, listener)
        self.assertEqual((share, total), (1.0, 3))
        summary = pairs.shift_summary(seconds, listener, 0, 7200)
        self.assertEqual(summary["n"], 7)
        self.assertTrue(math.isclose(summary["mean"], 1.0 / 7.0))
        self.assertEqual(summary["lo"], 0.0)
        self.assertEqual(summary["hi"], 1.0)
        self.assertEqual(summary["n_ge"], 1)


class PositionTests(unittest.TestCase):
    def test_position_at_zero_at_one_and_undefined(self):
        self.assertEqual(pairs.position(0.0, 0.0, 1.0), 0.0)
        self.assertEqual(pairs.position(1.0, 0.0, 1.0), 1.0)
        self.assertEqual(pairs.position(0.0, 0.0, 0.05), 0.0)
        self.assertIsNone(pairs.position(0.5, 0.96, 1.0))
        self.assertIsNone(pairs.position(0.5, 1.0, 0.90))
        self.assertIsNone(pairs.position(None, 0.0, 1.0))
        self.assertIn("undefined", pairs.format_position("a", "b", None, 0.04))
        self.assertEqual(pairs.format_position("a", "b", 0.0, 1.0), "position a -> b 0.000000")

    def test_made_up_worlds_land_at_zero_and_one(self):
        # Listener grid starts at 0 and runs 20,000 s, with one hunt on 1000..5000.
        # The stranger has one buzz at 102000, halfway along a hunt on 100000..104000.
        # W0 keeps time of day 15600, outside the hunt. W1 maps the halfway point to 3000.
        listener = tag("hear", 0, 20000, [(1000.0, 5000.0)], [])
        stranger = tag("str", 100000, 5000, [(100000.0, 104000.0)], buzzes((102000,)))
        self.assertEqual(list(bench.cue_indices(stranger, listener, "W0", "buzz")), [15600])
        self.assertEqual(list(bench.cue_indices(stranger, listener, "W1", "buzz")), [3000])
        w0, n0 = pairs.placed_share(stranger, listener, "W0")
        w1, n1 = pairs.placed_share(stranger, listener, "W1")
        self.assertEqual((w0, n0), (0.0, 1))
        self.assertEqual((w1, n1), (1.0, 1))
        worlds = pairs.world_summary(listener, ["str"], {"str": stranger})
        self.assertEqual(worlds["w0_mean"], 0.0)
        self.assertEqual(worlds["w0_lo"], 0.0)
        self.assertEqual(worlds["w0_hi"], 0.0)
        self.assertEqual(worlds["w1"], 1.0)
        self.assertEqual(worlds["w1_not_1"], 0)
        self.assertEqual(pairs.position(0.0, worlds["w0_mean"], worlds["w1"]), 0.0)
        self.assertEqual(pairs.position(1.0, worlds["w0_mean"], worlds["w1"]), 1.0)


    def test_worlds_over_three_strangers(self):
        # Same listener: 20,000 s, one hunt on 1000..5000.
        # s1 places one cue by the clock at 15600, outside the hunt: share 0 of 1.
        # s2 places three at 2000, 3000 and 6000: share 2 of 3.
        # s3 has no clock place on the listener's record, so W0 skips it. W1 still places it.
        # The W0 mean is the mean of the two shares, 1/3, not the pooled 2 of 4.
        listener = tag("hear", 0, 20000, [(1000.0, 5000.0)], [])
        s1 = tag("s1", 100000, 5000, [(100000.0, 104000.0)], buzzes((102000,)))
        s2 = tag("s2", 88000, 6000, [(88000.0, 93000.0)], buzzes((88400, 89400, 92400)))
        s3 = tag("s3", 136000, 2000, [(136000.0, 137000.0)], buzzes((136400,)))
        self.assertEqual(list(bench.cue_indices(s2, listener, "W0", "buzz")), [2000, 3000, 6000])
        self.assertEqual(list(bench.cue_indices(s3, listener, "W0", "buzz")), [])
        worlds = pairs.world_summary(listener, ["s1", "s2", "s3"], {"s1": s1, "s2": s2, "s3": s3})
        self.assertEqual((worlds["n"], worlds["skip0"], worlds["skip1"]), (3, 1, 0))
        self.assertTrue(math.isclose(worlds["w0_mean"], 1.0 / 3.0))
        self.assertEqual(worlds["w0_lo"], 0.0)
        self.assertTrue(math.isclose(worlds["w0_hi"], 2.0 / 3.0))
        self.assertEqual((worlds["w1"], worlds["w1_not_1"]), (1.0, 0))


class EncounterTests(unittest.TestCase):
    def test_encounter_mean_is_unweighted_and_keeps_direction(self):
        # aa -> bb is 4/20 inside. bb -> aa is 8/20 inside. The mean is 0.3.
        # Only bb -> aa clears a W0 maximum of 0.3.
        aa = tag(
            "aa", 0, 5001, [(3000.0, 3007.0)],
            buzzes(list(range(200, 204)) + list(range(1000, 1016))),
        )
        bb = tag(
            "bb", 0, 5001, [(200.0, 203.0)],
            buzzes(list(range(3000, 3008)) + list(range(4000, 4012))),
        )
        ends = {"aa": (0.0, 5000.0), "bb": (0.0, 5000.0)}
        owner = {"aa": "enc-mean", "bb": "enc-mean"}
        rows, by_enc, above, _rare, _notes = pairs._analyse(
            [("aa", "bb")], {"aa": aa, "bb": bb}, ends, owner, {},
            flat_worlds(0.3), 0, False,
        )
        found = row_index(rows)
        self.assertEqual(found[("aa", "bb")]["seconds"], 20)
        self.assertEqual(found[("bb", "aa")]["seconds"], 20)
        self.assertTrue(math.isclose(found[("aa", "bb")]["share"], 0.2))
        self.assertTrue(math.isclose(found[("bb", "aa")]["share"], 0.4))
        self.assertTrue(math.isclose(by_enc["enc-mean"], 0.3))
        self.assertEqual(above, ["bb->aa"])

    def test_few_buzzes_drop_only_that_direction(self):
        # aa has 19 buzzes, all in bb's hunt, so that direction is out.
        # bb has 20 buzzes, all in aa's silence, so the encounter mean is 0.
        aa = tag("aa", 0, 5001, [(3000.0, 4500.0)], buzzes(range(200, 219)))
        bb = tag("bb", 0, 5001, [(100.0, 500.0)], buzzes(range(200, 220)))
        ends = {"aa": (0.0, 5000.0), "bb": (0.0, 5000.0)}
        owner = {"aa": "enc-few", "bb": "enc-few"}
        rows, by_enc, above, _rare, _notes = pairs._analyse(
            [("aa", "bb")], {"aa": aa, "bb": bb}, ends, owner, {},
            flat_worlds(0.0), 0, False,
        )
        found = row_index(rows)
        self.assertEqual(found[("aa", "bb")]["seconds"], 19)
        self.assertEqual(found[("aa", "bb")]["share"], 1.0)
        self.assertEqual(found[("bb", "aa")]["seconds"], 20)
        self.assertEqual(found[("bb", "aa")]["share"], 0.0)
        self.assertTrue(math.isclose(by_enc["enc-few"], 0.0))
        self.assertEqual(above, [])

    def test_one_whale_and_too_short_stay_out(self):
        events = buzzes(range(200, 230))
        hunts = [(0.0, 4000.0)]
        whale_a = tag("sw19_253a", 0, 5001, hunts, events)
        whale_b = tag("sw19_253b", 0, 5001, hunts, events)
        short_a = tag("short_a", 0, 2001, hunts, events)
        short_b = tag("short_b", 0, 2001, hunts, events)
        tags = {
            "sw19_253a": whale_a, "sw19_253b": whale_b,
            "short_a": short_a, "short_b": short_b,
        }
        ends = {
            "sw19_253a": (0.0, 5000.0), "sw19_253b": (0.0, 5000.0),
            "short_a": (0.0, 1000.0), "short_b": (0.0, 1000.0),
        }
        owner = {name: "enc-out" for name in tags}
        _rows, by_enc, above, _rare, _notes = pairs._analyse(
            [("sw19_253a", "sw19_253b"), ("short_a", "short_b")],
            tags, ends, owner, {}, flat_worlds(0.0), 0, False,
        )
        self.assertEqual(by_enc, {})
        self.assertEqual(above, [])

    def test_three_readings_and_their_leave_one_out_medians(self):
        clock, med, left = pairs.reading_of({"e1": 0.1, "e2": 0.2, "e3": 0.3})
        self.assertEqual(clock, "Nearer the clock world")
        self.assertTrue(math.isclose(med, 0.2))
        self.assertTrue(math.isclose(left[0][1], 0.25))
        self.assertTrue(math.isclose(left[1][1], 0.2))
        self.assertTrue(math.isclose(left[2][1], 0.15))
        locked, med, left = pairs.reading_of({"h1": 0.7, "h2": 0.8, "h3": 0.9})
        self.assertEqual(locked, "nearer hunts locked by number")
        self.assertTrue(math.isclose(med, 0.8))
        self.assertTrue(math.isclose(left[0][1], 0.85))
        self.assertTrue(math.isclose(left[1][1], 0.8))
        self.assertTrue(math.isclose(left[2][1], 0.75))
        between, med, left = pairs.reading_of({"b1": 0.1, "b2": 0.4, "b3": 0.9})
        self.assertEqual(between, "between, not settled by these encounters")
        self.assertTrue(math.isclose(med, 0.4))
        self.assertTrue(math.isclose(left[0][1], 0.65))
        tied, med, _left = pairs.reading_of({"m1": 0.2, "m2": 0.8})
        self.assertEqual(tied, "between, not settled by these encounters")
        self.assertTrue(math.isclose(med, 0.5))
        single, _med, _left = pairs.reading_of({"only": 0.1})
        self.assertEqual(single, "between, not settled by these encounters")

        lines = "\n".join(pairs.summary_lines("summary", {"e1": 0.1, "e2": 0.2, "e3": 0.3}, [], []))
        self.assertIn("median=0.200000", lines)
        self.assertIn("leave-out e1 median=0.250000", lines)
        self.assertIn("leave-out e2 median=0.200000", lines)
        self.assertIn("leave-out e3 median=0.150000", lines)
        self.assertIn("reading=Nearer the clock world", lines)
        lines = "\n".join(pairs.summary_lines("summary", {"h1": 0.7, "h2": 0.8, "h3": 0.9}, [], []))
        self.assertIn("median=0.800000", lines)
        self.assertIn("leave-out h1 median=0.850000", lines)
        self.assertIn("reading=nearer hunts locked by number", lines)
        lines = "\n".join(pairs.summary_lines("summary", {"b1": 0.1, "b2": 0.4, "b3": 0.9}, [], []))
        self.assertIn("reading=between, not settled by these encounters", lines)
        self.assertIn("leave-out b1 median=0.650000", lines)


class MarkTests(unittest.TestCase):
    def test_marks_for_one_whale_too_short_and_few(self):
        self.assertEqual(
            pairs.one_whale_page("sw19_253b", "sw19_253a"),
            "theories/failed/buzz-cap.md:106-108",
        )
        self.assertEqual(
            pairs.one_whale_page("sw19_253c", "sw19_253b"),
            "experiments/no-catch-no-stay/amendment.md:37",
        )
        self.assertEqual(
            pairs.one_whale_page("sw19_248b", "sw19_248a"),
            "theories/failed/two-tags.md:11-13",
        )
        whale = pairs.pair_marks("sw19_253a", "sw19_253b", 5000.0, 30, 30)
        self.assertEqual(whale, ["one-whale:theories/failed/buzz-cap.md:106-108"])
        short = pairs.pair_marks("aa", "bb", 3599.999, 25, 25)
        self.assertEqual(short, ["too-short"])
        self.assertEqual(pairs.pair_marks("aa", "bb", 3600.0, 25, 25), [])
        few = pairs.pair_marks("gg", "hh", 5000.0, 25, 19)
        self.assertEqual(few, ["few:hh"])
        self.assertEqual(pairs.pair_marks("gg", "hh", 5000.0, 20, 20), [])
        self.assertTrue(pairs.qualifies(False, False, 20, 0.0))
        self.assertFalse(pairs.qualifies(True, False, 20, 1.0))
        self.assertFalse(pairs.qualifies(False, True, 20, 1.0))
        self.assertFalse(pairs.qualifies(False, False, 19, 1.0))
        self.assertFalse(pairs.qualifies(False, False, 20, None))

    def test_above_range_is_strict_and_five_percent_is_strict(self):
        self.assertFalse(pairs.above_range(0.7, 0.7))
        self.assertTrue(pairs.above_range(0.8, 0.7))
        self.assertFalse(pairs.above_range(None, 0.7))
        self.assertTrue(pairs.shifts_under_five(0, 100))
        self.assertTrue(pairs.shifts_under_five(4, 100))
        self.assertFalse(pairs.shifts_under_five(5, 100))
        self.assertFalse(pairs.shifts_under_five(0, 0))
        self.assertFalse(pairs.shifts_under_five(None, 10))

    def test_hunts_touch_on_a_strict_open_end(self):
        class Record:
            def __init__(self, hunts):
                self.hunts = hunts

        self.assertEqual(pairs.hunts_touching(Record([(0.0, 100.0)]), 100.0, 200.0), 0)
        self.assertEqual(pairs.hunts_touching(Record([(0.0, 100.1)]), 100.0, 200.0), 1)
        self.assertEqual(pairs.hunts_touching(Record([(200.0, 300.0)]), 100.0, 200.0), 0)
        self.assertEqual(pairs.hunts_touching(Record([(50.0, 150.0)]), 100.0, 200.0), 1)

    def test_prefix_keeps_3600_and_names_a_shorter_part(self):
        hi, binding, ok = pairs.prefix_of(0.0, 10000.0, 3600.0, None)
        self.assertEqual((hi, binding, ok), (3600.0, True, True))
        _hi, _binding, ok = pairs.prefix_of(0.0, 10000.0, 3599.9, None)
        self.assertFalse(ok)
        hi, binding, ok = pairs.prefix_of(0.0, 8000.0, None, None)
        self.assertEqual((hi, binding, ok), (8000.0, False, True))

        events = buzzes((200, 5000))
        hunts = [(0.0, 7000.0)]
        aa = tag("aa", 0, 8001, hunts, events)
        bb = tag("bb", 0, 8001, hunts, events)
        ends = {"aa": (0.0, 8000.0), "bb": (0.0, 8000.0)}
        owner = {"aa": "enc", "bb": "enc"}
        seen = []

        def worlds_for(name, prefix_end):
            seen.append((name, prefix_end))
            return flat_worlds()(name, prefix_end)

        rows, _by, _above, _rare, notes = pairs._analyse(
            [("aa", "bb")], {"aa": aa, "bb": bb}, ends, owner,
            {"aa": 4000.0}, worlds_for, 0, True,
        )
        self.assertEqual(notes, ["prefix aa bb shared_s=4000.000 cut=True"])
        self.assertTrue(all(row["seconds"] == 1 and row["share"] == 1.0 for row in row_index(rows).values()))
        self.assertEqual(seen, [("bb", 4000.0), ("aa", 4000.0)])

        rows, _by, _above, _rare, notes = pairs._analyse(
            [("aa", "bb")], {"aa": aa, "bb": bb}, ends, owner,
            {"aa": 1000.0}, flat_worlds(), 0, True,
        )
        self.assertEqual(rows, [])
        self.assertEqual(notes, ["no-such-part aa bb"])

    def test_clock_shift_reapplies_the_window(self):
        seconds = list(range(200, 241, 10)) + list(range(2000, 2200, 10))
        self.assertEqual(len(seconds), 25)
        hunts = [(0.0, 4500.0)]
        aa = tag("aa", 0, 5001, hunts, buzzes(seconds))
        bb = tag("bb", 0, 5001, hunts, buzzes(seconds))
        ends = {"aa": (0.0, 5000.0), "bb": (0.0, 5000.0)}
        owner = {"aa": "enc", "bb": "enc"}
        tags = {"aa": aa, "bb": bb}

        def kept(shift):
            rows, _by, _above, _rare, _notes = pairs._analyse(
                [("aa", "bb")], tags, ends, owner, {}, flat_worlds(), shift, False,
            )
            return row_index(rows)[("aa", "bb")]["seconds"]

        self.assertEqual(kept(0), 25)
        self.assertEqual(kept(-300), 20)
        self.assertEqual(kept(300), 25)


class CensusTests(unittest.TestCase):
    def test_census_prints_no_share_and_no_position(self):
        census = {key: 1 for key in pairs.CENSUS_KEYS}
        census["hours"] = 1.5
        census["hmin"] = 1.25
        census["hmax"] = 2.0
        events = buzzes(range(200, 225))
        hunts = [(0.0, 4000.0)]
        specs = {
            "aa": (0.0, 5000.0, events),
            "bb": (0.0, 5000.0, events),
            "cc": (0.0, 1000.0, events),
            "dd": (0.0, 1000.0, events),
            "ee": (0.0, 5000.0, buzzes(range(200, 205))),
            "ff": (0.0, 5000.0, buzzes(range(200, 205))),
            "sw17_182a": (0.0, 5000.0, events),
            "sw17_182b": (0.0, 5000.0, events),
            "sw19_244a": (0.0, 5000.0, events),
            "sw19_245a": (0.0, 5000.0, events),
            "sw19_253a": (0.0, 5000.0, buzzes(range(200, 230))),
            "sw19_253b": (0.0, 5000.0, buzzes(range(200, 230))),
        }
        tags = {}
        ends = {}
        owner = {}
        for name, (t0, t1, ev) in specs.items():
            tags[name] = tag(name, 0, 8, hunts, ev, t0=t0)
            ends[name] = (t0, t1)
            owner[name] = "enc"
        # aa and bb have the same hunts and the same buzzes, so a share printed
        # here would be 1. The census must not print it.
        lines = pairs.census_lines(census, tags, ends, owner)
        blob = "\n".join(lines)
        banned = re.compile(r"\b(share|position|in_hunt|overlap|W0|W1)\b", re.IGNORECASE)
        self.assertIsNone(banned.search(blob))
        self.assertNotIn("1.000000", blob)
        self.assertIn("shared_s=", blob)
        self.assertIn("pair aa bb encounter=enc shared_s=5000.000 hunts=1,1 kept=25,25 marks=none", blob)
        self.assertIn("pair cc dd encounter=enc shared_s=1000.000 hunts=1,1 kept=25,25 marks=too-short", blob)
        self.assertIn("pair ee ff encounter=enc shared_s=5000.000 hunts=1,1 kept=5,5 marks=few:ee,ff", blob)
        self.assertIn("one-whale:theories/failed/buzz-cap.md:106-108", blob)
        self.assertIn("clock-fault:norway-attachment", blob)
        self.assertIn("clock-fault:norway-minutes-apart", blob)
        self.assertIn("exposure-before-cut", blob)
        self.assertTrue(blob.startswith("census "))


if __name__ == "__main__":
    unittest.main()
