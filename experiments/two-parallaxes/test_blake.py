"""Run with python3 -ISB test_blake.py. No audio, network, PR code or project packages."""

import contextlib
import csv
import io
import math
import random
import subprocess
import sys
import tempfile
import unittest
from itertools import product
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import certificate as c
import geometry as geo
import parallax as p
import summary
import witness
import check_lean
import delays

ROOT = Path(__file__).resolve().parent

PICKS = geo.load_picks(ROOT / "lags.csv")


class FirstArrivals(unittest.TestCase):
    def test_stations_and_strict_thresholds(self):
        # P and Q trade places between cases. Compute thresholds from the archived picks.
        for case, p_id, q_id, upper, lower in [
            (9, 705, 384, F(184463, 5800), F(-194)),
            (18, 384, 705, F(178571, 5800), F(-2629, 16)),
        ]:
            clock = delays.clock(PICKS, case)
            self.assertEqual((clock.p, clock.q), (p_id, q_id))
            self.assertEqual((clock.upper, clock.lower), (upper, lower))
            eps = F(1, 10**9)
            self.assertEqual(clock.scores(upper, lower), (15, 15))
            self.assertTrue(clock.passes(upper - eps, lower + eps))
            self.assertFalse(clock.passes(upper, 0))
            self.assertFalse(clock.passes(0, lower))
            self.assertFalse(clock.passes(upper + eps, 0))
            self.assertFalse(clock.passes(0, lower - eps))

    def test_independent_common_shifts(self):
        for case in c.GAPS:
            clock = delays.clock(PICKS, case)
            for shifts in [(0, 0), (40, 60), (F(8001, 4), F(3, 16))]:
                p, q = shifts
                self.assertEqual(
                    clock.measured({clock.p: (p, p), clock.q: (q, q)}), clock.scores(0, 0)
                )
                self.assertEqual(
                    clock.measured({clock.p: (p + 40, p + 10), clock.q: (q + 2, q + 7)}),
                    clock.scores(30, -5),
                )
            self.assertTrue(clock.passes(30, -5))
            self.assertFalse(clock.passes(40, 0))
            self.assertFalse(clock.passes(0, -200))

    def test_original_rectangle_and_pick_budget(self):
        for case in c.GAPS:
            clock = delays.clock(PICKS, case)
            ab, ba = clock.scores(25, -25)
            self.assertEqual(min(ab, ba), p.matched(PICKS, case)[1])
            self.assertEqual(ba, c.long_gap(case))
            # Start with the two individual delays, pick-error signs and 64-tick
            # gap extremes. The old allowance must not be charged a second time.
            z = F(438213 if case == 9 else 422896, 10**6)
            gaps = c.GAPS[case]
            for ap, bp, aq, bq in product((0, 25), repeat=4):
                scores = clock.measured({clock.p: (ap, bp), clock.q: (aq, bq)})
                for direction, (g, w, first, second) in enumerate(
                    [(gaps[clock.p], 250 * z, ap, bp), (-gaps[clock.q], F(0), bq, aq)]
                ):
                    latest = max(
                        F(g + tick, 16) + first - second + e1 - e2
                        for tick, e1, e2 in product((-64, 64), (-2, 2), (-2, 2))
                    )
                    self.assertEqual(scores[direction], (1000 * w - 1450 * latest - 20000) / 1470)
                    self.assertGreaterEqual(scores[direction], (ab, ba)[direction])

    def test_decision_is_not_rounded(self):
        nine, eighteen = (delays.clock(PICKS, i) for i in (9, 18))
        self.assertTrue(nine.passes(31, 0))
        self.assertFalse(eighteen.passes(31, 0))
        self.assertTrue(nine.passes(F("31.8039"), 0))
        self.assertFalse(nine.passes(F("31.804"), 0))
        self.assertTrue(eighteen.passes(F("30.7881"), 0))
        self.assertFalse(eighteen.passes(F("30.7882"), 0))

    def test_delays_command(self):
        def run(*args):
            return subprocess.run(
                [sys.executable, "-ISB", str(ROOT / "delays.py"), *args],
                capture_output=True,
                text=True,
                timeout=30,
            )

        # The physical station IDs stay fixed when the two roles switch between dates.
        same = ("--at-384", "40", "40", "--at-705", "31", "0")
        nine = run("9", *same)
        self.assertEqual(nine.returncode, 0, nine.stderr)
        self.assertIn("delta705=31 delta384=0", nine.stdout)
        self.assertIn("both>15=True", nine.stdout)
        boundary = run("18", "--at-384", "0", "0", "--at-705", "0", "2629/16")
        self.assertEqual(boundary.returncode, 0, boundary.stderr)
        self.assertIn("BA=15.000000 both>15=False", boundary.stdout)
        for args in [
            ("9", "--at-705", "0", "0"),
            ("9", *same[:-1], "1/0"),
            ("9", *same[:-1], "-1"),
        ]:
            fail = run(*args)
            self.assertEqual(fail.returncode, 2)
            self.assertNotIn("Traceback", fail.stderr)
            self.assertNotIn("both>15=", fail.stdout)

    def test_receiver_input_contract(self):
        clock = delays.clock(PICKS, 9)
        for pair in [
            {384: (0, 0)},
            {384: (0, 0), 705: (0, -1)},
            {384: (0, 0), 705: (1, 0), 704: (1, 0)},
        ]:
            with self.assertRaises(ValueError):
                clock.measured(pair)


class Reference(unittest.TestCase):
    def test_clocks_and_accepted_lags(self):
        with (ROOT / "evidence/inputs.csv").open(newline="") as f:
            inventory = list(csv.DictReader(f))
        points = {(int(t["case"]), int(t["station"]), t["peak"]): t for t in inventory}
        self.assertEqual(len(inventory), 8)
        self.assertEqual(set(points), set(PICKS))
        for i, stations in c.GAPS.items():
            for station, gap in stations.items():
                a, b = (points[i, station, r] for r in "AB")
                self.assertEqual(a["file_sha256"], b["file_sha256"])
                self.assertEqual(int(b["start_inclusive"]) - int(a["start_inclusive"]), gap)
                for row in (a, b):
                    self.assertEqual(row["day_utc"], c.DAY[i])
                    self.assertEqual(int(row["stop_exclusive"]) - int(row["start_inclusive"]), 6400)
                    self.assertEqual((int(row["channels"]), int(row["fs"])), (4, 16000))
                    self.assertEqual(
                        int(row["repick_shift"]), PICKS[i, station, row["peak"]]["P"].shift
                    )
        with (ROOT / "lags.csv").open(newline="") as f:
            measured = list(csv.DictReader(f))
        self.assertEqual(len(measured), 51)
        original, competitor = (
            next(
                t
                for t in measured
                if t["case"] == "9"
                and t["station"] == "384"
                and t["role"] == "B"
                and t["tag"] == tag
            )
            for tag in ("H48", "alt-H48")
        )
        self.assertEqual(
            [k for k in original if k.startswith("d") and original[k] != competitor[k]],
            ["d12", "d13", "d14"],
        )
        broad, high = (PICKS[9, 384, "B"][tag] for tag in ("B48", "H48"))
        self.assertEqual((broad.up, high.up), (1, -1))
        self.assertTrue(1676 <= high.az - broad.az <= 1679 and high.height + broad.height > 31340)

    def test_same_four_intervals(self):
        for case, uncoupled, coupled in [
            (9, "14.805562", "21.711394"),
            (18, "8.842678", "20.709353"),
        ]:
            first, second, far, reverse = p.matched(PICKS, case)
            self.assertEqual((c.down(first, 6), c.down(second, 6)), (uncoupled, coupled))
            self.assertLess(far, 0)
            self.assertLess(first, 15)
            self.assertGreater(second, 15)
            self.assertGreater(reverse, 152)
            # A separate floating point check using only the tabulated angle enclosures.
            beta, gamma, phi, psi, h = (math.radians(t / 1000) for t in p.collect(PICKS, case))
            m = 1450 / 1550
            r = math.sin(gamma) / math.sin(beta + gamma)
            k = m * m * (1 - math.cos(phi))
            caller = 1 / (m * math.cos(h))
            x = r / (math.sin(gamma) - r * math.sin(psi - phi))
            a, b = caller * x, m * r
            direct = r * k / caller
            joint = math.sqrt((a - b) ** 2 + 2 * k * x * r) - (a - b)

            def estimate(u):
                gap = min(c.GAPS[case].values()) / 16 + 4
                return (250000 * u - 20000 - 1450 * (gap + 29)) / 1470

            self.assertAlmostEqual(estimate(direct), float(first), 8)
            self.assertTrue(0 <= estimate(joint) - float(second) < 0.000171)

    def test_transfer(self):
        for i, low, count, bounds in [
            (9, 39, 13932, (F(597761, 31752), F(26710, 147))),
            (18, 26, 10578, (F(154409, 31752), F(119495, 784))),
        ]:
            g = list(c.GAPS[i].values())
            for order in (g, g[::-1]):
                self.assertEqual(summary.reduce_full(low, order, 64, 64), (count, bounds))
                self.assertEqual(summary.grid_check(low, order, 64, 64), bounds)
            self.assertEqual(summary.reduce_full(low, g, 64, 0)[0], 16641)

    def test_rounding(self):
        self.assertEqual(summary.fraction_text(F(-1, 6000)), "-0.001")
        self.assertEqual(summary.up(F(41, 100)), "0.410")
        self.assertEqual(summary.up(F(41, 100) + F(1, 10**15)), "0.411")
        # Gap 10.75 ms, exact equality at 99.6875 m. It must fail the strict rule.
        length = F("99.6875")
        self.assertEqual(c.margin(length, 172), 15)
        self.assertLess(c.margin(length, 173), 15)
        self.assertGreater(c.margin(length, 171), 15)
        self.assertEqual(c.margin(length, 172, 0) - c.margin(length, 172, 25), F(25 * 145, 147))

    def test_angular_edges(self):
        for t, v in [
            (0, F(0)),
            (30000, F(1, 2)),
            (90000, F(1)),
            (150000, F(1, 2)),
            (-30000, F(-1, 2)),
            (270000, F(-1)),
            (540000, F(0)),
        ]:
            self.assertLessEqual(geo.sine(t).lo, v)
            self.assertGreaterEqual(geo.sine(t).hi, v)
        for t in [1, 7100, 10998, 23518, 29998]:
            err = c.projection(t)
            self.assertGreaterEqual(geo.sine(err).lo * geo.cosine(t + 2).lo, geo.sine(5000).hi)
            self.assertLess(geo.sine(err - 1).hi * geo.cosine(t + 2).hi, geo.sine(5000).lo)

    def test_changed_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "lags.csv"
            data = (ROOT / "lags.csv").read_text().replace("9,384,A", "9,705,A", 1)
            path.write_text(data)
            with self.assertRaisesRegex(ValueError, "Lag table"):
                geo.load_picks(path)

    def test_six_paths(self):
        for i, main, project, old in [
            (9, ["26.470", "34.101", "40.671"], "35.246", "39.007"),
            (18, ["15.229", "17.389", "15.932"], "24.195", "26.579"),
        ]:
            rows = c.scan(PICKS, i, "parent")
            self.assertEqual([c.down(c.best(ls)["AB"]["D25"]) for _, ls in rows], main)
            for _, ls in rows:
                self.assertEqual(c.best(ls)["AB"]["receiver"], c.NEAR[i])
                self.assertEqual(c.best(ls)["BA"]["receiver"], 1089 - c.NEAR[i])
                self.assertGreater(c.best(ls)["BA"]["D25"], 152)
            self.assertEqual(c.down(c.lower(rows, "legacy_D0")), old)
            self.assertLessEqual(c.lower(rows, "legacy_D25"), 15)
            self.assertEqual(c.down(c.lower(c.scan(PICKS, i, "project"))), project)
            for mod, line, base in [
                ("wide", 10000, 250),
                ("parent", 15000, 250),
                ("parent", 10000, 89),
            ]:
                self.assertLess(c.lower(c.scan(PICKS, i, mod, line, base)), 15)

    def test_no_cherry_picking(self):
        for i, n, loss, win in [(9, 294, "14.807", "22.592"), (18, 150, "8.982", "17.639")]:
            k, t, _ = c.three_rays(PICKS, i, "parent")
            self.assertEqual(k, n)
            self.assertEqual(c.down(t[0]), loss)
            _, a, y = c.three_rays(PICKS, i, "project")
            _, b, z = c.three_rays(PICKS, i, "project", "rival")
            self.assertEqual(c.down(a[0]), win)
            self.assertEqual(min(a[0], y), min(b[0], z))
            self.assertLess(c.three_rays(PICKS, i, "parent", "all")[1][0], 15)
            self.assertGreater(c.three_rays(PICKS, i, "simple", "all")[1][0], 15)

    def test_constructive_examples(self):
        with contextlib.redirect_stdout(io.StringIO()):
            for i, w in enumerate(witness.COMMON):
                self.assertGreater(min(r.lo for r in witness.check(w, PICKS, "common")), 15)
                short = witness.WITHOUT[i]
                self.assertLess(witness.check(short, PICKS, "primary")[0].hi, 15)
                self.assertLess(witness.check(witness.ALL_OTHER[i], PICKS, "all-other")[0].hi, 0)
                with self.assertRaises(AssertionError):
                    witness.check(short, PICKS, "common")
            with self.assertRaises(AssertionError):
                witness.valid_times(
                    PICKS[9, 705, "A"], PICKS[9, 705, "B"], geo.box(F("3.03")), F("6.75")
                )


class Coupled(unittest.TestCase):
    def test_coarse(self):
        for i, fwd in [(9, F(3315, 196)), (18, F(21775, 1176))]:
            self.assertEqual(p.coarse(PICKS, i), (fwd, c.long_gap(i)))
        self.assertGreaterEqual(min(c.margin(250 * p.L, n) for n in (172, 146)), F(1691, 100))
        self.assertLess(c.margin(250 * p.L, 172, 27), 15)

    def test_sharp_relaxation(self):
        # Saturate y=r, q*x=y+v*x*y, a=C*x, b=m*y in the relaxed scalar problem.
        for i, expect in [(9, F("0.438213")), (18, F("0.422896"))]:
            vals = p.collect(PICKS, i)
            r, K, v, q, C = p.constants(vals)
            u = p.best_grid(vals)
            self.assertEqual(u, expect)
            x = r / (q - v * r)
            a, b = x * C, c.M * r
            target = (a - b) ** 2 + 2 * K * x * r
            self.assertLessEqual((a - b + u) ** 2, target)
            self.assertLess(target, (a - b + u + F(1, 10**6)) ** 2)
            self.assertGreater(u, p.L)

    def test_coarse_42_false(self):
        # Only a counterexample for the rational premises, not acoustic coordinates.
        x, y = F(46, 10), F(109, 100)
        a, b = F(11, 10) * x, F(935, 1000) * y
        U = a - b + F(414, 1000)
        self.assertLessEqual(64 * x, 100 * y + 37 * x * y)
        self.assertLessEqual(100 * (a - b) ** 2 + 70 * x * y, 100 * U**2)
        self.assertTrue(41 <= 100 * (U + b - a) < 42)
        with self.assertRaises(ValueError):
            p.prove(y, F(".35"), F(".37"), F(".64"), F("1.1"), F(".935"), F(".42"), F(".30"))

    def test_missing_coupling(self):
        x, y = F(100), F(109, 100)
        a, b = F(11, 10) * x, F(935, 1000) * y
        U = a - b + F(35, 100)
        self.assertLessEqual(100 * (a - b) ** 2 + 70 * x * y, 100 * U**2)
        self.assertGreater(64 * x, 100 * y + 37 * x * y)
        self.assertLess(100 * (U + b - a), 41)

    def test_lean_log_gate(self):
        s = "".join(
            f"'{n}' depends on axioms: [propext, Classical.choice, Quot.sound]\n"
            for n in check_lean.NAMES
        )
        check_lean.audit(s)
        check_lean.audit(s.replace(", Quot", ",\nQuot"))
        for bad in [
            s.replace("Blake.direct", "Blake.both"),
            s.replace("Quot.sound", "sorryAx"),
            s + "PANIC",
            s[:-4],
            "".join(s.splitlines(True)[:-1]),
            s.replace("Quot.sound]", "Quot.sound,\nextra]"),
        ]:
            with self.assertRaises(ValueError):
                check_lean.audit(bad)


def travel(horizontal, height, layered):
    # Bottom 10 m at 1450. Both emitters are in the 1550 m/s upper layer.
    # A convex interface crossing problem. Test the analytic bound against
    # actual times, not another estimate based on the same inequality.
    if not layered:
        return math.hypot(horizontal, height), math.atan2(height, horizontal)
    lo, hi = 0.0, horizontal
    for _ in range(54):
        d = (lo + hi) / 2
        f = horizontal - d
        if d / math.hypot(d, 10) < (1450 / 1550) * f / math.hypot(f, height - 10):
            lo = d
        else:
            hi = d
    return (math.hypot(d, 10) + (1450 / 1550) * math.hypot(f, height - 10), math.atan2(10, d))


class TransferPhysics(unittest.TestCase):
    def test_two_profiles(self):
        gen = random.Random(48904535)
        seen = 0
        for layered in (False, True):
            scale = 1450 / 1550 if layered else 1
            for _ in range(1000):
                d = gen.uniform(250, 310)
                ax, ay, az = (
                    gen.uniform(260, 2600) + d,
                    gen.uniform(300, 2900),
                    gen.uniform(30, 150),
                )
                bx, by, bz = -gen.uniform(30, 2000), gen.uniform(200, 2300), gen.uniform(30, 150)
                U = scale * math.dist((ax, ay, az), (bx, by, bz))
                z, y = math.hypot(ax, ay), math.hypot(bx, by)
                a, el = travel(z, az, layered)
                b, eb = travel(y, bz, layered)
                phi = math.atan2(by, bx) - math.atan2(ay, ax)
                psi = math.atan2(by, bx - d) - math.atan2(ay, ax - d)
                gamma = math.atan2(by, d - bx)
                q = math.sin(gamma)
                v = math.sin(max(0, psi - phi))
                self.assertLessEqual(q * z, y + v * z * y / d + 1e-8)
                # At the exact measured triangle, solve the relaxed problem
                # independently by substituting the largest z/y ratio if finite.
                k = (1450 / 1550) ** 2 * (1 - math.cos(phi))
                C = 1 / ((1450 / 1550) * math.cos(el))
                m = 1450 / 1550
                r = y / d
                lower = k * r / C
                if q - v * r > 0:
                    cap = r / (q - v * r)
                    diff = C * cap - m * r
                    target = 2 * k * cap * r / (math.hypot(diff, math.sqrt(2 * k * cap * r)) + diff)
                    s = target * m - target**2 / (2 * r)
                    if s >= 0 and k >= s * v:
                        lower = max(target, lower)
                self.assertLessEqual(d * lower, U + b - a + 1.0e-7)
                for X, Y, x, r, h in [(a, b, z, y, el), (b, a, y, z, eb)]:
                    k = (1450 / 1550) ** 2 * (1 - math.cos(phi))
                    C = 1 / ((1450 / 1550) * math.cos(h))
                    self.assertLessEqual((X - Y) ** 2 + 2 * k * x * r, U**2 + 1e-7)
                    self.assertLessEqual(k * r / C, U + Y - X + 1e-7)
                    # A direct path reaching a moving listener exactly 15 ms after
                    # B. Give the initiating mark the full 25 ms plus 4 ms error.
                    e = (U - scale * 20.3) * 1000 / 1450 - 15
                    g = e + (Y - X) * 1000 / 1450 - 29
                    ht = (1000 * k * r / C - 1450 * (g + 29) - 20000) / 1470
                    self.assertLessEqual(ht, 15 + 1.0e-8)
                    seen += 1
        self.assertEqual(seen, 4000)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    unittest.main(verbosity=2)
