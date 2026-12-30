"""Reconcile the two implementations at source locators, not just totals."""

import sys
import unittest
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit
import challenge
import check
import follow


class Replay(unittest.TestCase):
    def test_gates(self):
        omit = [2, 7, 1]
        self.assertTrue(audit.passes(40, 3, 5, omit))
        self.assertFalse(audit.passes(39, 3, 5, omit))
        self.assertFalse(audit.passes(40, 2, 5, omit))
        self.assertFalse(audit.passes(40, 3, 4.99, omit))
        self.assertFalse(audit.passes(40, 3, 5, [2, 0, 12]))
        self.assertFalse(audit.passes(40, 3, 5, [2, None, 12]))

    def test_locs(self):
        data = check.groups()
        primary = audit.load()
        self.assertEqual(len(primary), len(data))
        seen = set()
        n = 0
        for key, rows in primary.items():
            table, day, wave, file, start, ref = key
            other = (
                day,
                wave,
                file,
                start,
                "zero-" if table == "zero" else "",
                audit.BUOYS.index(ref),
            )
            source = data[other]
            self.assertEqual(
                [(x.line, x.tid, x.t, x.tau) for x in rows],
                [
                    (
                        r.line,
                        r.track,
                        r.t * 250,
                        tuple(None if v is None else 250 * v for v in r.tau),
                    )
                    for r in sorted(source)
                ],
            )
            stats = Counter()
            pairs = list(check.segment(other, source, stats))
            counts, ts = audit.segment(key, rows)
            for tol in audit.TOL:
                for sensor in range(4):
                    self.assertIn((tol, sensor), stats)
                    self.assertEqual(stats[tol, sensor], counts[tol, sensor])
                self.assertEqual(stats[tol, "best"], counts[tol, "best"])
                self.assertEqual(stats[tol, "ref"], counts[tol, "current"])
            self.assertEqual(len(ts), len(pairs))
            self.assertEqual(len(pairs), len({p.lines for p in pairs}))
            lookup = {p.lines: p for p in pairs}
            offsets = dict(zip(rows, audit.histories(rows), strict=True))
            trains = defaultdict(list)
            for x in rows:
                trains[x.tid].append(x)
            for t in ts:
                p = lookup.pop((t.a.line, t.b.line))
                self.assertNotIn((table, p.lines), seen)
                seen.add((table, p.lines))
                v = challenge.view(t, offsets[t.a], offsets[t.b])
                self.assertEqual((t.a.tid, t.b.tid, t.c.j), p.key[1:])
                self.assertEqual(
                    (t.c.shift, t.c.miss, t.c.near, t.c.tie, t.c.reverse),
                    (p.shift * 250, p.miss, p.near, p.tie, p.reverse),
                )
                self.assertEqual(v.forecast, p.proj * 250)
                self.assertEqual(v.donors, p.donors)
                seq = trains[t.b.tid]
                pace, wait = follow.timing(seq, seq.index(t.b))
                self.assertEqual(pace, p.pace * 250)
                self.assertEqual(wait, None if p.wait is None else p.wait * 250)
                expected = (
                    "end"
                    if p.wait is None
                    else "late"
                    if p.wait > 8000
                    else (p.wait - p.pace) * 250
                )
                self.assertEqual(follow.next_error(seq, seq.index(t.b)), expected)
            self.assertFalse(lookup)
            n += len(ts)
        self.assertEqual(n, 271)


if __name__ == "__main__":
    unittest.main()
