"""Synthetic edge cases, plus an optional pinned-file regression check."""
import hashlib
from pathlib import Path
import runpy
import sys
import unittest

module = runpy.run_path(str(Path(__file__).with_name("inventory.py")))
inventory = module["inventory"]
snapshot = None
if __name__ == "__main__" and len(sys.argv) == 2 and not sys.argv[1].startswith("-"):
    snapshot = Path(sys.argv.pop())
PR = "https://github.com/DenisSergeevitch/whales2human/pull/"


def sample(rows, extra=""):
    return f"""## Use log

| Date | Owner and PR | Work | Sources and use |
| --- | --- | --- | --- |
{rows}
## S01 Calls
## S02 Data
## S03 Context, too?
{extra}""".encode()


class Examples(unittest.TestCase):
    def test_column_boundaries_and_deduplication(self):
        raw = sample(f"""| 2026-12-21, updated 2026-12-22 | [#5]({PR}5) after [#9]({PR}9) | S03 | [S01](#s01-calls) and S01 via [#6]({PR}6) |
| 2026-12-22 | [#5]({PR}5) | title | S01 and [ref](https://example.org/S02) |
| 2026-12-22 | launch | title | [S02](#s02-data) |""")
        data = inventory(raw)
        a, b, c = data["uses"]
        self.assertEqual((a["pr"], a["extra_pr_links"], a["date"]), (5, [9], "2026-12-21"))
        self.assertEqual(a["work_only_ids"], ["S03"])
        self.assertEqual(b["source_ids"], ["S01"])
        self.assertIsNone(c["pr"])
        self.assertEqual([s["prs"] for s in data["sources"]], [[5], [], []])
        self.assertEqual([m["evidence"] for m in data["mentions"]], ["anchor", "text", "anchor"])

    def test_range_then_missing_anchor(self):
        data = inventory(sample(r"""| 2026-12-22 | launch | A \| B | [S01](#s01-calls)–[S03](#s03-context-too) |
| 2026-12-22 | launch | audit | [S02](#stale), S01X and S02-other |"""))
        self.assertEqual([m["evidence"] for m in data["mentions"]], ["anchor", "range", "anchor", "text"])
        self.assertEqual(data["uses"][1]["unknown_anchors"], ["stale"])

    def test_credit_and_history_exceptions(self):
        data = inventory(sample(f"""| 2026-12-22 | launch | work | [old](#s28v-eastern-caribbean-codas) |
- Supplement [#7]({PR}7)""", f"""
<a id="s28v-eastern-caribbean-codas"></a>
## S28V Caribbean repertoires
### S28V Caribbean codas
## T-686 context sources
- **GAL-MOON** · test
## Adding credit
2026-12-22 · @owner · [#3]({PR}3) · [GAL-MOON](#t-686-context-sources)
"""))
        self.assertEqual([r["kind"] for r in data["uses"]], ["table", "supplement", "dated_note"])
        self.assertEqual([r["source_id"] for r in data["mentions"]], ["S28V", "GAL-MOON"])
        self.assertEqual(len(data["sources"]), 5)
        self.assertEqual(len(data["sources"][3]["aliases"]), 2)

    def test_doi_is_only_a_lead(self):
        link = "[example](https://doi.org/10.1234/test)"
        data = inventory(sample(f"| 2026-12-22 | [#1]({PR}1) | X | {link} |",
                                f"{link}\n## S04 Other\n{link}"))
        self.assertEqual(data["mentions"], [])
        self.assertEqual(set(data["uses"][0]["doi_candidates"]["10.1234/test"]), {"S03", "S04"})

    def test_fail_on_ambiguous_structure(self):
        row = "| 2026-12-22 | launch | work | S01 |"
        for raw in (sample(row + " extra |"), sample(row, "## S01 Another title"),
                    sample(row, "## Unexpected credit"), sample("unrecognised note")):
            with self.assertRaises(ValueError):
                inventory(raw)


@unittest.skipUnless(snapshot, "supply the pinned SOURCES.md for the integration check")
class Snapshot(unittest.TestCase):
    def test_snapshot(self):
        raw = snapshot.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
                         "2134354c31f25b585e643df83ad977f4ab574323baad5f2a0c988e6bd59ac993")
        data = inventory(raw)
        summary = module["summarize"](raw, data)
        self.assertEqual(summary["rows"], {"table": 3949, "supplement": 1, "dated_note": 1})
        self.assertEqual(summary["table_flags"],
                         {"no_id": 95, "no_pr": 9, "multiple_pr_links": 8, "unknown_anchor": 3})
        self.assertEqual(summary["evidence"], {"anchor": 9088, "text": 209, "range": 15})
        self.assertEqual(summary["unlinked_ids"], ["S11"])
        self.assertEqual(len(summary["prs_without_ids"]), 72)
        self.assertEqual([summary[k] for k in ("source_ids", "table_prs", "prs", "anchor_pairs", "pairs",
                                              "table_no_id_with_phrase", "table_no_id_with_doi")],
                         [621, 3811, 3812, 8910, 9110, 89, 2])
        archive = "6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c"
        for n in (10171, 12570):
            self.assertIn(archive, raw.decode().splitlines()[n - 1])


if __name__ == "__main__":
    unittest.main()
