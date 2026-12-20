"""Boundary and pairing tests. No data files required."""
import unittest
from decimal import Decimal as D

from alternating_voices import Call, Window, label, link, measure, partition, visible


def pulse_row(*pulses):
    r = {f"IPI{i}": "" for i in range(1, 41)}
    r.update({f"IPI{i}": str(x) for i, x in enumerate(pulses, 1)})
    return r


class VoiceTests(unittest.TestCase):
    def test_partition_controls(self):
        for name, pattern in (("ABAB", "2323"), ("AABB", "2233"), ("ABBA", "2332")):
            self.assertEqual(partition(tuple(map(D, pattern))), name)
        self.assertEqual(label(tuple(map(D, "2222"))), "unresolved")

    def test_threshold_edges(self):
        self.assertEqual(label(tuple(map(D, ["2", "3", "2.05", "3.05"]))), "supported")
        self.assertEqual(label(tuple(map(D, ["2", "2.10", "2", "2.10"]))), "unresolved")
        self.assertEqual(label(tuple(map(D, ["2", "3", "2.10", "3"]))), "unresolved")
        self.assertEqual(label(tuple(map(D, ["2", "3", "2.10001", "3"]))), "discordant")

    def test_missing_and_invalid_measurements(self):
        self.assertEqual(measure(pulse_row(0, 65535, "NaN", "", 2, 3)), (None, None))
        self.assertEqual(measure(pulse_row(2, 0, 2, 2)), (D(2), None))
        self.assertEqual(measure(pulse_row(2, 2, 2, 3, 3, 3)), (D("2.5"), D(2)))

    def test_first_three_quality(self):
        self.assertEqual(measure(pulse_row("2.30", 2, "2.1"))[1], D("2.1"))
        self.assertIsNone(measure(pulse_row("2.30001", 2, "2.1"))[1])
        self.assertIsNone(measure(pulse_row("7.1", 7, 7))[1])

    def test_full_interval_match_is_required(self):
        calls = tuple(Call(i, i % 2 + 1, D(i), (D(".1"), D(".2"))) for i in range(4))
        w = Window("x", calls, ())
        index = {("x", c.start): [dict(pulse_row(2, 2, 2), nClicks="3", ICI1=".1", ICI2=".2")]
                 for c in calls}
        self.assertEqual(link(w, index)[0], "linked")
        index["x", 2][0]["ICI2"] = ".21"
        self.assertEqual(link(w, index)[0], "intervals")
        index["x", 2] *= 2
        self.assertEqual(link(w, index)[0], "multiple")
        del index["x", 1]
        self.assertEqual(link(w, index)[0], "missing")

    def test_history_uses_only_visible_marks(self):
        for last, expected in ((".3", False), (".30001", True)):
            c = Call(1, 2, D("1"), (D(".4"), D(".5"), D(last)))
            self.assertEqual(visible(c, D(2), D("2.2")), expected)
        self.assertFalse(visible(Call(1, 2, D(1), (D("1.3"),)), D(2), D("2.2")))


if __name__ == "__main__":
    unittest.main()
