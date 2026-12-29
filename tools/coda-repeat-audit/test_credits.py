"""Exercise the credit screen and verify its pinned totals."""
from pathlib import Path
import runpy
import sys
import tempfile
import unittest

api = runpy.run_path(str(Path(__file__).with_name("credits.py")))
extract, pairs = api["extract"], api["pairs"]


class Credits(unittest.TestCase):
    def test_repeated_line_and_table(self):
        token = "b" * 64
        lines = ["SHA-256", token, token, "| file | SHA-256 |", "| x | " + token + " |",
                 "SHA-256 " + token]
        all_hex, strict, nearby, *_ = extract(lines, {1:"S1", 2:"S1", 3:"S2", 4:"S3", 5:"S3"})
        self.assertEqual(len(pairs(all_hex)), 3)
        self.assertEqual(pairs(strict), set())
        self.assertEqual(pairs(nearby), {("S1", "S3")})

    def test_doi_matching(self):
        lines = ["[a](https://doi.org/10.1234/Ab(x))", "[b](https://doi.org/10.1234/ab%28x%29)",
                 "https://doi.org/10.1234/ab(x)", "[a](https://doi.org/10.1234/Ab(x))"]
        *_, normalized, literal, _ = extract(lines, {1:"S1", 2:"S2", 3:"S3", 4:"S1"})
        self.assertEqual(pairs(normalized), {("S1", "S2")})
        self.assertEqual(pairs(literal), set())

    def test_changed_ledger(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "SOURCES.md"
            path.write_text("changed", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                api["load"](path, api["LEDGER"])

    def test_pinned(self):
        lines = api["load"](ledger, api["LEDGER"])
        _, owners, _ = api["catalogue"](lines)
        hashes, _, near, doi, literal, _ = extract(lines, owners)
        h, d = pairs(near), pairs(doi)
        self.assertEqual(h, pairs(hashes))
        self.assertEqual((len(h & d), len(h - d), len(d - h)), (71, 44, 316))
        self.assertEqual((len(near), len(doi), len(pairs(literal))), (407, 735, 382))
        self.assertIn(("S19A", "SP1"), h & d)
        self.assertNotIn(("S06", "S19A"), h | d)
        self.assertEqual(api["examples"](near, doi)["clicks"]["pairs_with_common_doi"], 0)


ledger = Path("SOURCES.md")
if __name__ == "__main__":
    if len(sys.argv) == 2 and not sys.argv[1].startswith("-"):
        ledger = Path(sys.argv.pop())
    unittest.main()
