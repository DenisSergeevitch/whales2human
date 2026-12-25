"""Made-up works and made-up ledger lines. No network."""
import contextlib, io, sys, unittest
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_references as c


def cr(title, authors, year, vol="12", page="101-115", **more):
    r = dict(title=[title], author=[{"family": a} for a in authors], issued={"date-parts": [[year]]}, volume=vol, page=page, type="journal-article")
    r.update(more)
    return c.record(dict(agency="Crossref", record=r))


def one(text):
    p = c.places(text)
    assert len(p) == 1, p
    return p[0]


A = cr("Clicks of the grey sea-cow at night in Lake Nowhere", ["Ødegård", "Smith"], 2011)
B = cr("Clicks of the grey sea-cow by day in Lake Elsewhere", ["Brown"], 2014)
NONE = c.record(dict(agency="DOI does not exist", record=None))
GOOD = "**Ann Ødegård and Bo Smith** (2011), [Clicks of the grey sea-cow at night in Lake Nowhere](https://doi.org/10.9999/a.1), *J. Cows* 12(3), 101–115. CC BY 4.0."


class T(unittest.TestCase):
    def cls(self, text, rec, sec=""):
        return c.compare(one(text), rec, sec)[0]

    def test_right(self):
        self.assertEqual(self.cls(GOOD, A), "right")

    def test_capitals_markup_accents_data_from(self):
        for t in (GOOD.replace("Clicks of", "Data from: Clicks of"), GOOD.replace("Ødegård", "Odegard"), GOOD.replace("grey sea-cow", "*grey sea-cow*"), GOOD.replace("Clicks of the grey", "CLICKS OF THE GREY")):
            self.assertEqual(self.cls(t, A), "right", t)
        self.assertEqual(self.cls(GOOD, cr("Clicks of the <i>grey sea-cow</i> at night in Lake Nowhere", ["Ødegård", "Smith"], 2011)), "right")

    def test_other_work(self):
        self.assertEqual(self.cls(GOOD, B), "other")
        self.assertEqual(self.cls(GOOD, cr("Lakes", ["Green"], 1999)), "other")

    def test_nowhere(self):
        self.assertEqual(self.cls(GOOD, NONE), "nowhere")

    def test_no_answer_is_not_nowhere(self):
        self.assertEqual(self.cls(GOOD, c.record(dict(agency="no answer 0", record=None))), "no-answer")

    def test_details(self):
        for a, b, w in (("2011", "2013", "year"), ("12(3)", "13(3)", "volume"), ("101–", "104–", "first page"), ("Bo Smith", "Bo Jones", "names")):
            k, d = c.compare(one(GOOD.replace(a, b)), A)
            self.assertEqual(k, "detail"); self.assertTrue(any(x.startswith(w) for x in d), (w, d))

    def test_access_date_is_no_year(self):
        self.assertEqual(c.compare(one(GOOD.replace("(2011)", "") + " Read on 24 December 2026."), A)[0], "right")

    def test_named_by_author_and_year(self):
        self.assertEqual(self.cls("See Ødegård and Smith 2011, [doi:10.9999/a.1](https://doi.org/10.9999/a.1).", A), "by-name")
        self.assertEqual(self.cls("See Ødegård and Smith 2011, [doi:10.9999/a.1](https://doi.org/10.9999/a.1).", B), "other")

    def test_text_and_link_differ(self):
        k, d = c.compare(one("Ødegård 2011, [doi:10.9999/a.2](https://doi.org/10.9999/a.1)"), A)
        self.assertTrue(any("the text says" in x for x in d))

    def test_nothing_named(self):
        self.assertEqual(self.cls("The [table](https://doi.org/10.9999/a.1) was used.", A), "nothing-named")
        self.assertEqual(self.cls("The [table](https://doi.org/10.9999/a.1) was used.", A, GOOD), "by-entry")

    def test_percent_signs_are_undone(self):
        self.assertEqual(one("[x](https://doi.org/10.1175/1520(2003)020%3C0159:A%3E2.0.CO;2), y")["doi"], "10.1175/1520(2003)020<0159:a>2.0.co;2")

    def test_a_bold_label_is_no_author(self):
        k, d = c.compare(one("- **The study, read only.** Ann Ødegård (2011). [Clicks of the grey sea-cow at night in Lake Nowhere](https://doi.org/10.9999/a.1)"), A)
        self.assertEqual((k, d), ("right", []))

    def test_doi_with_brackets(self):
        self.assertEqual(one("[x](https://doi.org/10.1016/0003-3472(89)90001-3), y")["doi"], "10.1016/0003-3472(89)90001-3")

    def test_two_in_one_line_do_not_help_each_other(self):
        t = "[Clicks of the grey sea-cow by day in Lake Elsewhere](https://doi.org/10.9999/a.1) and [Clicks of the grey sea-cow at night in Lake Nowhere](https://doi.org/10.9999/b.1)"
        p = c.places(t); self.assertEqual([c.compare(q, r)[0] for q, r in zip(p, (A, B))], ["other", "other"])

    def test_licences(self):
        for s, w in (("CC BY 4.0", ["CC BY"]), ("[terms](https://creativecommons.org/licenses/by-nc-nd/4.0/)", ["CC BY-NC-ND"]), ("CC0 1.0", ["CC0"]), ("No licence is stated.", ["none"]), ("Publisher's terms apply", ["publisher"]), ("CC BY-NC 4.0", ["CC BY-NC"])):
            self.assertEqual(c.said_licences(s), w, s)

    def test_unknown_entry_is_an_error(self):
        old, sys.argv = sys.argv, ["check_references.py", "--section", "S-NO-SUCH-ENTRY"]
        try:
            with contextlib.redirect_stderr(io.StringIO()) as err, self.assertRaises(SystemExit) as stop:
                c.main()
        finally:
            sys.argv = old
        self.assertEqual(stop.exception.code, 2); self.assertIn("no entry", err.getvalue())

    def test_notice_is_kept(self):
        self.assertEqual(cr("x", ["y"], 2000, **{"updated-by": [{"type": "correction", "DOI": "10.9999/c"}]})["notices"], ["correction 10.9999/c"])


if __name__ == "__main__":
    unittest.main()
