"""Offline test for tools/relations.py: python3 -I tools/test_relations.py"""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import relations as r

FULL = {
    "Data": "[S06](../../SOURCES.md)", "For": "keepers of tags", "They say": "[missing](https://a.example)", "You can now": "see it", "Look here first": "Function: x",
    "Check it yourself": "run it", "One question": "keep it?", "Found by": "@finder", "Made by": "@Maker, 2027-01-02", "Way": "Program: tagtools, then archive: Dryad",
}  # fmt: skip


class Relations(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)

    def write(self, name, words):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(words, encoding="utf-8")
        return path

    def offer(self, name="tags/faults", small="", **lines):
        table = {k: "" for k in r.LINES} | FULL | lines
        path = self.write(f"relations/{name}.md", "\n".join(["# T", "| | |", "| --- | --- |", *(f"| {k} | {v} |" for k, v in table.items()), "", small]) + "\n")
        return r.Offer(self.root, path)

    def say(self, word, who, day="2027-01-03", name="tags/faults"):
        self.write(f"relations/{name}/{'check' if 'old' in word else 'read'}-{who}.md", f"**{word}.** @{who}, {day}\n\nHow I did it.\n")

    def run_tool(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = r.main(list(args), self.root)
        return code, out.getvalue()

    def test_what_is_open_follows_from_what_is_there(self):
        for lines, want in (
            ({"They say": "", "You can now": ""}, ["scout"]),
            ({"You can now": ""}, ["choose"]),
            ({"Made by": ""}, ["make"]),
            ({"Made by": "", "Way": ""}, ["make", "way"]),
            ({"One question": ""}, ["ask"]),
            ({}, ["read", "check"]),
            ({"Way": ""}, ["read", "check", "way"]),
        ):
            self.assertEqual(self.offer(**lines).steps(), want)

    def test_ready_needs_three_people(self):
        self.say("Holds", "maker")
        self.say("Clear", "maker")
        self.assertEqual(self.offer().steps(), ["read", "check"])  # nobody judges what he made
        self.say("Holds", "b")
        self.say("Clear", "b")
        self.assertEqual(self.offer().steps(), ["read"])  # nor reads cold what he checked, in whatever order
        self.say("Clear", "c")
        self.assertTrue(self.offer().ready())
        self.assertIn("@b has checked it, a second one is welcome", self.run_tool()[1])
        self.assertIn("READY     relations/tags/faults.md: a person decides", self.run_tool()[1])

    def test_a_no_stops_it_until_it_is_mended(self):
        for no in ("Does not hold", "Not clear"):
            self.say("Holds", "b")
            self.say("Clear", "c")
            self.say(no, "d")
            self.assertEqual((self.offer().steps(), self.offer().ready()), (["mend"], False))
        mended = self.offer(**{"Made by": "@maker, 2027-01-02, 2027-01-05"})
        self.assertEqual(mended.steps(), ["read", "check"])  # the verdicts were on the old version

    def test_one_voice_and_a_no_holds_for_all(self):
        for name in ("tags/clocks", "whales/north"):
            self.say("Holds", "b", name=name)
            self.say("Clear", "c", name=name)
            self.offer(name)
        self.offer(Offered="2027-01-05 @d")
        self.assertIn("relations/tags/clocks.md: waits, relations/tags/faults.md is with this team", self.run_tool()[1])
        self.offer(**{"Offered": "2027-01-05 @d", "Came of it": "Used: in their program"})
        self.assertNotIn("waits", self.run_tool()[1])
        self.offer(**{"Offered": "2027-01-05 @d", "Came of it": "Declined"})
        self.assertNotIn("tags/", self.run_tool()[1])
        self.assertIn("READY     relations/whales/north.md", self.run_tool()[1])

    def test_what_a_team_asked_for_comes_first(self):
        for n in range(4):
            self.offer(f"tags/faults{n}")
        self.offer("codas/question", **{"They say": "[how many?](https://github.com/DenisSergeevitch/whales2human/issues/9)", "Look here first": ""})
        first = self.run_tool()[1].split("\n")[0]
        self.assertIn("make", first)
        self.assertIn("codas/question.md, a team has asked for it", first)

    def test_an_objection_stands_until_it_is_answered_in_its_own_file(self):
        self.offer()
        no = "**Not clear.** @c, 2027-01-04\n\nOf which data?\n"
        self.write("relations/tags/faults/check-b.md", "**Holds.** @b, 2027-01-04")
        self.write("relations/tags/faults/read-c.md", no)
        self.assertEqual(self.offer().steps(), ["mend"])
        self.write("relations/tags/faults/read-c.md", no + "\n**Mended.** @maker, 2027-01-04: the title names them.\n")
        self.assertEqual(self.offer().steps(), ["read"])

    def test_the_cold_reader_does_not_see_the_answer(self):
        self.offer()
        out = self.run_tool("cold", "relations/tags/faults.md")[1]
        self.assertIn("Function: x", out)
        self.assertIn("run it", out)
        self.assertIn("keep it?", out)
        self.assertNotIn("see it", out)

    def test_steps_for_a_source_or_for_a_plan_that_names_it(self):
        self.offer("tags/faults")
        self.offer("codas/twice", Data="[S060](../../SOURCES.md)")
        self.write("plan.md", "We use S06 and no other.")
        for what in ("S06", "plan.md"):
            out = self.run_tool(what)[1]
            self.assertIn("tags/faults", out)
            self.assertNotIn("codas/twice", out)

    def test_check_names_what_is_not_in_order(self):
        self.offer()
        self.assertEqual(self.run_tool("check"), (False, "1 offers, all in order\n"))
        for lines, word in (
            ({"Offered": "2027-01-05"}, "not checked by a second"),
            ({"They say": "it is missing"}, "no link"),
            ({"For": ""}, "'For' is empty"),
            ({"Made by": "@maker"}, "no date"),
            ({"Way": "Archive: someone@uni.example"}, "mail address"),
            ({"Came of it": "they wrote"}, "begins with one of"),
            ({"Look here first": "Corrected list: [these](#the-list)"}, "leads back to this page"),
            ({"Look here first": "Corrected list: [these](faults.md#the-list)"}, "leads back to this page"),
        ):
            self.offer(**lines)
            code, out = self.run_tool("check")
            self.assertTrue(code)
            self.assertIn(word, out)
        self.offer()
        self.write("relations/tags/faults/check-b.md", "It holds, I think")
        self.assertIn("check-b.md: must be", self.run_tool("check")[1])

    def test_use_and_seeds(self):
        self.offer()
        row = "| 2026-12-2{} | @{} · [#{}](x) | T | {} |\n"
        log = "".join(row.format(*v) for v in ((1, "a", 7, "[S06](#s06)"), (2, "b", 8, "S06 and S19A"), (2, "b", 9, "S19A, not S060"), (3, "a", 7, "S06 again")))
        self.write("SOURCES.md", f"## S06 Depth\n\n## S19A Tags\n\n## Use log\n\n| d | w | r | u |\n{log}\n## Which recordings overlap\n\n| 2026-12-29 | @z · #99 | T | S06 |\n")
        self.write("tools/known-faults.csv", "id,sources,fault,do,evidence,found_by\na,S06 S19A,skips,leave out,p,@x\nb,S19A,twice,count once,p,@y\n")
        self.write("discoveries/one.md", "uses S06")
        self.assertIn("S06: 2 merged contributions by 2 people cite it, 2026-12-21 to 2026-12-23", self.run_tool("use", "S06")[1])
        self.assertIn("findings that name it: 1: discoveries/one.md", self.run_tool("use", "S06")[1])
        self.assertEqual([(n, s, len(rows)) for n, s, rows in r.seeds(self.root, r.offers(self.root))], [(2, "S19A", 2)])

    def test_silence_is_no_success(self):
        self.offer(Offered="2027-01-05 @d")
        self.offer("whales/north", **{"Offered": "2027-01-05 @d", "Came of it": "Answer: thanks"})
        out = self.run_tool("score")[1]
        self.assertIn("Look here first, Function: Nothing yet 1", out)
        self.assertIn("Way, Program: Answer 1", out)

    def test_the_template_has_all_lines(self):
        self.assertEqual(tuple(r.Offer(r.ROOT, r.ROOT / "relations/TEMPLATE.md").line), r.LINES)


if __name__ == "__main__":
    unittest.main()
