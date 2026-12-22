"""Offline unit tests and optional truncation audit on actual forecasts."""
import sys
import unittest
from collections import Counter
from copy import copy
from dataclasses import replace
from decimal import Decimal as D
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check
import events
import score
from inputs import DEV, LATER


def call(line, time, role=2):
    t = D(time)
    return events.Call(line, "rec", role, t, (t, t+D(".1"), t+D(".25")),
                       (D(".1"), D(".15")), True, None)


def prefix(calls, track, end):
    rows = []
    for c in calls:
        if c.time <= end:
            marks = tuple(t for t in c.marks if t <= end)
            rows.append(replace(c, marks=marks, gaps=c.gaps[:len(marks)-1],
                                complete=False, pulse=None))
    tr = copy(track)
    tr.data = tr.data[:int(tr.fs*end)+1]
    return list(events.issue(rows, tr, Counter()))


class Cadence(unittest.TestCase):
    def setUp(self):
        self.tr = events.Track.__new__(events.Track)
        self.tr.fs = D(10)
        self.tr.data = np.zeros((500, 4))
        self.calls = [call(2, 20), call(3, 24), call(4, "28.6")]

    def test_windows_and_truncation(self):
        issued = prefix(self.calls, self.tr, D("29.6"))
        self.assertEqual(len(issued), 1)
        self.assertTrue(issued[0].beat)
        self.tr.data[297:] = np.nan
        self.calls += [call(5, "29.61", 1)]
        self.assertEqual(issued[0].x, next(events.issue(self.calls, self.tr, Counter())).x)
        self.assertIsNone(self.tr.target(D("30.6")))
        self.calls[2] = call(4, "28.6001")
        self.assertFalse(next(events.issue(self.calls, self.tr, Counter())).beat)

    def test_competing_click_including_boundary(self):
        for time, n in [("28.855", 0), ("28.8551", 1)]:
            rows = self.calls + [call(5, time, 1)]
            self.assertEqual(len(list(events.issue(rows, self.tr, Counter()))), n)

    def test_rec_and_role(self):
        for changes in (dict(rec="other"), dict(role=3), dict(role=1)):
            rows = self.calls[:2]+[replace(self.calls[-1], **changes)]
            self.assertFalse(list(events.issue(rows, self.tr, Counter())))

    def test_path_at_wrap_and_half_ticks(self):
        self.tr.fs = D("12.5")
        a = self.tr.data
        a[25:51, 0] = np.deg2rad(np.mod(np.linspace(178, 188, 26)+180, 360)-180)
        self.assertAlmostEqual(self.tr.target(D("2.001")), np.log1p(5))
        self.assertAlmostEqual(check.path(a[25:51]), np.log1p(5))

    def test_no_group_leak(self):
        rng = np.random.default_rng(42)
        rows = [score.Row(t, "", 2, (), True, {},
                          {"main": (rng.normal(size=18), float(rng.normal()))})
                for t in DEV+LATER for _ in range(3)]
        _, ref = score.predict(rows, later=True)
        for row in rows:
            if row.tag == "114b" or row.tag in LATER:
                row.versions["main"] = (row.versions["main"][0], 1000)
        targets, changed = score.predict(rows, later=True)
        ix = [i for i, row in enumerate(targets) if row.tag in ("100b", "133a", "134a")]
        np.testing.assert_array_equal(changed[ix, 1:], ref[ix, 1:])


def replay(root):
    tags = DEV+LATER
    data = events.read(root, tags)
    for tag in tags:
        track = events.load_track(root, tag)
        n = 0
        for item in events.issue(data[tag], track, Counter()):
            cutoff = item.triple[-1].time+1
            previous = prefix(data[tag], track, cutoff)
            other = previous[-1]
            fields = lambda x: (tuple(a.line for a in x.triple), x.beat, x.x, x.own, x.close, x.disjoint)
            if fields(item) != fields(other):
                raise ValueError(f"Truncation changed decision on {tag} at {cutoff}")
            n += 1
        print(tag, n, "unchanged decisions after removing later marks and sensor samples", flush=True)


if __name__ == "__main__":
    if len(sys.argv) == 2 and not sys.argv[1].startswith("-"):
        replay(Path(sys.argv[1]))
    else:
        unittest.main()
