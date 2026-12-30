"""Offline tests of tools/onset_bench.py. Standard library only.

    python3 -I tools/test_onset_bench.py

The windows of every comparison are counted a second time, step by step, on made-up listeners and on the tables.
The class SharedState covers the worlds of T-4582, the class PlantedInAState a response put into them (T-5027)."""
import contextlib
import io
import math
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import onset_bench as ob


def listener(rng, n):
    """A made-up listener: spells of clicking and of silence"""
    s, on = [], rng.random() < 0.5
    while len(s) < n:
        s += [rng.randrange(2, 9) if on else rng.randrange(0, 2) for _ in range(rng.randrange(1, 9))]
        on = not on
    return s[:n]


def active(s, lo, hi):
    return sum(c >= 2 for c in s[lo:hi])


class Windows(unittest.TestCase):
    def setUp(self):
        rng = random.Random(1)
        self.seconds = 533
        self.steps = [listener(rng, 107) for _ in range(4)]
        self.table = ob.Table(self.steps, self.seconds)

    def test_change_is_after_minus_before(self):
        for i in (12, 40, 95):
            want = sum(active(s, i, i + 12) - active(s, i - 12, i) for s in self.steps)
            self.assertEqual(self.table.change[i], want)

    def test_gate_and_going_on(self):
        for i in range(3, 104):
            gated = [s for s in self.steps if active(s, i - 3, i) >= 2]
            self.assertEqual(self.table.gated[i], len(gated))
            self.assertEqual(self.table.go_on[i], sum(active(s, i, i + 3) >= 1 for s in gated))

    def test_a_minute_earlier(self):
        for i in (37, 60, 94):
            want = want2 = n2 = 0
            for s in self.steps:
                e, b, a = active(s, i - 25, i - 13), active(s, i - 12, i), active(s, i + 1, i + 13)
                want += abs(a - b) - abs(b - e)
                if sum(s[:i]) >= 30:
                    want2 += abs(a - b) - abs(b - e)
                    n2 += 1
            self.assertEqual((self.table.ways[i], self.table.ways2[i], self.table.enough[i]), (want, want2, n2))

    def test_four_steps(self):
        self.assertEqual(self.table.four[20], sum(sum(s[20:24]) for s in self.steps))

    def test_chance_is_the_mean_over_start_times(self):
        """Every hundredth of a second between 60 and length - 60 as a start time, counted one by one"""
        gap, fine = 6.21, 100
        after = before = 0.0
        times = [60 + (k + 0.5) / fine for k in range((self.seconds - 120) * fine)]
        for u in times:
            after += self.table.four[math.ceil((u + gap + ob.LAG) / 5)]
            before += self.table.four[math.floor(u / 5) - 4]
        self.assertAlmostEqual(self.table.mean_after(self.seconds, gap), after / len(times), delta=0.02)
        self.assertAlmostEqual(self.table.before, before / len(times), delta=0.02)


class Beginnings(unittest.TestCase):
    def test_edges_and_the_bout_before(self):
        bouts = [(30.0, 80.0, 6.0), (125.0, 160.0, 6.0), (200.0, 240.0, 6.0), (480.0, 500.0, 6.0)]
        # 30 is too early. 125 is more than 90 s after 30 and counts. 200 is 75 s after 125. 480 is past 533 - 60.
        self.assertEqual([b[0] for b in ob.beginnings(bouts, 533)], [125.0])

    def test_a_bout_that_does_not_count_still_sets_the_clock(self):
        bouts = [(100.0, 130.0, 6.0), (150.0, 170.0, 6.0), (235.0, 260.0, 6.0)]
        # 235 is 85 s after 150, which itself did not count
        self.assertEqual([b[0] for b in ob.beginnings(bouts, 533)], [100.0])

    def test_late_beginnings(self):
        self.assertEqual(ob.late_beginnings([(250.0, 280.0, 6.0)], 533), [50])
        self.assertEqual(ob.late_beginnings([(180.0, 220.0, 6.0)], 533), [])          # step 36: under three minutes
        self.assertEqual(ob.late_beginnings([(470.0, 500.0, 6.0)], 533), [])          # no whole minute after
        # another bout whose last click lies inside the three minutes before
        self.assertEqual(ob.late_beginnings([(20.0, 70.0, 6.0), (250.0, 280.0, 6.0)], 533), [])
        self.assertEqual(ob.late_beginnings([(20.0, 64.9, 6.0), (250.0, 280.0, 6.0)], 533), [50])

    def test_steps_of_a_beginning(self):
        m = ob.Marks([(62.5, 90.0, 6.0), (237.6, 260.0, 5.0)], 533)
        self.assertEqual(m.at, [12, 48])            # 12.5 goes to the even 12
        self.assertEqual(m.floor, [12, 47])
        self.assertEqual(m.after, [math.ceil(71.2 / 5), math.ceil(245.3 / 5)])


class Ways(unittest.TestCase):
    def test_range_of_weeks_is_the_range_that_leaves_out_zero(self):
        rng = random.Random(3)
        for _ in range(50):
            num = [rng.gauss(0.6, 2) for _ in range(20)]
            p, _ = ob.range_p(num)
            sums = sorted(ob.dot(c, num) for c in ob.draws(20))
            leaves_out = sums[25] > 0 or sums[974] < 0
            self.assertEqual(p <= 0.05, leaves_out)

    def test_band(self):
        sets = [(k, 10) for k in range(200)]
        self.assertEqual(ob.band_p((4, 10), sets), 0.05)        # five sets at or below
        self.assertEqual(ob.band_p((5, 10), sets), 0.06)
        self.assertEqual(ob.band_p((100, 10), sets), 1.0)
        self.assertEqual(ob.band_p((1, 2), [(1, 0)] * 200), 1.0)  # sets without cases speak for nobody

    def test_band_with_the_score_as_one_more_set(self):
        sets = [(k, 10) for k in range(200)]
        for score, want in ((3, 10), (4, 12), (196, 10), (195, 12)):      # four sets at or beyond the score, or five
            self.assertAlmostEqual(ob.band_one((score, 10), sets), want / 201)
        self.assertEqual(ob.band_one((100, 10), sets), 1.0)
        self.assertEqual(ob.band_one((1, 2), [(1, 0)] * 200), 1.0)
        # a fair comparison: the score takes each of the 201 places once
        places = [ob.band_one((2 * k - 1, 10), [(2 * j, 10) for j in range(200)]) <= 0.05 for k in range(201)]
        self.assertEqual(sum(places), 10)
        places = [ob.band_p((2 * k - 1, 10), [(2 * j, 10) for j in range(200)]) <= 0.05 for k in range(201)]
        self.assertEqual(sum(places), 12)

    def test_limits_and_cut_off(self):
        low, high = ob.limits(100, 2000)
        self.assertTrue(0.040 < low < 0.042 and 0.060 < high < 0.061)
        none = [k / 100 for k in range(100)]                      # 0.00 to 0.99: six at or below .05
        self.assertEqual(ob.honest(none, [0.04, 0.05, 0.2]), 1 / 3)


class Options(unittest.TestCase):
    def test_options(self):
        self.assertEqual(ob.options(["--jobs=4"]).jobs, 4)
        self.assertEqual(ob.options(["--jobs", "4"]).jobs, 4)
        self.assertEqual((ob.options([]).quick, ob.options([]).published), (False, False))
        self.assertEqual((ob.options(["--quick"]).quick, ob.options(["--published"]).published), (True, True))
        for wrong in (["--publish"], ["--jobs"], ["--jobs", "0"], ["quick"]):
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                ob.options(wrong)


class OnTheTables(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.recs = ob.records_of("development")

    def test_the_pages_come_out(self):
        ok, lines = ob.published()
        self.assertTrue(ok, "\n".join(lines))

    def test_a_changed_2023_count_is_seen(self):
        """One listener more in one sum at a time, so that each comparison is seen on its own"""
        rec = next(r for r in self.recs.values() if r.steps and ob.marks(r, r.seconds).late
                   and r.table.enough[ob.marks(r, r.seconds).late[0]])
        m = ob.marks(rec, rec.seconds)
        for part, at, by in (("change", m.at[0], 1), ("four", m.after[0], 200), ("ways", m.late[0], 1), ("ways2", m.late[0], 1), ("enough", m.late[0], 1)):
            values = getattr(rec.table, part)
            values[at] += by
            try:
                ok, lines = ob.published()
            finally:
                values[at] -= by
            self.assertFalse(ok, part)
            self.assertIn("NOT THE SAME", lines[-1])
        self.assertTrue(ob.published()[0])

    def test_nobody_keeps_its_bouts_and_groups_hold(self):
        rings = ob.move(self.recs, random.Random(5))
        for turn in (1, 2, 5):
            for name, rec in self.recs.items():
                other = rings.get(name, turn)
                self.assertIsNot(other, rec)
                self.assertEqual((other.season, other.seconds >= 400), (rec.season, rec.seconds >= 400))
            self.assertEqual(sorted(rings.get(n, turn).name for n in self.recs), sorted(self.recs))
        self.assertIsNot(rings.get(name, 1), rings.get(name, 2))

    def test_two_copies_of_a_week_get_different_bouts(self):
        study = ob.make_study(self.recs, random.Random(2), "redrawn")
        seen = {}
        for u in study.units:
            seen.setdefault(u.rec.name, []).append(u.source.name)
        self.assertTrue(any(len(v) > 1 for v in seen.values()))
        for name, sources in seen.items():
            self.assertEqual(len(set(sources)), len(sources))
            self.assertNotIn(name, sources)

    def test_a_study_is_the_same_twice(self):
        a = ob.compare(ob.make_study(self.recs, random.Random(7), "redrawn"), random.Random(8))
        b = ob.compare(ob.make_study(self.recs, random.Random(7), "redrawn"), random.Random(8))
        self.assertEqual(a, b)

    def test_weeks_redrawn(self):
        study = ob.make_study(self.recs, random.Random(2), "redrawn")
        weeks = {r.week for r in self.recs.values() if r.steps}
        self.assertEqual(study.weeks, len(weeks))
        self.assertEqual(len({u.week for u in study.units}), len(weeks))
        fixed = ob.make_study(self.recs, random.Random(2), "fixed")
        self.assertEqual(len(fixed.units), sum(1 for r in self.recs.values() if r.steps))

    def test_plants_touch_only_their_steps(self):
        for how in ob.PLANT:
            study = ob.make_study(self.recs, random.Random(11), "fixed")
            before = {id(u): [s[:] for s in u.steps] for u in study.units}
            tables = {name: [s[:] for s in r.steps] for name, r in self.recs.items()}
            ob.plant(study, how, random.Random(12), share=1.0)
            changed = 0
            for u in study.units:
                allowed = {j for f in u.marks.floor for j in range(f, f + ob.SPAN)}
                for old, new in zip(before[id(u)], u.steps):
                    for j, (x, y) in enumerate(zip(old, new)):
                        if x != y:
                            changed += 1
                            self.assertIn(j, allowed)
                if how == "exchange":                              # the listeners together click as before in every step
                    self.assertEqual([sum(c) for c in zip(*before[id(u)])], [sum(c) for c in zip(*u.steps)])
                if how == "silence":
                    for s in u.steps:
                        self.assertTrue(all(s[j] == 0 for j in allowed if j < len(s)))
            self.assertGreater(changed, 0)
            for name, r in self.recs.items():                      # the tables themselves are never written to
                self.assertEqual(r.steps, tables[name])

    def test_a_plant_from_the_rounded_step(self):
        study = ob.make_study(self.recs, random.Random(11), "fixed")
        before = {id(u): [s[:] for s in u.steps] for u in study.units}
        ob.plant(study, "silence", random.Random(12), share=1.0, start="rounded")
        moved = 0
        for u in study.units:
            allowed = {j for f in u.marks.at for j in range(f, f + ob.SPAN)}
            moved += u.marks.at != u.marks.floor
            for old, new in zip(before[id(u)], u.steps):
                self.assertTrue(all(x == y or j in allowed for j, (x, y) in enumerate(zip(old, new))))
            for s in u.steps:
                self.assertTrue(all(s[j] == 0 for j in allowed if j < len(s)))
        self.assertGreater(moved, 0)                               # some beginnings round up, so the two starts differ
        with self.assertRaises(ValueError):
            ob.plant(study, "silence", random.Random(12), start="ceiling")

    def test_the_tables_stay_as_read(self):
        fresh = ob.read("development")
        study = ob.make_study(self.recs, random.Random(11), "redrawn")
        ob.plant(study, "silence", random.Random(1), share=1.0)
        ob.plant(study, "exchange", random.Random(1), share=1.0)
        for name, r in fresh.items():
            self.assertEqual(r.steps, self.recs[name].steps)

    def test_own_test(self):
        for how in (None, "silence"):
            seen = []
            got = ob.false_alarm(lambda study, rng: seen.append(study) or 1.0, records="development", world="fixed", studies=3, how=how)
            self.assertEqual(got[0.05][0], 0.0)
            for seed, study in enumerate(seen):                                      # the test was given the world that was asked for
                rng = random.Random(seed)
                want = ob.make_study(self.recs, rng, "fixed")
                if how:
                    ob.plant(want, how, rng)
                self.assertEqual([(u.rec.name, u.source.name, u.steps) for u in study.units],
                                 [(u.rec.name, u.source.name, u.steps) for u in want.units])
            self.assertEqual(len(seen), 3)


class SharedState(unittest.TestCase):
    """T-4582: worlds where the caller shares a state with the listeners. Counted on the development tables.
    Only the test of the reference holds scores, of one study without a state."""

    @classmethod
    def setUpClass(cls):
        cls.recs = ob.records_of("development")

    def test_the_windows_fit_into_every_recording(self):
        for r in self.recs.values():
            for s in r.steps:
                self.assertEqual(len(s), {293: 59, 533: 107}[r.seconds])
            if r.table:
                self.assertEqual((r.table.onsets()[0], r.table.onsets()[-1]), (12, round((r.seconds - 60) / 5)))
                self.assertLessEqual(r.table.onsets()[-1] + 12, len(r.steps[0]))

    def test_the_state_is_counted_step_by_step(self):
        rng = random.Random(2)
        steps = [listener(rng, 107) for _ in range(3)]
        t = ob.Table(steps, 533)
        for i in (12, 13, 50, 95):
            self.assertEqual(t.busy(i), sum(active(s, i - 12, i) for s in steps))
            self.assertAlmostEqual(t.state("minute", i), sum(active(s, i - 12, i) for s in steps) / 36)
            self.assertAlmostEqual(t.state("quarter", i), sum(active(s, i - 3, i) for s in steps) / 9)
            self.assertAlmostEqual(t.state("around", i), sum(active(s, i - 12, i + 12) for s in steps) / 72)

    def test_parts_of_a_group(self):
        whole = sorted(n for g in ob.groups(self.recs) for n in g)
        for part in ob.PARTS:
            split = ob.groups(self.recs, part)
            self.assertEqual(sorted(n for g in split for n in g), whole)
            for g in split:
                self.assertEqual(g, sorted(g))
                self.assertEqual(len({(self.recs[n].season, self.recs[n].seconds >= 400) for n in g}), 1)
        for g in ob.groups(self.recs, "day"):
            self.assertEqual(len({n.split(".")[1][:8] for n in g}), 1)
        for g in ob.groups(self.recs, "hour"):
            self.assertEqual(len({int(n.split("T")[1][:2]) // 6 for n in g}), 1)
        for g in ob.groups(self.recs, "company"):
            self.assertEqual(len({min(len(self.recs[n].steps), 3) for n in g}), 1)
        for base in ob.groups(self.recs):                                   # three parts of equal size, quiet before loud
            parts = [g for g in ob.groups(self.recs, "noise") if g[0] in base]
            self.assertEqual(len(parts), 3)
            self.assertLessEqual(max(map(len, parts)) - min(map(len, parts)), 1)
            for quiet, loud in zip(parts, parts[1:]):
                self.assertLessEqual(max(self.recs[n].noise for n in quiet), min(self.recs[n].noise for n in loud))
        with self.assertRaises(ValueError):
            ob.groups(self.recs, "weather")

    def test_a_bout_comes_from_its_own_part(self):
        for part in ob.PARTS:
            where = {n: k for k, g in enumerate(ob.groups(self.recs, part)) for n in g}
            size = {k: len(g) for k, g in enumerate(ob.groups(self.recs, part))}
            study = ob.make_study(self.recs, random.Random(5), "redrawn", state=part)
            given = 0
            for u in study.units:
                if u.source is None:
                    self.assertEqual(u.turn % size[where[u.rec.name]], 0)   # a part of one, or as many copies as the ring is long
                    self.assertEqual(u.bouts, [])
                else:
                    self.assertNotEqual(u.source.name, u.rec.name)
                    self.assertEqual(where[u.source.name], where[u.rec.name])
                    self.assertIs(u.bouts, u.source.bouts)                  # at their own times
                    given += 1
            self.assertGreater(given, 0)

    def test_without_a_state_nothing_changes(self):
        # what tools/onset_bench.py gave for these seeds before T-4582, at d6b6381ae1
        study = ob.make_study(self.recs, random.Random(8), "redrawn")
        given = [(u.rec.name, u.week, u.source.name) for u in study.units]
        self.assertEqual(len(given), 228)
        self.assertEqual(given[0], ("AMAR700.20230728T170138Z", 0, "AMAR700.20230531T200138Z"))
        self.assertEqual(given[-1], ("AMAR700.20230608T002138Z", 25, "AMAR700.20230803T212138Z"))
        one, two = ob.compare(study, random.Random(9)), ob.compare(study, random.Random(9), matched=True)
        was = {"A": 0.542, "B": 0.75, "C": 0.134, "D": 0.69, "E": 0.242, "E2": 0.008, "FA": 0.61, "FE": 0.53, "FE2": 0.32,
               "score A": 0.0059633, "score C": -0.0786462, "score D": 0.7818182, "score E": -0.0093220, "score E2": -0.0284553,
               "cases A": 545, "cases D": 165, "cases E": 295, "cases E2": 246}
        for key, value in was.items():
            self.assertAlmostEqual(one[key], value, places=7, msg=key)
        self.assertEqual(one, {k: v for k, v in two.items() if k not in ("G", "G+")})
        self.assertIn("G+", two)

    def test_a_new_time_for_every_beginning(self):
        plain = ob.make_study(self.recs, random.Random(8), "redrawn")
        for state in (("minute", 0.0), ("quarter", 1.0), ("around", -2.0)):
            study = ob.make_study(self.recs, random.Random(8), "redrawn", state=state)
            for u, old in zip(study.units, plain.units):
                self.assertEqual((u.rec.name, u.source and u.source.name), (old.rec.name, old.source and old.source.name))
                was = ob.beginnings(old.bouts, old.seconds)
                self.assertEqual(len(u.bouts), len(was))
                self.assertEqual(sorted(round(b[1] - b[0], 6) for b in u.bouts), sorted(round(b[1] - b[0], 6) for b in was))
                self.assertEqual(sorted(b[2] for b in u.bouts), sorted(b[2] for b in was))
                for begin, _, _ in u.bouts:
                    self.assertEqual(begin, int(begin))
                    self.assertTrue(60 <= begin <= u.seconds - 60)
                self.assertIs(u.steps, u.rec.steps)                         # no click is changed
                self.assertLessEqual(len(u.marks.at), len(was))             # two within 90 s leave one beginning
        with self.assertRaises(ValueError):
            ob.make_study(self.recs, random.Random(8), "redrawn", state=("hour", 1.0))

    def test_a_strong_state_takes_the_busiest_or_the_quietest_second(self):
        for window in ob.WINDOWS:
            for strength, pick in ((400.0, max), (-400.0, min)):
                study = ob.make_study(self.recs, random.Random(3), "redrawn", state=(window, strength))
                seen = 0
                for u in study.units:
                    states = [u.table.state(window, i) for i in u.table.onsets()]
                    for begin, _, _ in u.bouts:
                        self.assertLess(abs(u.table.state(window, round(begin / 5)) - pick(states)), 0.05)   # e^-20 beyond that
                        seen += 1
                self.assertGreater(seen, 100)

    def test_the_second_is_the_first_whose_running_sum_passes_the_number(self):
        class Fixed:
            def __init__(self, value):
                self.value = value

            def random(self):
                return self.value

        rng = random.Random(4)
        t = ob.Table([listener(rng, 59) for _ in range(2)], 293)
        sums = t.tilt("minute", 1.0)
        self.assertEqual(len(sums), 293 - 120 + 1)
        for value in (0.0, 0.25, 0.5, 0.999999):
            unit = type("U", (), {"table": t, "bouts": [(100.0, 130.0, 6.0)], "seconds": 293})()
            ob.put(type("S", (), {"units": [unit]})(), Fixed(value), "minute", 1.0)
            at = int(unit.bouts[0][0]) - 60
            self.assertGreater(sums[at], value * sums[-1])
            self.assertTrue(at == 0 or sums[at - 1] <= value * sums[-1])
            self.assertEqual(unit.bouts[0][1:], (unit.bouts[0][0] + 30.0, 6.0))

    def test_equally_busy_moments(self):
        for r in list(self.recs.values())[:60]:
            if r.table:
                alike = r.table.equally_busy()
                self.assertEqual(sum(map(len, alike.values())), r.seconds - 120 + 1)     # every whole second once
                for k, steps in alike.items():
                    self.assertTrue(all(r.table.busy(i) == k for i in steps))
        study = ob.make_study(self.recs, random.Random(8), "redrawn")
        for u in study.units:
            for i in u.marks.at:
                self.assertIn(i, u.table.equally_busy()[u.table.busy(i)])                # the beginning itself is one of them

        class Pick:                                                                      # takes one place of every list
            def __init__(self, place):
                self.place = place

            def randrange(self, n):
                return {"first": 0, "middle": n // 2, "last": n - 1}[self.place]

        totals = set()
        for place in ("first", "middle", "last"):
            want, memo = 0, {}
            for u in study.units:
                for i in u.marks.at:
                    if (u.rec.name, i) not in memo:                                      # counted again from the steps, second by second
                        before = lambda k: sum(active(s, k - 12, k) for s in u.steps)
                        same = [k for k in (round(second / 5) for second in range(60, u.seconds - 59)) if before(k) == before(i)]
                        k = same[Pick(place).randrange(len(same))]
                        memo[u.rec.name, i] = sum(active(s, k, k + 12) for s in u.steps) - before(k)
                    want += memo[u.rec.name, i]
            self.assertEqual(ob.equally_busy(study, Pick(place)), want)
            totals.add(want)
        self.assertEqual(len(totals), 3)

    def test_own_test_in_a_world_with_a_state(self):
        for state in ("day", ("minute", 1.0)):
            seen = []
            got = ob.false_alarm(lambda study, rng: seen.append(study) or 1.0, records="development", studies=2, state=state)
            self.assertEqual(got[0.05][0], 0.0)
            self.assertEqual(len(seen), 2)
            for seed, study in enumerate(seen):                                          # the test was given the world with the state
                want = ob.make_study(self.recs, random.Random(seed), "redrawn", state=state)
                plain = ob.make_study(self.recs, random.Random(seed), "redrawn")
                self.assertEqual([(u.rec.name, u.bouts) for u in study.units], [(u.rec.name, u.bouts) for u in want.units])
                self.assertNotEqual([(u.rec.name, u.bouts) for u in study.units], [(u.rec.name, u.bouts) for u in plain.units])


class PlantedInAState(unittest.TestCase):
    """T-5027: a response put into a world where the onsets have a new time. Counted on the development tables. No score is read."""

    @classmethod
    def setUpClass(cls):
        cls.recs = ob.records_of("development")

    def test_the_place_does_not_know_the_response(self):
        for state in (("minute", 1.0), ("quarter", -0.5)):
            for how in ob.PLANT:
                plain = ob.make_study(self.recs, random.Random(21), "redrawn", state=state)
                study = ob.make_study(self.recs, random.Random(21), "redrawn", state=state)
                before = [[s[:] for s in u.steps] for u in study.units]
                ob.plant(study, how, random.Random(22), share=1.0)
                self.assertEqual([(u.rec.name, u.bouts) for u in study.units], [(u.rec.name, u.bouts) for u in plain.units])
                changed = 0
                for u, old in zip(study.units, before):
                    self.assertEqual(u.marks.floor, [math.floor(b[0] / 5) for b in ob.beginnings(u.bouts, u.seconds)])
                    allowed = {j for f in u.marks.floor for j in range(f, f + ob.SPAN)}     # the response starts at the new time
                    for was, now in zip(old, u.steps):
                        changed += was != now
                        self.assertTrue(all(x == y or j in allowed for j, (x, y) in enumerate(zip(was, now))))
                    if how == "silence":
                        for s in u.steps:
                            self.assertTrue(all(s[j] == 0 for j in allowed if j < len(s)))
                    if u.steps is not u.rec.steps:                                          # the comparisons read the planted records
                        self.assertEqual(u.table.pool[-1], sum(active(s, 0, len(s)) for s in u.steps))
                self.assertGreater(changed, 0)

    def test_the_order_is_place_then_response_then_moments(self):
        state, seed = ("minute", 0.5), 31
        rng = random.Random(seed)
        study = ob.plant(ob.make_study(self.recs, rng, "redrawn", state=state), "silence", rng, 0.05)
        after = rng.random()
        again = random.Random(seed)
        ob.make_study(self.recs, again, "redrawn", state=state)
        cases = sum(len(u.steps) * len(u.marks.floor) for u in study.units)                 # one number for each case, and no other
        for _ in range(cases):
            again.random()
        self.assertEqual(again.random(), after)

    def test_own_test_with_a_response_and_a_share(self):
        seen = []
        ob.false_alarm(lambda study, rng: seen.append(study) or 1.0, records="development", studies=2, state=("minute", 1.0), how="silence", share=1.0)
        none = []
        ob.false_alarm(lambda study, rng: none.append(study) or 1.0, records="development", studies=2, state=("minute", 1.0), how="silence", share=0.0)
        for study, same in zip(seen, none):
            self.assertEqual([(u.rec.name, u.bouts) for u in study.units], [(u.rec.name, u.bouts) for u in same.units])
            self.assertTrue(all(u.steps is u.rec.steps for u in same.units))                # a chance of zero changes nothing
            for u in study.units:
                for f in u.marks.floor:
                    self.assertTrue(all(s[j] == 0 for s in u.steps for j in range(f, min(f + ob.SPAN, len(s)))))
        for share in (0.05, 0.0):                                                           # a chance without a response is refused, before any study
            with self.assertRaises(ValueError):
                ob.false_alarm(lambda study, rng: self.fail("a study was made"), records="development", studies=1, share=share)


if __name__ == "__main__":
    unittest.main()
