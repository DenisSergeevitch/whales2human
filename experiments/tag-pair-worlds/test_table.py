"""Made-up lines for the pair-world tables. These tests do not read the extract."""

import sys
import unittest
from pathlib import Path

# python -I does not put the script directory on sys.path.
_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

import table


def ordered(caller, listener, kept, share, shifts, n_ge):
    if shifts == 0:
        mean = lo = hi = n_text = "none"
    else:
        mean, lo, hi = "0.100000", "0.000000", "0.200000"
        n_text = str(n_ge)
    return (
        f"ordered {caller} -> {listener} kept={kept} in_hunt={share} "
        f"shifts={shifts} shift_mean={mean} shift_min={lo} shift_max={hi} "
        f"shifts_at_or_above={n_text}"
    )


def worlds(name, w0_max, prefix=False):
    bit = " prefix" if prefix else ""
    return (
        f"worlds {name}{bit} strangers=4 skip_w0=0 skip_w1=0 "
        f"w0_mean=0.200000 w0_min=0.100000 w0_max={w0_max} "
        f"w1=1.000000 w1_not_1=0"
    )


def summary(name):
    header = "summary" if name == "main" else f"{name} summary"
    return [
        header,
        "encounter aa mean=0.666667",
        "median=0.666667",
        "leave-out aa median=none",
        "reading=between, not settled by these encounters",
        "above_w0=1 bb->aa",
        "shifts_under_5pct=1 bb->aa",
        "encounters_kept=1",
    ]


def sample():
    """Two census pairs. aa/bb keeps one direction. cc/dd abstains."""
    lines = [
        "census rows=1 rc=1 buzz=1 tags=4 ge50=4 dates=1 years=1 "
        "hours=1.00 hmin=1.00 hmax=1.00 pairs=2 components=2 qualifying=1 "
        "hunts=1 buzz_in=1 buzz_out=0",
        "pair aa bb encounter=aa shared_s=10000.000 hunts=2,3 kept=40,50 marks=none",
        "pair cc dd encounter=cc shared_s=1000.000 hunts=1,1 kept=5,5 "
        "marks=one-whale:made-up.md:1,too-short",
        "",
    ]
    lines += _reading("main")
    lines += [
        "T-5655 Rf, nominal p <= .05, a planted silence, of 1000 made-up studies",
        "one cue in ten, 7 encounters: W0 141, W1 291",
        "encounters_with_a_kept_pair=1",
        "this count 1 is not a size T-5655 ran; it sits outside both; "
        "the nearer size is 7 and the other size on that page is 10",
        "",
    ]
    for name in ("clock=-300", "clock=+300", "sonar"):
        lines.append(name)
        lines += _reading(name)
    return "\n".join(lines) + "\n"


def _reading(name):
    sonar = name == "sonar"
    lines = []
    if sonar:
        lines.append("prefix aa bb shared_s=8000.000 cut=True")
        lines.append("no-such-part cc dd")
    # aa -> bb is undefined, so it stays out of the mean and out of both counts.
    lines.append(ordered("aa", "bb", 40, "0.900000", 0, None))
    if name == "main":
        lines.append(worlds("bb", "0.300000"))
    elif sonar:
        lines.append(worlds("bb", "0.300000", prefix=True))
    # bb -> aa is above its listener's maximum and has 0 of 10 shifts at or above.
    lines.append(ordered("bb", "aa", 50, "0.800000", 10, 0))
    if name == "main":
        lines.append(worlds("aa", "0.500000"))
    elif sonar:
        lines.append(worlds("aa", "0.500000", prefix=True))
    lines.append("position aa -> bb undefined denominator=0.022235")
    lines.append("position bb -> aa 0.666667")
    if not sonar:
        lines.append(ordered("cc", "dd", 5, "1.000000", 0, None))
        if name == "main":
            lines.append(worlds("dd", "1.000000"))
        lines.append(ordered("dd", "cc", 5, "1.000000", 0, None))
        if name == "main":
            lines.append(worlds("cc", "1.000000"))
        lines.append("position cc -> dd 1.000000")
        lines.append("position dd -> cc 1.000000")
    if name == "main":
        lines.append("encounter cc abstain")
    lines += summary(name)
    return lines


def status(**overrides):
    base = {
        "sw05_199c": "-0.100000",
        "sw17_182a": "-0.100000",
        "sw17_186b": "-0.100000",
        "sw19_241a": "0.600000",
        "sw19_244a": "-0.100000",
        "sw19_253c": None,
        "sw19_254a": "-0.100000",
        "sw19_259b": "-0.100000",
    }
    base.update(overrides)
    return base


def facts(above):
    found = {}
    for key in ("sw19_241a->sw19_241b", "sw19_241b->sw19_241a"):
        share = "0.900000" if key in above else "0.400000"
        found[key] = (share, "0.800000")
    for key in above:
        found.setdefault(key, ("0.900000", "0.800000"))
    return found


class ParserTests(unittest.TestCase):
    def test_parser_reads_the_kept_share_and_the_world(self):
        doc = table.parse(sample())
        row = doc.readings["main"].by_key()["bb->aa"]
        self.assertEqual(row.kept, 50)
        self.assertEqual(row.share, "0.800000")
        self.assertEqual(row.worlds.w0_max, "0.500000")
        self.assertEqual(table.recovered_inside(row.kept, row.share), 40)
        self.assertEqual(row.position, "0.666667")
        undef = doc.readings["main"].by_key()["aa->bb"]
        self.assertEqual(undef.position, "undefined")
        self.assertEqual(undef.denominator, "0.022235")
        self.assertEqual(doc.readings["main"].abstain, ["cc"])
        self.assertEqual(doc.readings["main"].label,
                         "between, not settled by these encounters")
        self.assertEqual(doc.census[0], ("rows", "1"))
        self.assertTrue(any(line.startswith("T-5655") for line in doc.t5655))
        # The clock reading has no worlds of its own and still parses.
        self.assertIsNone(doc.readings["clock=-300"].by_key()["bb->aa"].worlds)
        self.assertEqual(table.rank_cell(0, 10), "1/11 = 0.090909")

    def test_missing_ordered_pair(self):
        broken = sample().replace(ordered("bb", "aa", 50, "0.800000", 10, 0) + "\n", "", 1)
        with self.assertRaises(SystemExit) as caught:
            table.parse(broken)
        self.assertIn("missing pair", str(caught.exception))

    def test_missing_reading(self):
        broken = sample().replace("clock=+300\n", "")
        with self.assertRaises(SystemExit) as caught:
            table.parse(broken)
        self.assertIn("missing reading", str(caught.exception))

    def test_missing_encounter(self):
        broken = sample().replace("encounter aa mean=0.666667\n", "", 1)
        with self.assertRaises(SystemExit) as caught:
            table.parse(broken)
        self.assertIn("missing encounter", str(caught.exception))


class VerdictTests(unittest.TestCase):
    def verdict(self, name, **overrides):
        above = overrides.pop("above", list(table.NAMED_ABOVE))
        reading = overrides.pop("reading", "Nearer the clock world")
        rows = table.judge(status(**overrides), reading, above, facts(above))
        found = [row for row in rows if row["quote"].startswith(f"`{name}`")]
        self.assertEqual(len(found), 1)
        return found[0]["verdict"]

    def test_under_call_is_right_when_the_mean_is_under(self):
        self.assertEqual(self.verdict("sw05_199c"), "right")

    def test_under_call_is_wrong_when_the_mean_is_over(self):
        self.assertEqual(
            self.verdict("sw05_199c", sw05_199c="0.900000"),
            "wrong",
        )

    def test_over_call_is_right_when_the_mean_is_over(self):
        self.assertEqual(self.verdict("sw19_241a"), "right")

    def test_over_call_is_wrong_when_the_mean_is_under(self):
        self.assertEqual(
            self.verdict("sw19_241a", sw19_241a="-0.200000"),
            "wrong",
        )

    def test_exact_half_cannot_be_told(self):
        self.assertEqual(
            self.verdict("sw19_244a", sw19_244a="0.500000"),
            "cannot be told",
        )

    def test_abstain_is_right_when_the_encounter_abstains(self):
        self.assertEqual(self.verdict("sw19_253c"), "right")

    def test_abstain_is_wrong_when_the_encounter_has_a_mean(self):
        self.assertEqual(
            self.verdict("sw19_253c", sw19_253c="0.100000"),
            "wrong",
        )

    def test_a_called_side_cannot_be_told_when_the_encounter_abstains(self):
        self.assertEqual(
            self.verdict("sw19_259b", sw19_259b=None),
            "cannot be told",
        )

    def test_summary_is_right_when_the_reading_matches(self):
        rows = table.judge(status(), "Nearer the clock world", list(table.NAMED_ABOVE),
                           facts(list(table.NAMED_ABOVE)))
        summary = [row for row in rows if row["quote"] == table.SUMMARY_CALL][0]
        self.assertEqual(summary["verdict"], "right")

    def test_summary_is_wrong_when_the_reading_does_not_match(self):
        rows = table.judge(
            status(), "between, not settled by these encounters",
            list(table.NAMED_ABOVE), facts(list(table.NAMED_ABOVE)),
        )
        summary = [row for row in rows if row["quote"] == table.SUMMARY_CALL][0]
        self.assertEqual(summary["verdict"], "wrong")

    def test_above_range_is_right_only_for_the_named_pairs(self):
        above = list(table.NAMED_ABOVE)
        rows = table.judge(status(), "Nearer the clock world", above, facts(above))
        found = [row for row in rows if row["quote"] == table.ABOVE_QUOTE][0]
        self.assertEqual(found["verdict"], "right")

    def test_above_range_is_wrong_when_a_named_pair_is_not_above(self):
        above = ["sw19_245a->sw19_244a"]
        rows = table.judge(status(), "Nearer the clock world", above, facts(above))
        found = [row for row in rows if row["quote"] == table.ABOVE_QUOTE][0]
        self.assertEqual(found["verdict"], "wrong")

    def test_above_range_is_wrong_when_an_extra_pair_is_above(self):
        above = list(table.NAMED_ABOVE) + ["sw19_259a->sw19_259b"]
        rows = table.judge(status(), "Nearer the clock world", above, facts(above))
        found = [row for row in rows if row["quote"] == table.ABOVE_QUOTE][0]
        self.assertEqual(found["verdict"], "wrong")


class RankTests(unittest.TestCase):
    def test_zero_of_seventeen_is_one_of_eighteen(self):
        self.assertEqual(table.rank_parts(0, 17), (1, 18))
        self.assertEqual(table.rank_cell(0, 17), "1/18 = 0.055556")
        # The plan's count is under 5%. The rank is not.
        self.assertEqual(table.five_cell(0, 17), ("yes", "no"))
        self.assertTrue(table.plan_under_five(0, 17))
        self.assertFalse(table.rank_under_five(0, 17))

    def test_zero_of_a_hundred_and_twenty_is_under_five_percent_either_way(self):
        self.assertEqual(table.rank_parts(0, 120), (1, 121))
        self.assertEqual(table.five_cell(0, 120), ("yes", "yes"))

    def test_no_shift_is_not_in_either_count(self):
        self.assertIsNone(table.rank_parts(None, 0))
        self.assertEqual(table.five_cell(None, 0), ("no shift", "no shift"))
        self.assertFalse(table.plan_under_five(None, 0))

    def test_inside_count_is_the_nearest_integer(self):
        self.assertEqual(table.recovered_inside(208, "0.783654"), 163)
        self.assertEqual(table.recovered_inside(4, "0.500000"), 2)

    def test_sides_of_one_half(self):
        groups = table.side_counts([
            ("a", "-0.007150"),
            ("b", "0.567601"),
            ("c", "0.500000"),
            ("d", "0.839818"),
        ])
        self.assertEqual(groups["under"], ["a"])
        self.assertEqual(groups["over"], ["b", "d"])
        self.assertEqual(groups["equal"], ["c"])
        self.assertTrue(table.crosses("0.443739", "0.549890"))
        self.assertFalse(table.crosses("0.550752", "0.600000"))
        self.assertFalse(table.crosses("undefined", "0.600000"))


if __name__ == "__main__":
    unittest.main()
