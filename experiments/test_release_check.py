"""Small boundary tests, plus an optional regression on the pinned S01 input."""
from decimal import Decimal
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import release_check as r

t = r.bounds.original()
S01 = Path(sys.argv.pop()) if len(sys.argv) == 2 and sys.argv[1].endswith(".csv") else None


class ReleaseTests(unittest.TestCase):
    def call(self, row, tag, start, duration):
        return t.Call(row, tag+"001", True, Decimal(start), (Decimal(duration),))

    def test_end_must_be_strictly_earlier(self):
        for tag, cutoff in r.FLAGS.items():
            for margin in (0, 30):
                start = cutoff-margin-1
                self.assertTrue(r.keep(self.call(1, tag, start, "0.9999999"), margin))
                self.assertFalse(r.keep(self.call(1, tag, start, "1"), margin))
                self.assertFalse(r.keep(self.call(1, tag, start, "1.1"), margin))

    def test_different_deployments_keep_their_own_clocks(self):
        for tag in ("sw090a", "sw103a"):
            self.assertTrue(r.keep(self.call(1, tag, 40000, "1"), 30))
        self.assertTrue(r.keep(self.call(1, "sw106b", 30900, "1"), 0))
        self.assertFalse(r.keep(self.call(1, "sw106a", 30900, "1"), 0))

    def test_both_arms_and_intervening_mark(self):
        a, b, c, u, v = [self.call(i, "sw106a", i, "0.5") for i in range(5)]
        pair = (t.Transition(a, c, (b,), "none", 0), t.Transition(u, v, (), "none", 0))
        self.assertTrue(r.unaffected(pair, {10}))
        for i in range(5):
            self.assertFalse(r.unaffected(pair, {i}))

    @unittest.skipIf(S01 is None, "pass the pinned CSV for the full check")
    def test_published_sample(self):
        out = r.run(S01)
        self.assertEqual(out["original"]["primary"]["counts"], [172, 151, 146, 96])
        for key, n, focal in (("flag", 56, 24), ("early", 59, 25)):
            result = out[key]
            self.assertEqual(result["removed"], {"sw106a": n})
            self.assertEqual(result["removed_role1"], focal)
            self.assertEqual(result["affected"], [(3212, 3214, 3210, 3211)])
            for policy, counts, tail, size in [
                    ("fixed", [171, 150, 146, 95], 40, 105),
                    ("reselected", [176, 155, 148, 97], 20, 107)]:
                arm = result[policy]
                self.assertEqual(arm["primary"]["counts"], counts)
                self.assertEqual(arm["primary"]["tail"], [tail, 64])
                self.assertEqual(arm["matching"]["free"]["pairs"], size)
            trimmed = [x for x in t.read(S01) if r.keep(x, 0 if key == "flag" else 30)]
            pairs = t.match(r.bounds.screen(t, trimmed)[0])
            winners = [(y.a.row, y.c.row) for x, y in pairs
                       if x.a.tag == "sw106b" and x.repeat > y.repeat]
            self.assertEqual(winners, [(3273, 3275)]*3)


if __name__ == "__main__":
    unittest.main()
