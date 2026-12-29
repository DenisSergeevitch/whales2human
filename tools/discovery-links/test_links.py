"""Recount via report pairs and whole CSV rows. Also exercise ambiguous inputs."""
import argparse
from itertools import combinations
from pathlib import Path
import runpy
import tempfile
import unittest

api = runpy.run_path(str(Path(__file__).with_name("links.py")))
root = None


def name(slug):
    return "discoveries/" + slug + ".md"


class Small(unittest.TestCase):
    def test_same_pr_is_not_a_join_key(self):
        a, b, c = map(name, "abc")
        owner = "[#1](https://github.com/DenisSergeevitch/whales2human/pull/1)"
        rows = ["## Use log", f"| date | {owner} | [one]({a}#part) | [S01](#s01-one) |",
                f"| date | {owner} | [two]({b}) | [S02](#s02-two) see [other]({c}) |",
                "## S01 One", "## S02 Two"]
        r = api["references"]({a:"", b:"", c:"[One](../SOURCES.md#s01-one)"}, rows)
        self.assertEqual(r[c]["work"], [])
        self.assertEqual(api["project"](r, "linked")["shared"], [dict(reports=[a,c], ids=["S01"])])

    def test_no_inference_from_words(self):
        a, b = map(name, "ab")
        rows = ["## Use log", f"| date | launch | [one]({a}) | No overlap with S01. |", "## S01 One"]
        r = api["references"]({a:"", b:"[One](../SOURCES.md#s01-one)"}, rows)
        self.assertEqual(api["project"](r, "linked")["pairs"], 0)
        self.assertEqual(api["project"](r, "broad")["pairs"], 1)

    def test_manifest_conflict(self):
        read = api["manifest"]
        header = "recording,file,bytes,sha256\n"
        k = "T.20260101T010101Z"
        row = f"{k},sounds/{k}.wav,7," + "a"*64 + "\n"
        with self.assertRaises(ValueError):
            read(header + row*2)
        x = read(header + row)
        for corrupted in [row.replace(",7,", ",8,"), row.replace(k, "T.20260102T010101Z")]:
            with self.assertRaises(ValueError):
                api["compare"](x, read(header + corrupted))

    def test_wrong_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "README.md").write_bytes(b"other edition")
            with self.assertRaisesRegex(ValueError, "README.md"):
                api["snapshot"](Path(tmp))


class Pinned(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pages, cls.ledger, cls.lists, cls.tables = api["snapshot"](root)
        cls.r = api["references"](pages, cls.ledger)
        cls.graphs = {k: api["project"](cls.r, k) for k in ("direct", "linked", "broad")}

    def test_pair_by_pair(self):
        # Direct intersections instead of projecting a source onto its incident reports.
        counts = {"direct": (96, 162), "linked": (147, 318), "broad": (153, 345)}
        for k, graph in self.graphs.items():
            ids = {}
            for path, item in self.r.items():
                ids[path] = set(item["direct_lines"])
                for row in item["work"]:
                    if k != "direct":
                        ids[path].update(row["links"])
                    if k == "broad":
                        ids[path].update(row["tokens"])
            ref = {(a,b): ids[a] & ids[b] for a,b in combinations(sorted(ids), 2) if ids[a] & ids[b]}
            self.assertEqual({tuple(s["reports"]): set(s["ids"]) for s in graph["shared"]}, ref)
            self.assertEqual((sum(map(len, ids.values())), len(ref)), counts[k])

    def test_six_words(self):
        words = {r["line"]:r["tokens"] for p in self.r.values() for r in p["work"] if r["tokens"]}
        self.assertEqual(words, {209:["S-AEON","S2802W","S470M","SADEON","SDCLDE15"], 3654:["S10"]})
        self.assertIn("Zero audio overlap with", self.ledger[208])
        self.assertIn("Figure S10", self.ledger[3653])
        edges = {k: {tuple(r["reports"]) for r in g["shared"]} for k,g in self.graphs.items()}
        extra = edges["broad"] - edges["linked"]
        self.assertEqual(len(extra), 27)
        self.assertTrue(all(name("dual-viewpoint-ipi") in e for e in extra))
        self.assertNotIn(tuple(sorted([name("slow-click-listeners"), name("own-pace")])), edges["broad"])

    def test_examples(self):
        shared = {tuple(s["reports"]):s["ids"] for s in self.graphs["linked"]["shared"]}
        self.assertEqual(shared[name("pace-of-the-hour"),name("two-landers")], ["SADEON"])
        self.assertEqual(shared[name("slow-click-audience"),name("slow-click-listeners")], ["S-AEONL"])
        self.assertIn("same 9,379 recordings", self.ledger[1677])
        self.assertIn("June to October 2018", self.ledger[1709])
        self.assertIn("28 October to 16 November 2019", self.ledger[2591])

    def test_recording_keys(self):
        a, b = map(api["manifest"], self.lists)
        k = api["key_check"](self.tables, a, b)
        self.assertEqual((k["bout_keys"], k["peak_keys"], k["common_keys"]), (890, 3567, 370))
        self.assertEqual([r["common"] for r in k["by_season"].values()], [137, 126, 107])
        self.assertEqual((k["with_listener_label"], k["with_listener_label_in_both_lists"]), (358, 29))
        self.assertEqual(k["outside_second_list"], 340)
        with self.assertRaisesRegex(ValueError, "coverage"):
            api["key_check"](self.tables, a, {**b, "unknown": {}})

    def test_full_rows(self):
        a,b = [s.splitlines()[1:] for s in self.lists]
        same = sorted([i,b.index(row)+2] for i,row in enumerate(a,2) if row in b)
        result = api["compare"](*map(api["manifest"], self.lists))
        self.assertEqual(same, result["manifest_lines"])
        self.assertEqual((len(a),len(b),len(same),len(set(a+b))), (890,287,30,1147))
        self.assertEqual(result["common_days"], 52)
        self.assertEqual(result["days_with_common_files"], 22)
        self.assertEqual(result["shared_by_recorder"], {"AMAR370":12, "AMAR700":18})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path)
    args, other = parser.parse_known_args()
    root = args.snapshot
    unittest.main(argv=[__file__, *other])
