"""What fetch.py does when a table is there already or a download fails. No network.  python3 test_fetch.py"""
import gzip
import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import fetch

GOOD, BAD = b"hour,radar_east\n1,2\n", b"hour,radar_east\n1,3\n"


class Save(unittest.TestCase):
    def setUp(self):
        private = tempfile.TemporaryDirectory()
        self.addCleanup(private.cleanup)
        self.path = Path(private.name) / "radar.csv.gz"
        patch = mock.patch.dict(fetch.SHA_TEXT, {"radar.csv.gz": hashlib.sha256(GOOD).hexdigest()})
        patch.start()
        self.addCleanup(patch.stop)

    def left(self):
        return sorted(p.name for p in self.path.parent.iterdir())

    def test_new_table(self):
        fetch.save(self.path, GOOD)
        self.assertEqual((gzip.decompress(self.path.read_bytes()), self.left()), (GOOD, ["radar.csv.gz"]))

    def test_changed_source_writes_nothing(self):
        with self.assertRaises(SystemExit):
            fetch.save(self.path, BAD)
        self.assertEqual(self.left(), [])

    def test_same_table_is_not_touched(self):
        self.path.write_bytes(gzip.compress(GOOD, 1))
        before = self.path.read_bytes()
        fetch.save(self.path, GOOD)
        self.assertEqual((self.path.read_bytes(), self.left()), (before, ["radar.csv.gz"]))

    def test_other_table_is_kept(self):
        self.path.write_bytes(gzip.compress(BAD))
        before = self.path.read_bytes()
        with self.assertRaises(SystemExit):
            fetch.save(self.path, GOOD)
        self.assertEqual((self.path.read_bytes(), self.left()), (before, ["radar.csv.gz"]))

    def test_broken_table_is_kept(self):
        self.path.write_bytes(gzip.compress(GOOD)[:15])
        before = self.path.read_bytes()
        with self.assertRaises(SystemExit):
            fetch.save(self.path, GOOD)
        self.assertEqual((self.path.read_bytes(), self.left()), (before, ["radar.csv.gz"]))

    def test_interrupted_write_leaves_nothing(self):
        def half(path, data):
            with open(path, "wb") as f:
                f.write(data[:5])
            raise KeyboardInterrupt
        with mock.patch.object(Path, "write_bytes", half), self.assertRaises(KeyboardInterrupt):
            fetch.save(self.path, GOOD)
        self.assertEqual(self.left(), [])

    def test_second_writer_does_not_replace_the_first(self):
        link = fetch.os.link

        def late(new, path):
            path.write_bytes(gzip.compress(BAD))
            link(new, path)
        with mock.patch.object(fetch.os, "link", late), self.assertRaises(SystemExit):
            fetch.save(self.path, GOOD)
        self.assertEqual((gzip.decompress(self.path.read_bytes()), self.left()), (BAD, ["radar.csv.gz"]))

    def test_failed_download_leaves_the_table(self):
        self.path.write_bytes(gzip.compress(BAD))
        before = self.path.read_bytes()
        with mock.patch.object(fetch, "HERE", self.path.parent), mock.patch.object(fetch.urllib.request, "urlopen", side_effect=OSError("down")), \
                mock.patch.dict("sys.modules", netCDF4=mock.Mock()), self.assertRaises(SystemExit):
            fetch.radar()
        self.assertEqual((self.path.read_bytes(), self.left()), (before, ["radar.csv.gz"]))


if __name__ == "__main__":
    unittest.main()
