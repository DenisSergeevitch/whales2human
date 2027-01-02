import unittest
from collections import Counter
from io import BytesIO
from unittest.mock import patch

import benchmark as b
from cohort import (
    HASH_SCALE as Q,
    TICKS as S,
    BenchmarkError, Day, coverage_passes, draw, outcome, phase,
    read_metadata_and_series, select, select_days,
)
from example_forecast import predict


class BenchmarkTests(unittest.TestCase):
    def test_source_join_dedup_and_grouping(self) -> None:
        tags = BytesIO(b'"tag" "location" "year" "sex" "duration" "nclicks" "crate" "ddc"\n'
                       b'1 "xx00_060a" "A" 2000 "F" 1 1 1 1\n'
                       b'2 "xx00_060b" "A" 2000 "F" 1 1 1 1\n'
                       b'3 "xx00_060c" "Dominica" 2000 "F" 1 1 1 1\n')
        cues = BytesIO(b'"sss" "tag" "z"\n'
                       b'1 1.0 "xx00_060a" NA\n2 1.00 "xx00_060a" 99\n'
                       b'3 2 "xx00_060b" 99\n4 3 "xx00_060c" 99\n5 4 "xx00_060d" 99\n')
        meta, series = read_metadata_and_series(cues, tags)
        self.assertEqual(series, {b"xx00_060a": [S], b"xx00_060b": [2*S]})
        self.assertEqual(meta[b"xx00_060a"].day.isoformat(), "2000-02-29")
        days = select_days(meta, series)
        self.assertEqual([(d.day, d.site, d.eligible) for d in days], [("D001", "R01", False)])

    def test_anchor_spacing_thresholds_and_shared_gate(self) -> None:
        anchors = list(select(b"test", [i*S for i in range(90)]))
        self.assertEqual([(a.t, a.p2) for a in anchors], [(i*S, 2*S) for i in (6, 36, 66)])
        self.assertEqual(anchors[0].u, 0xE5CD79469F056CAC)
        self.assertEqual(draw(b"dummy", b"test", 1), 0x7E2E01D2B91DDB20)
        for dt in (3*S//10, 3*S//2):
            self.assertEqual(len(list(select(b"test", [i*dt for i in range(7)]))), 1)
        edge = [0, 85*S//100, 185*S//100, 285*S//100, 385*S//100, 485*S//100, 6*S]
        self.assertTrue(list(select(b"test", edge)))
        self.assertFalse(list(select(b"test", edge[:-1] + [6*S+1])))
        days = [Day(str(i), "R1" if i < 14 else "R2", [anchors[0]]*30, 8) for i in range(20)]
        self.assertTrue(all(d.eligible for d in days))
        self.assertFalse(days[0]._replace(lower=7).eligible)
        self.assertTrue(coverage_passes(days))
        self.assertFalse(coverage_passes(days[:-1]))
        self.assertFalse(coverage_passes([d._replace(site="R1") for d in days]))

    def test_phase_and_strict_target_endpoints(self) -> None:
        lattice = [i*S for i in range(90)]
        anchor = next(select(b"test", lattice))
        for h in (0, 5, 10):
            off, num, den = phase(anchor, h)
            self.assertEqual(outcome(lattice, anchor.t, off, den)[0], num/den)
        off, num, den = phase(anchor._replace(u=0), 5)
        self.assertEqual(num, den)
        for add, want in (([S//10], (0.1, 0)), ([S//10+1], (0.1000000000001, 1)),
                          ([S], (1, 10)), ([], (1, 10)), ([S-1], (0.9999999999999, 9))):
            self.assertEqual(outcome([11*S, *(11*S+d for d in add)], 6*S, off, den), want)
        self.assertEqual(b.bins(S, S//20, Q//4, 1, 1, Q//2),
                         ((1, 1), (1, 1, 1), (1, 1, 3), (1, 1, 2), (3,)))

    def test_custom_path_seals_forecasts_before_outcomes(self) -> None:
        # Freeze the same anchors; change hidden or target rows without altering pre-anchor history.
        past = [i*S for i in range(7)]
        anchor = next(select(b"test", past))
        days = [Day("D1", "R1", [anchor, anchor._replace(u=0)], 1),
                Day("D2", "R2", [anchor, anchor._replace(u=0)], 1)]
        original = b.outcome
        predictions: list[float] = []

        def forecast(history: b.History) -> float:
            self.assertEqual(history._fields, ("intervals_s", "period_s", "delay_s", "u", "f"))
            self.assertEqual(history.intervals_s, (1.0,) * 6)
            predictions.append(predict(history))
            return predictions[-1]

        def check_outcome(times: list[int], t: int, off: int, den: int) -> tuple[float, int]:
            self.assertEqual(len(predictions), 12)
            return original(times, t, off, den)

        with patch.object(b, "outcome", side_effect=check_outcome):
            first, _ = b.score(days, {b"test": past + [7*S, 8*S, 10*S, 12*S]}, forecast)
            reference = predictions.copy()
            predictions.clear()
            second, _ = b.score(days, {b"test": past + [8*S+1, 10*S, 11*S+S//2]}, forecast)
        self.assertEqual(predictions, reference)
        self.assertTrue(any(x.daily.sums["a"] != y.daily.sums["a"] for x, y in zip(first, second, strict=True)))
        self.assertEqual([x.daily.sums["a_f_gap"] for x in first], [x.daily.sums["a_f_gap"] for x in second])
        for bad in (float("nan"), float("inf"), -1.0, 1.1, True):
            with self.assertRaises(BenchmarkError):
                b.freeze_points(days, lambda _, value=bad: value)

    def test_two_stage_distribution_and_held_region(self) -> None:
        a, c = b.bins(2*S, 0, 0, 1, 1, 0), b.bins(S, 0, 0, 1, 2, 0)
        model = b.fit([Counter({(a, 0): 100, (c, 10): 100})])
        self.assertEqual(tuple(p[0] for p in model.predict(a)), (.5, .75, .875, .875, .875, .75))
        self.assertEqual(b.brier((0.0,)*10, 9), (0.1, 1.0))
        self.assertEqual(b.brier((0.0,)*10, 10), (0.0, 0.0))
        days = [Day("D1", "R1", [], 0), Day("D2", "R2", [], 0), Day("D3", "R1", [], 0)]
        cells = {"D1": Counter({(a, 0): 1}), "D2": Counter({(a, 10): 3}), "D3": Counter({(a, 9): 1})}
        rows = b.distribution_rows(5, days, cells)
        self.assertEqual([r.daily.sums["H"] for r in rows[:2]], [1.0, .1])
        cells["D1"] = Counter({(a, 10): 1})  # Changes R2's fit, not the fit used for D3 in R1.
        changed = b.distribution_rows(5, days, cells)
        self.assertEqual(rows[1], changed[1])
        self.assertNotEqual(rows[2].daily.sums["H"], changed[2].daily.sums["H"])

    def test_triangle_uses_day_weights_not_pooled_anchor_weights(self) -> None:
        rows = [b.Daily("D1", "R1", 1, 0, dict(f=.5, a=0, m=.5, a_f_gap=.5)),
                b.Daily("D2", "R1", 3, 0, dict(f=0, a=.75, m=0, a_f_gap=.75))]
        g = b.group(rows, (("m", "f"), ("f", "a"), ("a", "m")))
        proof = b.substitution(g)
        self.assertEqual(proof["mean_abs_a_minus_f"], .375)
        self.assertEqual(proof["observed_mae_f_minus_a"], .125)
        self.assertEqual(proof["min_mae_a_minus_m"], -.375)
        rows[0] = rows[0]._replace(sums=dict(f=.5, a=.5, m=.5, a_f_gap=.5))
        rows[1] = rows[1]._replace(sums=dict(f=0, a=3, m=0, a_f_gap=.75))
        with self.assertRaisesRegex(BenchmarkError, "weighted triangle bound failed"):
            b.substitution(b.group(rows, (("m", "f"), ("f", "a"), ("a", "m"))))


if __name__ == "__main__":
    unittest.main()
