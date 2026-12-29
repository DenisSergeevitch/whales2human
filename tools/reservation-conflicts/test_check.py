"""Synthetic groups only. Run from any working directory with Python 3.11+."""
import json
from pathlib import Path
import runpy
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing

SCRIPT = Path(__file__).resolve().with_name("check.py")
APP = runpy.run_path(str(SCRIPT))


def command(*args):
    return [sys.executable, "-I", "-B", str(SCRIPT), *map(str, args)]


class Queue(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.db = self.root / "queue"
        self.inventory = self.file("inventory", {
            "groups": {"g1": "candidate", "g2": "candidate", "g3": "candidate",
                       "g4": "uncertain", "g5": "prior", "g6": "candidate"},
            "views": {"v1": ["g1"], "v2": ["g1"], "v3": ["g2"], "v4": ["g3"],
                      "v5": ["g4"], "v6": ["g5"], "v7": ["g2", "g3"], "v8": ["g6"]},
        })
        APP["initialize"](self.db, self.inventory)
        self.first = self.snap("first")

    def snap(self, name):
        stamp = self.root / name
        APP["snapshot"](self.db, stamp)
        return stamp

    def file(self, name, obj):
        path = self.root / name
        path.write_text(json.dumps(obj), encoding="utf8")
        return path

    def plan(self, ticket, target, context=(), control=()):
        return self.file(ticket, dict(ticket=ticket, target=target,
                                      context=list(context), control=list(control)))

    def query(self, sql):
        with closing(sqlite3.connect(self.db)) as db:
            return db.execute(sql).fetchall()

    def submit(self, request, state, stamp=None):
        self.assertEqual(APP["submit"](self.db, stamp or self.first, request), state)

    def test_aliased_target_and_partial_overlap(self):
        self.submit(self.plan("r1", ["v1", "v2"]), "QUEUED")
        self.submit(self.plan("r2", ["v2", "v3"]), "CONFLICT", self.snap("second"))
        self.assertEqual(self.query("SELECT unit FROM pending"), [("g1",)])
        self.assertEqual(self.query("SELECT count(*) FROM items"), [(4,)])

    def test_context_control_and_multigroup(self):
        self.submit(self.plan("r1", ["v1"], ["v7"], ["v8"]), "QUEUED")
        snap = self.snap("second")
        for i, v in enumerate(["v3", "v4", "v8"], 2):
            self.submit(self.plan(f"r{i}", [v]), "CONFLICT", snap)
        self.assertEqual(self.query("SELECT count(*) FROM pending"), [(4,)])

    def test_unknown_prior_uncertain(self):
        self.submit(self.plan("r1", ["v1"], ["v999"]), "REVIEW")
        self.submit(self.plan("r2", ["v3"], control=["v6"]), "REVIEW")
        self.submit(self.plan("r3", ["v5"]), "REVIEW")
        self.assertEqual(self.query("SELECT count(*) FROM attempts"), [(3,)])
        self.assertEqual(self.query("SELECT * FROM pending"), [])

    def test_race(self):
        # Independent processes, one shared snapshot, different spellings and roles.
        plans = [self.plan("r1", ["v1", "v3"]), self.plan("r2", ["v4"], control=["v2"])]
        ps = [subprocess.Popen(command("submit", self.db, self.first, plan),
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
              for plan in plans]
        outputs = [(*p.communicate(timeout=15), p.returncode) for p in ps]
        self.assertCountEqual(outputs, [("CONFLICT\n", "", 1), ("QUEUED\n", "", 0)])
        self.assertEqual(self.query("SELECT count(*), count(DISTINCT seq) FROM pending"), [(2, 1)])
        self.assertEqual(self.query("SELECT decision, expected, observed FROM attempts ORDER BY seq"),
                         [("QUEUED", 0, 0), ("CONFLICT", 0, 1)])

    def test_stale_disjoint_and_repeat(self):
        self.submit(self.plan("r1", ["v1"]), "QUEUED")
        self.submit(self.plan("r2", ["v3"]), "STALE")
        snap = self.snap("second")
        self.submit(self.plan("r2", ["v4"]), "REPEAT", snap)
        self.submit(self.plan("r3", ["v3"]), "QUEUED", snap)

    def test_other_ledger(self):
        other = self.root / "other"
        APP["initialize"](other, self.inventory)
        self.assertEqual(APP["submit"](other, self.first, self.plan("r1", ["v1"])), "WRONG_LEDGER")
        with self.assertRaises(FileExistsError):
            APP["initialize"](self.db, self.inventory)

    def test_invalid_files_are_private(self):
        bad = self.root / "private-input"
        for text in ['{"ticket":"r1","target":["v1"],"context":[]}',
                     '{"ticket":"r1","target":["v1"],"context":[],"control":[],"score":0}',
                     '{"ticket":"r1","target":[],"context":[],"control":[]}',
                     '{"ticket":"r1","target":["v1"],"context":[],"context":[],"control":[]}',
                     '{"ticket":"r1","target":["v1","v1"],"context":[],"control":[]}']:
            bad.write_text(text, encoding="utf8")
            out = subprocess.run(command("submit", self.db, self.first, bad),
                                 capture_output=True, text=True, timeout=15)
            self.assertEqual((out.returncode, out.stdout, out.stderr), (2, "ERROR\n", ""))
        self.assertEqual(self.query("SELECT * FROM attempts"), [])

    def test_rollback_on_late_failure(self):
        with closing(sqlite3.connect(self.db)) as db:
            db.execute("CREATE TRIGGER fail BEFORE INSERT ON pending WHEN NEW.unit='g2' "
                       "BEGIN SELECT RAISE(ABORT,'simulated fault'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            APP["submit"](self.db, self.first, self.plan("r1", ["v1", "v3"]))
        for table in ("pending", "attempts", "items"):
            self.assertEqual(self.query(f"SELECT * FROM {table}"), [])

    def test_invalid_inventory(self):
        for links in [{"v1": []}, {"v1": ["g999"]}, {"v1": ["g1", "g1"]}]:
            inv = self.file("invalid", {"groups": {"g1": "candidate"}, "views": links})
            path = self.root / "bad"
            with self.assertRaises(ValueError):
                APP["initialize"](path, inv)
            self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main()
