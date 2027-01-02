"""Synthetic cases for --summary target:search. Run with python -I tools/test_target_search.py."""
import contextlib
import io
import sys
import tempfile
import unittest
from itertools import combinations_with_replacement, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio_overlap as ao  # noqa: E402


class TargetSearch(unittest.TestCase):
    def tables(self, used, windows, aliases=()):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)

        def save(name, fields, rows):
            path = Path(tmp.name) / name
            path.write_text("\n".join([",".join(fields), *rows]) + "\n", encoding="utf-8")
            return path

        u = save("used.csv", (*ao.USED, "clock_s"), used)
        w = save("windows.csv", (*ao.WINDOWS, "clock_s"), windows)
        a = save("alias.csv", ("alias", "stream"), aliases)
        self.args = [str(u), str(w), "--alias", str(a)]
        return ao.table(u, ao.USED), ao.table(w, ao.WINDOWS), ao.aliases(a)

    def groups(self, *args):
        used, windows, names = self.tables(*args)
        result = ao.target_search(ao.compare(used, windows, names))
        ids = {w["encounter"] for w in windows}
        self.assertEqual(set.union(*result), ids)
        self.assertEqual(sum(map(len, result)), len(ids))
        return result

    def test_missing_log_and_missing_times_are_not_a_logged_miss(self):
        self.assertEqual(self.groups(
            ["U,,,search,unknown,,x,0", "E,10,20,search,read,,x,0"],
            ["M,0,10,missing,d,b,target,0", "U,0,10,untimed,d,b,target,0", "E,0,10,touch,d,b,target,0"]),
            (set(), {"missing", "untimed"}, {"touch"}))

    def test_supply_a_disjoint_log_for_the_same_window(self):
        windows = ["A,0,10,X,d,a,target,0"]
        for used, expected in (([], (set(), {"X"}, set())),
                               (["A,10,20,search,read,,x,0"], (set(), set(), {"X"}))):
            entries = ao.compare(*self.tables(used, windows))
            self.assertEqual(ao.out_by(entries, "target", {"search"}), set())
            self.assertEqual(ao.target_search(entries), expected)

    def test_clock_can_create_or_remove_an_overlap(self):
        self.assertEqual(self.groups(
            ["A,10,20,search,read,,x,1"],
            [f"A,0,{end},{who},d,b,target,1" for end, who in
             [(7, "far"), (8, "gap_equal"), (9, "gap"), (10, "touch"), (11, "hit"),
              (12, "hit_equal"), ("12.000001", "sure")]]),
            ({"sure"}, {"gap", "touch", "hit", "hit_equal"}, {"gap_equal", "far"}))

    def test_short_inside_and_one_microsecond_overlap(self):
        self.assertEqual(self.groups(
            ["A,3,4,search,read,,x,1", "B,9.999999,11,search,planned,,x,0"],
            ["A,0,10,inside,d,b,target,1", "B,0,10,small,d,b,target,0"]),
            ({"inside", "small"}, set(), set()))

    def test_known_beats_doubt_and_doubt_beats_miss_in_either_order(self):
        rows = ["A,0,10,X,d,a,target,0", "M,0,10,X,d,b,target,0",
                "A,10,20,Y,d,a,target,0", "M,0,10,Y,d,b,target,0"]
        for windows in (rows, rows[::-1], rows * 2):
            self.assertEqual(self.groups(["A,2,6,search,read,,x,0"], windows), ({"X"}, {"Y"}, set()))

    def test_same_use_can_be_near_and_certain_on_different_pieces(self):
        used = ["S,9,17,search,read,,x,1"]
        first, second = "S,0,10,X,d,a,target,1", "S,11,20,X,d,a,target,1"
        self.assertEqual(self.groups(used, [first]), (set(), {"X"}, set()))
        self.assertEqual(self.groups(used, [first, second]), ({"X"}, set(), set()))

    def test_alias_questions_on_either_side(self):
        aliases = ["both,A", "both,B", "one,C"]
        self.assertEqual(self.groups(
            ["both,1,7,search,read,,x,0", "one,1,7,search,read,,x,0"],
            ["A,0,10,use,d,b,target,0", "both,0,10,window,d,b,target,0", "C,0,10,clear,d,b,target,0"],
            aliases), ({"clear"}, {"use", "window"}, set()))
        self.assertEqual(self.groups(["both,,,search,unknown,,x,0"], ["A,0,10,X,d,b,target,0"], aliases),
                         (set(), {"X"}, set()))

    def test_ambiguous_disjoint_log_cannot_confirm_a_stream(self):
        names = ["either,A", "either,B"]
        target = ["A,0,10,X,d,a,target,0"]
        ambiguous = "either,20,30,search,read,,x,0"
        a, b = [f"{stream},20,30,search,read,,x,0" for stream in ("A", "B")]
        for rows in ([], [b], [ambiguous], [ambiguous, b], ["either,1,7,search,read,,x,0"]):
            self.assertEqual(self.groups(rows, target, names), (set(), {"X"}, set()))
        for rows in ([a], [ambiguous, a]):
            self.assertEqual(self.groups(rows, target, names), (set(), set(), {"X"}))
        for stream in ("A", "C"):
            pieces = target if stream == "A" else target + ["C,0,10,X,d,b,target,0"]
            certain = f"{stream},2,7,search,read,,x,0"
            self.assertEqual(self.groups([ambiguous, certain], pieces, names), ({"X"}, set(), set()))

        # A definite answer must survive both ways to resolve a shared alias.
        # Each integer here is one tick. Test all 4 x 1,830 window and log combinations.
        w = dict(encounter="X", date="d", block="a", role="target", stream="A", a=0, b=10, clock=0)
        windows = [[w], [w, dict(w, block="b", a=1, b=3)], [w, dict(w, block="b", stream="B")],
                   [w, dict(w, block="b", stream="B", role="control")]]
        options = [dict(stream=k, a=t, b=t + 3, purpose=p, clock=c, where="synthetic")
                   for k, t, p, c in product(("A", "B", "either"), (-5, 0, 9, 10, 20),
                                             ("search", "training"), (0, 1))]
        checked = 0
        for parts, rows in product(windows, combinations_with_replacement(options, 2)):
            checked += 1
            groups = ao.target_search(ao.compare(rows, parts, {"either": {"A", "B"}}))
            self.assertEqual(sum(map(len, groups)), 1)
            if not groups[1]:
                for resolved in ("A", "B"):
                    fixed = ao.target_search(ao.compare(rows, parts, {"either": {resolved}}))
                    self.assertEqual(groups, fixed, (parts, rows, resolved))
        self.assertEqual(checked, 7320)

    def test_target_search_only_and_absent_target(self):
        self.assertEqual(self.groups(
            ["A,1,7,search,read,,x,0", "T,11,17,training,read,,x,1",
             "O,,,score,unknown,turn,x,0", "O,2,5,score,scored,turn,x,0"],
            ["A,0,10,X,d,a,control,0", "T,0,10,X,d,b,target,1", "O,0,10,Y,d,a,target,0",
             "A,0,10,Z,d,a,history,0", "M,0,10,Y,d,c,control,0"]),
            (set(), {"Z"}, {"X", "Y"}))

    def test_plan_records_overlap_without_claiming_actual_use(self):
        self.tables(["A,2,3,search,planned,,x,0"], ["A,0,10,X,d,b,target,0"])
        for flags in ([], ["--all", "--exclude", "target:search"]):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(ao.main(self.args + flags + ["--summary", "target:search"]), 0)
            text = out.getvalue()
            self.assertIn("nominal logged overlap 1.000 of 10.000 s", text)
            self.assertIn("search, planned", text)
            self.assertIn("known logged overlap at all allowed clock shifts: 1/1", text)
            self.assertIn("A planned entry does not confirm actual use.", text)
            for phrase in ("earlier use", " used ", "same sound was used", "use not written down"):
                self.assertNotIn(phrase, text)

    def cli(self, *flags):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(ao.main(self.args + list(flags)), 0)
        return out.getvalue()

    def test_count_questions_for_disjoint_ambiguous_search(self):
        for size in (1, 2):
            self.tables(["either,20,30,search,read,,x,0"],
                        ["A,0,10,X,d,a,target,0", "C,0,10,Y,e,b,target,0"][:size],
                        ["either,A", "either,B"])
            summary = self.cli("--summary", "target:search")
            self.assertIn("? no unambiguous record", summary)
            self.assertIn(f"with an open question: {size} encounters on {size} dates", summary)
            self.assertNotIn("no unambiguous record", self.cli())
            if size == 1:
                self.assertNotIn("with an open question", self.cli())

    def test_preserve_positive_ticks_in_both_display_lines(self):
        self.tables(["A,9.999999,11,search,planned,,x,0"], ["A,0,10,X,d,a,target,0"])
        summary = self.cli("--summary", "target:search")
        self.assertIn("nominal logged overlap 0.000001 of 10.000 s", summary)
        self.assertIn("0.000001 s  search, planned", summary)
        self.assertIn("used 0.000 of 10.000 s", self.cli())
        self.tables(["A,0,1,search,read,,x,0"], ["A,0,0.0005,X,d,a,target,0"])
        self.assertIn("0.000500 of 0.000500 s", self.cli("--summary", "target:search"))

    def test_search_coverage_among_misses_only(self):
        rows = ["A,0,10,score,scored,,x,0", "B,20,30,search,planned,,x,0",
                "C,0,1,search,read,,x,0", "either,30,40,search,read,,x,0"]
        self.tables(rows, ["A,0,10,X,d,a,target,0", "B,0,10,X,d,a,target,0",
                           "A,0,10,X,d,b,target,0", "B,0,10,Y,d,a,target,0",
                           "C,0,10,Z,d,a,target,0", "A,0,10,Z,d,b,target,0",
                           "D,0,10,W,d,a,target,0"], ["either,A", "either,E"])
        summary = self.cli("--summary", "target:search")
        self.assertIn("no match in supplied logs: 2/4", summary)
        self.assertIn("of these, 1/2 lack an unambiguous timed search", summary)
        self.assertNotIn("of these,", self.cli())
        self.tables(rows[:1], ["A,0,10,X,d,a,target,0"])
        self.assertIn("of these, 1/1 lack", self.cli("--summary", "target:search"))
        self.tables(rows[2:3], ["C,0,10,Z,d,a,target,0"])
        self.assertNotIn("of these,", self.cli("--summary", "target:search"))

    def test_empty(self):
        self.assertEqual(self.groups([], []), (set(), set(), set()))
        self.assertEqual(self.groups([], ["A,0,10,x,d,b,target,0"]), (set(), {"x"}, set()))

    def test_summary_is_opt_in_and_counts_dates_within_groups(self):
        self.tables(["A,0,10,search,read,,x,0"],
                    ["A,0,10,X,d1,a,target,0", "A,0,10,Y,d2,a,target,0", "A,0,10,Z,d1,a,target,0",
                     "B,0,10,W,d1,b,target,0", "A,11,12,Q,d1,c,target,0"])

        def run(*extra):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(ao.main(self.args + list(extra)), 0)
            return out.getvalue()

        legacy = run("--exclude", "target:search")
        self.assertNotIn("target:search by encounter", legacy)
        for flags in ([], ["--exclude", "target:search"], ["--all", "--exclude", "any:score"]):
            out = run(*flags, "--summary", "target:search")
            self.assertIn("known logged overlap at all allowed clock shifts: 3/5 encounters (distinct dates: 2)", out)
            self.assertIn("unresolved (including missing target): 1/5 encounters (distinct dates: 1)", out)
            self.assertIn("no match in supplied logs: 1/5 encounters (distinct dates: 1)", out)
            self.assertIn("cannot establish independence", out)


if __name__ == "__main__":
    unittest.main()
