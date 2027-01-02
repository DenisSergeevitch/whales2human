"""python3 tools/test_originals.py      made-up files from a server on this machine, no internet"""

import concurrent.futures
import contextlib
import hashlib
import http.server
import io
import pathlib
import sys
import tempfile
import threading
import unittest
import unittest.mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import originals

FILES = {"/a.csv": b"one,two\n1,2\n", "/b.wav": b"sound" * 1000, "/changed.csv": b"not what was pinned", "/no-length": b"long" * 1000, "/broken": b"cut off"}
ASKED = []  # paths, in the order in which they were fetched
DURING = {}  # what happens elsewhere while a path is being fetched
sha = lambda b: hashlib.sha256(b).hexdigest()


class Server(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        ASKED.append(self.path)
        DURING.get(self.path, lambda: None)()
        body = FILES.get(self.path)
        self.send_response(200 if body else 404)
        if self.path == "/broken":
            self.send_header("Transfer-Encoding", "chunked")
        elif self.path != "/no-length":
            self.send_header("Content-Length", str(len(body or b"")))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(b"ff\r\n" + body if self.path == "/broken" else body or b"")

    def log_message(self, *a):
        pass


class Originals(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = pathlib.Path(self.tmp.name)
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Server)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        ASKED.clear()
        DURING.clear()
        self.url, self.to = f"http://127.0.0.1:{server.server_port}", self.root / "D"
        self.a, self.b, self.old = sha(FILES["/a.csv"]), sha(FILES["/b.wav"]), sha(b"what was pinned")
        (self.root / "experiments").mkdir()
        self.list("study", f"{self.a}  S01/a.csv", f"{self.a}\t$D/copy.csv\thttps://example.org", f"{self.b} *S04/b.wav  by whom")
        self.list("other", f"{self.old}  changed.csv", f"{sha(b'?')}  nowhere.csv", f"{self.a}  ../../outside.csv")
        (self.root / "addresses").mkdir()
        (self.root / "addresses/others.csv").write_text("sha256,bytes,checked,url\n")
        for h, size, path in ((self.a, 12, "a.csv"), (self.b, 5000, "b.wav"), (self.old, "", "changed.csv")):
            self.address(h, size, path)
        for name, value in (("ROOT", self.root), ("ADDRESSES", self.root / "addresses")):
            self.addCleanup(setattr, originals, name, getattr(originals, name))
            setattr(originals, name, value)

    def list(self, name, *rows):
        (self.root / f"experiments/{name}.sha256").write_text("\n".join(rows) + "\n")

    def address(self, h, size, path):
        with (self.root / "addresses/others.csv").open("a") as f:
            f.write(f"{h},{size},fetched,{self.url}/{path}\n")

    def get(self, what, most=200):
        with contextlib.redirect_stdout(io.StringIO()):
            originals.get(self.to, what, most)

    def fails(self, what, *words, most=200):
        with self.assertRaises(SystemExit) as e:
            self.get(what, most)
        for w in words:
            self.assertIn(w, str(e.exception))
        self.assertFalse([p for p in self.to.rglob("*.part")])

    def test_rows_of_all_kinds(self):
        h = "a" * 64
        for row, name in (
            (f"{h}  two  spaces.xls", "two  spaces.xls"),
            (f"{h}  283.wav 522 3 20240526 plain", "283.wav"),
            (f"{h}  AMAR.flac  by whom", "AMAR.flac"),
            (f"{h}  69998  data/x.Table01.txt", "data/x.Table01.txt"),
            (f"{h}\t28274\ta/b.x.flac", "a/b.x.flac"),
            (f"cces 7 1208.1808.flac 1741167770441364 318 {h}", "1208.1808.flac"),
            (f"2015-08 {h} 08/MARS_2015.wav 164 503", "08/MARS_2015.wav"),
            (f"S01\t{h}\tS01/a.csv\thttps://example.org/b.csv", "S01/a.csv"),
            (f"{h}  Cues of Gero et al. 2016.xlsx", "Cues of Gero et al. 2016.xlsx"),
            (f"{h}  P1_UNTOUCHED", "P1_UNTOUCHED"),
        ):
            self.assertEqual(originals.named(row), (h, name))
        self.assertIsNone(originals.named(f"{h}  1289750"))

    def test_files_come_once_under_every_name(self):
        self.get("study")
        for name in ("S01/a.csv", "copy.csv"):
            self.assertEqual((self.to / name).read_bytes(), FILES["/a.csv"])
        self.assertEqual((self.to / "S04/b.wav").read_bytes(), FILES["/b.wav"])
        (self.to / "S01/a.csv").unlink()
        self.get("study")
        self.assertEqual(sorted(ASKED), ["/a.csv", "/b.wav"])
        self.assertTrue((self.to / "S01/a.csv").exists())

    def test_no_file_is_overwritten(self):
        (self.to / "S01").mkdir(parents=True)
        (self.to / "S01/a.csv").write_text("mine")
        self.fails("study", "another file lies there and stays   S01/a.csv")
        self.assertEqual((self.to / "S01/a.csv").read_text(), "mine")
        self.assertEqual((self.to / "copy.csv").read_bytes(), FILES["/a.csv"])

    def test_another_file_is_not_kept(self):
        self.fails("other", "another file now   changed.csv", "no address in tools/addresses and not in this repository   nowhere.csv")
        self.assertFalse((self.to / "changed.csv").exists())
        self.assertFalse((self.root.parent / "outside.csv").exists())

    def test_one_name_for_several_files(self):
        self.list("second", f"{self.b}  S01/a.csv")
        self.list("ranges", f"{self.a}  all.bin", f"{self.b}  all.bin")
        self.get("study|second|ranges")
        self.assertEqual((self.to / "experiments/study/S01/a.csv").read_bytes(), FILES["/a.csv"])
        self.assertEqual((self.to / "experiments/second/S01/a.csv").read_bytes(), FILES["/b.wav"])
        self.assertEqual({p.read_bytes() for p in self.to.glob("experiments/ranges/*/all.bin")}, {FILES["/a.csv"], FILES["/b.wav"]})

    def test_one_bad_file_does_not_stop_the_others(self):
        self.list("mixed", f"{sha(b'broken')}  broken.csv", f"{self.b}  bar", f"{self.a}  bar/a.csv", f"{self.a}  z.csv")
        self.address(sha(b"broken"), "", "broken")
        self.fails("mixed", "broken.csv", "stays   bar")
        self.assertEqual((self.to / "z.csv").read_bytes(), FILES["/a.csv"])

    def test_a_file_of_the_repository_is_copied(self):
        mine = self.root / "experiments/table.csv"
        mine.write_bytes(b"ours")
        self.list("study", f"{sha(b'ours')}  S01/one.csv", f"{sha(b'ours')}  two.csv")
        self.get("study")
        (self.to / "two.csv").write_bytes(b"changed")
        self.assertEqual(mine.read_bytes(), b"ours")
        self.assertEqual(ASKED, [])

    def test_show_sums_up(self):
        (self.root / "experiments/table.csv").write_bytes(b"?")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            originals.show("study|other")
        self.assertIn("4 files: 3 with an address, 0 MB and 1 of unknown size; 1 in this repository; 0 without either", out.getvalue())
        self.assertEqual(ASKED, [])

    def test_large_files_are_only_named(self):
        self.fails("b.wav", "not fetched   S04/b.wav", most=0.001)
        self.assertEqual(ASKED, [])
        self.list("long", f"{sha(FILES['/no-length'])}  long.bin")
        self.address(sha(FILES["/no-length"]), "", "no-length")
        self.fails("long.bin", "over 0.001 MB, not fetched   long.bin", most=0.001)

    def test_a_link_on_the_page_of_the_owners(self):
        FILES["/page"], FILES["/table?dl=1"] = f"text [here]({self.url}/table?dl=0) text".encode(), b"a table"
        part = self.root / "part"
        self.assertEqual(originals.fetch(rf"{self.url}/page http://[\w.:]+/table\?dl=0", part), (sha(b"a table"), 7))
        self.assertEqual(part.read_bytes(), b"a table")
        with self.assertRaises(OSError):
            originals.fetch(f"{self.url}/page nothing", part)

    def test_a_page_of_the_owners_that_is_too_large(self):
        FILES["/page"] = b"x" * 2000 + f" {self.url}/a.csv".encode()
        for path in ("page", "no-length"):  # with and without a length in the header
            with self.assertRaisesRegex(OSError, "page with the link is over 0.001 MB"):
                originals.fetch(f"{self.url}/{path} http.*csv", self.root / "part", most=0.001)
            with unittest.mock.patch.object(originals, "PAGE", 0.0015), self.assertRaisesRegex(OSError, "page with the link is over 0.0015 MB"):
                originals.fetch(f"{self.url}/{path} http.*csv", self.root / "part")
        self.assertNotIn("/a.csv", ASKED)
        self.assertEqual(originals.fetch(f"{self.url}/page http.*csv", self.root / "part")[0], self.a)

    def test_partial_files_of_others_stay(self):
        new = FILES["/new.csv"] = b"new"
        theirs = [self.to / f"S01/{self.a}.part", self.root / f"addresses/{sha(new)}.part"]
        theirs[0].parent.mkdir(parents=True)
        for p in theirs:
            p.write_bytes(b"theirs")
        self.get("study")
        originals.add(sha(new), f"{self.url}/new.csv")
        self.assertEqual({p: p.read_bytes() for p in self.root.rglob("*.part")}, dict.fromkeys(theirs, b"theirs"))
        self.assertEqual((self.to / "S01/a.csv").read_bytes(), FILES["/a.csv"])

    def test_a_file_that_comes_to_lie_there_while_ours_is_fetched_stays(self):
        place = self.to / "S01/a.csv"
        DURING["/a.csv"] = lambda: place.write_bytes(b"theirs")
        self.fails("study", "another file lies there and stays   S01/a.csv")
        self.assertEqual(place.read_bytes(), b"theirs")
        self.assertEqual((self.to / "copy.csv").read_bytes(), FILES["/a.csv"])
        for p in (place, self.to / "copy.csv"):
            p.unlink()
        DURING["/a.csv"] = lambda: place.write_bytes(FILES["/a.csv"])  # the same file is as good as ours
        self.get("study")

    def test_two_runs_fill_one_folder_at_once(self):
        DURING["/a.csv"] = DURING["/b.wav"] = threading.Barrier(2, timeout=10).wait  # neither gets its file before the other has asked for it
        with contextlib.redirect_stdout(io.StringIO()), concurrent.futures.ThreadPoolExecutor() as pool:
            for run in [pool.submit(originals.get, self.to, "study", 200) for _ in range(2)]:
                run.result()
        self.assertEqual(sorted(ASKED), ["/a.csv", "/a.csv", "/b.wav", "/b.wav"])
        found = {p.relative_to(self.to).as_posix(): p.read_bytes() for p in self.to.rglob("*") if p.is_file()}
        self.assertEqual(found, {"S01/a.csv": FILES["/a.csv"], "copy.csv": FILES["/a.csv"], "S04/b.wav": FILES["/b.wav"]})

    def test_nothing_is_replaced_with_and_without_links(self):
        ours, place = self.root / "ours", self.root / "place"
        ours.write_bytes(b"ours")
        for links in (contextlib.nullcontext(), unittest.mock.patch.object(pathlib.Path, "hardlink_to", side_effect=PermissionError)):
            with links:
                place.write_bytes(b"theirs")
                with self.assertRaises(FileExistsError):
                    originals.publish(ours, place)
                self.assertEqual(place.read_bytes(), b"theirs")
                place.unlink()
                originals.publish(ours, place)
                self.assertEqual(place.read_bytes(), b"ours")
                place.unlink()
                self.get("study")
                self.get("study")  # everything is there and right
                self.assertFalse(list(self.to.rglob("*.part")))
                for p in ("S01/a.csv", "copy.csv", "S04/b.wav"):
                    (self.to / p).unlink()

    def test_add_takes_only_the_file_that_was_named(self):
        with self.assertRaises(SystemExit):
            originals.add(sha(b"x"), f"{self.url}/a.csv")
        new = FILES["/new.csv"] = b"new"
        originals.add(sha(new), f"{self.url}/new.csv")
        self.assertEqual(originals.register()[sha(new)]["url"], f"{self.url}/new.csv")
        self.assertEqual([p.name for p in (self.root / "addresses").iterdir()], ["others.csv"])


if __name__ == "__main__":
    unittest.main()
