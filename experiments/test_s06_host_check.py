"""Offline checks for filename and checksum associations in the S06 catalogue audit."""
import json
import sys
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s06_host_check as check

TAG = "one.mat"
OTHER = "two.mat"
FIRST = "a" * 64
SECOND = "b" * 64


class PinsTest(unittest.TestCase):
    def read(self, text, name="sources.md"):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            (path / name).write_text(text, encoding="utf8")
            with patch.object(check, "ROOT", path), patch.object(check.subprocess, "run") as ls:
                ls.return_value.stdout = name + "\0"
                return check.pins([TAG, OTHER])

    def test_reports_incomplete_checkout(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(check, "ROOT", Path(folder)):
            with patch.object(check.subprocess, "run") as ls, patch("sys.stderr") as err:
                ls.return_value.stdout = "absent.md\0image.png\0"
                self.assertEqual(check.pins([TAG]), {TAG: set()})
                err.write.assert_any_call("Partial scan: could not read 1 tracked text files.")

    def test_source_links_separate_nearby_hashes(self):
        for prefix in ("", "../../SOURCES.md"):
            with self.subTest(prefix=prefix):
                line = (f"[S06]({prefix}#s06-depth-and-posture) `{TAG}` SHA-256 `{FIRST}` "
                        f"and [S19A]({prefix}#s19a-retagged-deployment) SHA-256 `{SECOND}`")
                self.assertEqual(self.read(line)[TAG], {FIRST})

    def test_hash_before_name_and_another_file_on_same_line(self):
        found = self.read(f"{FIRST}  {TAG}, {OTHER} {SECOND}", "pins.sha256")
        self.assertEqual(found, {TAG: {FIRST}, OTHER: {SECOND}})

    def test_keep_conflicts_and_ordinary_links(self):
        line = f"{TAG} [review](notes.md) {FIRST} or {SECOND}"
        self.assertEqual(self.read(line)[TAG], {FIRST, SECOND})
        self.assertEqual(self.read(f"{TAG} {FIRST}\n{SECOND} {TAG}")[TAG], {FIRST, SECOND})

    def test_distance_limit(self):
        self.assertEqual(self.read(TAG + " " * 200 + FIRST)[TAG], {FIRST})
        self.assertEqual(self.read(TAG + " " * 201 + FIRST)[TAG], set())

    def test_mapping_keys_own_their_digests(self):
        pairs = f"'S01/a.csv':'{SECOND}', 'S06/{TAG}':'{FIRST}', 'S58B/b.csv':'{SECOND}'"
        for quote, name in (("'", "pins.py"), ('"', "pins.json")):
            with self.subTest(name=name):
                text = "{" + pairs.replace("'", quote) + "}"
                self.assertEqual(self.read(text, name)[TAG], {FIRST})

    def test_repeated_mapping_key_remains_a_conflict(self):
        text = f"pins = {{'{TAG}': '{FIRST}', '{TAG}': '{SECOND}'}}"
        self.assertEqual(self.read(text, "pins.py")[TAG], {FIRST, SECOND})

    def test_table_checksum_before_named_sensor_files(self):
        text = (f"S19A `retag.csv` (SHA-256 `{SECOND}`), then S06 files listed "
                f"in `inputs.sha256`: `{TAG}` (`{FIRST}`), `{OTHER}` (`{SECOND}`)")
        self.assertEqual(self.read(text), {TAG: {FIRST}, OTHER: {SECOND}})

    def test_manifest_digest_does_not_belong_to_a_file_it_lists(self):
        for prefix in ("LF digest of the manifest", "[files](../files.sha256), whose SHA-256 is"):
            with self.subTest(prefix=prefix):
                text = f"{prefix} `{SECOND}`. Exclude `{TAG}`. Use `{OTHER}`, SHA-256 `{FIRST}`."
                self.assertEqual(self.read(text), {TAG: set(), OTHER: {FIRST}})

    def test_ordered_names_and_digests(self):
        text = f"Read {TAG} and {OTHER}, SHA-256 {FIRST} and {SECOND}."
        self.assertEqual(self.read(text), {TAG: {FIRST}, OTHER: {SECOND}})
        mixed = f"LF digest of the manifest {SECOND}. {text} {TAG}: {SECOND}"
        self.assertEqual(self.read(mixed), {TAG: {FIRST, SECOND}, OTHER: {SECOND}})

    def test_ambiguous_digest_list_keeps_conflicts(self):
        text = f"{TAG} and {OTHER}, SHA-256 {FIRST} and {SECOND} and {FIRST}"
        self.assertEqual(self.read(text)[OTHER], {FIRST, SECOND})

    def test_conflicting_pin_blocks_an_otherwise_valid_download(self):
        data = b"sensor"
        digest = sha256(data).hexdigest()
        pins = self.read(f"'{TAG}': '{digest}'\n'{TAG}': '{SECOND}'", "pins.py")
        catalogue = [{"filename": TAG, "id": "1", "content_details": {"sha256_hash": digest}}]
        with (
            tempfile.TemporaryDirectory() as folder,
            patch.object(check, "get", side_effect=[(200, json.dumps(catalogue)), (200, data)]),
            patch.object(check, "pins", return_value={TAG: pins[TAG]}),
            patch.object(sys, "argv", ["check", "--out", folder, "--download", TAG]),
            patch("builtins.print"),
        ):
            with self.assertRaises(SystemExit) as error:
                check.main()
            self.assertEqual(error.exception.code, 1)
            self.assertFalse((Path(folder) / TAG).exists())


if __name__ == "__main__":
    unittest.main()
