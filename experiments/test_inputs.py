"""Offline release checks. Run with python3 -I experiments/test_inputs.py."""
import hashlib
from pathlib import Path
from runpy import run_path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
DIALOGUES = "S01/sperm-whale-dialogues.csv"
BIRTH = "S05/Haifa_annotations.csv"
CSV = (b"REC,nClicks,TsTo,ICI1,ICI2,ICI3,ICI4,ICI5,ICI6,ICI7,ICI8\n"
       b"sw106a001,9,0,.05,.05,.05,.05,.05,.05,.05,.11\n")
BIRTH_CSV = ("Recording,TfS,SegmentWhale," + ",".join(f"ICI{i}" for i in range(1, 40))
             + "\nCETI23-277,1,1," + ".05," * 7 + ".11" + ",0" * 31 + "\n").encode()


class ReleaseChecks(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.scripts = self.root / "scripts"
        self.scripts.mkdir()
        for name in ("check_inputs.py", "closing.py", "dive.py", "newborn_contact.py",
                     "endings_followup.py", "endings_rescore.py"):
            shutil.copy(HERE / name, self.scripts)
        self.manifest = self.scripts / "inputs.sha256"
        self.launch = self.scripts / "launch-files.txt"

    def pin(self, key, data, *, launch=True):
        with self.manifest.open("a", encoding="ascii") as f:
            print(hashlib.sha256(data).hexdigest(), key, sep="  ", file=f)
        if launch:
            with self.launch.open("a", encoding="ascii") as f:
                print(key, file=f)
        path = self.root / key
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(data)
        return path

    def cli(self, name, *args):
        return subprocess.run([sys.executable, "-I", "-S", self.scripts / name, *args],
                              cwd=self.root, text=True, capture_output=True)

    def test_select_collection_and_report_missing_and_changed_files(self):
        self.pin(DIALOGUES, CSV)
        self.pin("S04/example.xls", b"v1").write_bytes(b"v2")
        self.pin("S06/example.mat", b"v1").unlink()
        good = self.cli("check_inputs.py", self.root, "S01")
        self.assertEqual(good.returncode, 0, good.stderr)
        all_files = self.cli("check_inputs.py", self.root)
        self.assertNotEqual(all_files.returncode, 0)
        self.assertIn("S04/example.xls", all_files.stderr)
        self.assertIn("S06/example.mat", all_files.stderr)

    def test_unknown_selection_cannot_pass_as_zero_files(self):
        self.pin(DIALOGUES, CSV)
        bad = self.cli("check_inputs.py", self.root, "S99")
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("S99", bad.stderr)

    def test_only_launch_files_count_even_with_later_inputs_present(self):
        self.pin("S06/sw16_103aprh10.mat", b"later", launch=False)
        self.pin("S06/launch.mat", b"launch")
        self.pin("retag.csv", b"later", launch=False).unlink()
        (self.root / "S06/array.wav").write_bytes(b"later")
        for selection in ((), ("S06",)):
            result = self.cli("check_inputs.py", self.root, *selection)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("1/1 launch", result.stdout)
            self.assertIn("unlisted files ignored", result.stdout)
        bad = self.cli("check_inputs.py", self.root, "S06/sw16_103aprh10.mat")
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("Unknown input selection", bad.stderr)

    def test_launch_inventory_matches_the_release(self):
        keys = (HERE / "launch-files.txt").read_text().splitlines()
        shared = {line.split()[1] for line in (HERE / "inputs.sha256").read_text().splitlines()}
        self.assertEqual(len(keys), 44)
        self.assertEqual(len(set(keys)), 44)
        self.assertTrue(set(keys) <= shared)
        self.assertEqual(sum(k.startswith("S06/") for k in keys), 12)
        self.assertNotIn("S06/sw16_103aprh10.mat", keys)

    def test_study_sees_only_launch_and_its_own_supplement(self):
        self.pin(DIALOGUES, CSV)
        sensor = "S06/sw16_103aprh10.mat"
        self.pin(sensor, b"later", launch=False)
        self.pin("S06/unrelated.mat", b"another study", launch=False)
        extra = self.scripts / "study.sha256"
        extra.write_text(f"{hashlib.sha256(b'later').hexdigest()}  {sensor}\n")
        select = run_path(str(self.scripts / "check_inputs.py"))["study_manifest"]
        self.assertEqual(set(select()), {DIALOGUES})
        self.assertEqual(set(select(extra.name)), {DIALOGUES, sensor})
        self.assertEqual(set(select()), {DIALOGUES})

    def test_study_rejects_conflicts_and_duplicate_pins(self):
        self.pin(DIALOGUES, CSV)
        self.pin("retag.csv", b"later", launch=False)
        first, later = self.manifest.read_text().splitlines(keepends=True)
        extra = self.scripts / "study.sha256"
        for rows, reason in [(first, "Duplicate launch"), (later * 2, "Duplicate entry"),
                             (first.replace(DIALOGUES, "retag.csv"), "Conflicting hashes")]:
            with self.subTest(reason=reason):
                extra.write_text(rows)
                select = run_path(str(self.scripts / "check_inputs.py"))["study_manifest"]
                with self.assertRaisesRegex(ValueError, reason):
                    select(extra.name)

    def test_replay_manifests_keep_the_2016_sensor_separate(self):
        select = run_path(str(HERE / "check_inputs.py"))["study_manifest"]
        launch = set(select())
        for study, table in [("bend", "retag.csv"), ("pulse_turn_5s", "retagged/codas.csv")]:
            with self.subTest(study=study):
                files = set(select(study + ".sha256"))
                self.assertEqual(files, launch | {table, "S06/sw16_103aprh10.mat"})

    def test_missing_or_duplicate_launch_key_fails(self):
        self.pin(DIALOGUES, CSV)
        for extra in (DIALOGUES, BIRTH):
            self.launch.write_text(f"{DIALOGUES}\n{extra}\n")
            bad = self.cli("check_inputs.py", self.root)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn(extra, bad.stderr)

    def test_other_readers_verify_renamed_csv_before_parsing(self):
        self.pin(BIRTH, BIRTH_CSV)
        self.pin(DIALOGUES, CSV)
        for reader, key in (
            ("newborn_contact.audio", BIRTH),
            ("endings_rescore.calls", BIRTH),
            ("endings_followup.rows", DIALOGUES),
        ):
            with self.subTest(reader=reader):
                module, function = reader.split(".")
                renamed = self.root / "renamed.csv"
                shutil.copyfile(self.root / key, renamed)
                code = ("import sys, pathlib\n"
                        "sys.path.insert(0, str(pathlib.Path.cwd()))\n"
                        f"from scripts.{module} import {function}\n"
                        f"print(len(list({function}(pathlib.Path('renamed.csv')))))")
                cmd = [sys.executable, "-I", "-S", "-c", code]
                good = subprocess.run(cmd, cwd=self.root, text=True, capture_output=True)
                self.assertEqual(good.returncode, 0, good.stderr)
                self.assertEqual(good.stdout.strip(), "1")
                renamed.write_bytes(b"\xff")
                bad = subprocess.run(cmd, cwd=self.root, text=True, capture_output=True)
                self.assertNotEqual(bad.returncode, 0)
                self.assertIn(f"SHA-256 mismatch for {key}", bad.stderr)

    def test_select_individual_file_and_group_without_unrelated_data(self):
        self.pin("S03/example.csv", CSV)
        self.pin(DIALOGUES, CSV).unlink()
        self.pin("S04/example.xls", b"v1")
        for key in ("S03/example.csv", "S04/example.xls"):
            result = self.cli("check_inputs.py", self.root, key, "S04")
            self.assertEqual(result.returncode, 0, result.stderr)
        self.pin("S02/example.csv", CSV)
        (self.root / "S03/example.csv").write_bytes(b"changed")
        bad = self.cli("check_inputs.py", self.root, "S02", "S03/example.csv")
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("S03/example.csv", bad.stderr)

    def test_replay_needs_manifest_only_for_external_inputs(self):
        shutil.copy(HERE / "dive-events.csv", self.scripts)
        summary = self.cli("dive.py")
        self.assertEqual(summary.returncode, 0, summary.stderr)
        bad = self.cli("closing.py", "--dominica", "sample.csv")
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("inputs.sha256", bad.stderr)
        self.assertNotIn("Traceback", bad.stderr)

    def test_conflicting_versions_for_one_key_are_rejected(self):
        self.pin(DIALOGUES, CSV)
        self.pin(DIALOGUES, b"other release")
        bad = self.cli("check_inputs.py", self.root)
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn(DIALOGUES, bad.stderr)

    def test_renamed_dialogues_use_canonical_version(self):
        renamed = self.pin(DIALOGUES, CSV).rename(self.root / "copy.csv")
        result = self.cli("closing.py", "--dominica", renamed)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("1/1 within two", result.stdout)
        renamed.write_bytes(CSV + b"\n")
        changed = self.cli("closing.py", "--dominica", renamed)
        self.assertNotEqual(changed.returncode, 0)
        self.assertIn(DIALOGUES, changed.stderr)

    def test_wrong_worksheet_stops_before_optional_reader(self):
        self.pin("S04/sw140a_Coda_15.xls", b"original")
        key = "S04/sw140a_Coda_16.xls"
        path = self.pin(key, b"original")
        path.write_bytes(b"changed")
        result = self.cli("closing.py", "--may", path.parent)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(key, result.stderr)
        self.assertIn("SHA-256", result.stderr)

    def test_wrong_sensor_stops_before_optional_reader(self):
        dialogues = self.pin(DIALOGUES, CSV)
        self.pin("S06/sw14_106aprh10.mat", b"original")
        key = "S06/sw14_106bprh10.mat"
        path = self.pin(key, b"original")
        path.write_bytes(b"changed")
        (self.scripts / "dive-events.csv").write_text(
            "date,tag,dialogue_row,fast,descending,away\n"
            "2014-04-16,sw106a,2,1,1,1\n2014-04-16,sw106b,3,0,1,0\n")
        result = self.cli("dive.py", "--dialogues", dialogues, "--tags", path.parent)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(key, result.stderr)
        self.assertIn("SHA-256", result.stderr)


if __name__ == "__main__":
    unittest.main()
