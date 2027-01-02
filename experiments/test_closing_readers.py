"""T-54. Exercise the five commands repaired in #201 and #2244.

Run without data or pass --inputs DIR for the eight CSV input checks.
"""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
INPUTS = None
FILES = {
    "S02": "S02/pacific_coda_data.csv",
    "S03": "S03/codasp.galapagos.20260423.csv",
    "S05": "S05/Haifa_annotations.csv",
}
# The success markers precede or are independent of any bootstrap estimates.
READERS = {
    "w01_clan_ceiling": (("S02",), "pooled guard PASS"),
    "galapagos_cross_era": (("S02", "S03"), "ceiling pool 13/18"),
    "galapagos_clan_mixture": (("S02", "S03"), "N=687"),
    "s03_misfit_diagnosis": (("S02", "S03"), "TV(a/i)=0.1790"),
    "birth_layers": (("S05",), "recorded same labels 5731 / 5731"),
}


def run_reader(name, paths):
    # Run main(), since two of the old programs looked up HASHES there.
    if name == "birth_layers":
        args = ["-E", "-s", "-m", "experiments.birth_layers", paths["S05"]]
    else:
        args = ["-I", f"experiments/{name}.py", "--pacific", paths["S02"]]
        if "S03" in paths:
            args.extend(["--galapagos", paths["S03"]])
        # A single draw exercises the input path. Never interpret these intervals.
        if name == "galapagos_clan_mixture":
            args.extend(["--pboot", "1", "--dboot", "1"])
        else:
            args.extend(["--boot", "1"])
    return subprocess.run([sys.executable, "-B", "-S", *args], cwd=ROOT,
                          capture_output=True, text=True)


class ClosingReaders(unittest.TestCase):
    def assert_rejected(self, name, paths, source):
        if name == "galapagos_cross_era":
            reason = f"{source} SHA-256 mismatch"
        elif name == "birth_layers":
            reason = "Bytes differ from the S05 CSV"
        else:
            reason = f"SHA-256 mismatch for {FILES[source]}"
        result = run_reader(name, paths)
        self.assertNotEqual(result.returncode, 0)
        # A traceback for a missing import or a parser failure is a regression.
        last_line = result.stderr.rstrip().split("\n")[-1]
        self.assertTrue(last_line.startswith(f"ValueError: {reason}"), result.stderr)

    def test_bad_first_input_without_recordings(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.csv"
            bad.write_bytes(b"\xff")
            for name, (sources, _) in READERS.items():
                with self.subTest(reader=name):
                    self.assert_rejected(name, dict.fromkeys(sources, bad), sources[0])

    def test_renamed_release_and_one_wrong_input_at_a_time(self):
        if INPUTS is None:
            self.skipTest("pass --inputs DIR for the S02, S03 and S05 replay")
        with tempfile.TemporaryDirectory() as tmp:
            copies = {s: shutil.copyfile(INPUTS / key, Path(tmp) / f"copy-{s}.csv")
                      for s, key in FILES.items()}
            bad = Path(tmp) / "bad.csv"
            bad.write_bytes(b"\xff")
            for name, (sources, marker) in READERS.items():
                paths = {s: copies[s] for s in sources}
                with self.subTest(reader=name, condition="renamed"):
                    result = run_reader(name, paths)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn(marker, result.stdout)
                for source in sources:
                    other = copies["S03" if source == "S02" else "S02"]
                    for replacement in (bad, other):
                        with self.subTest(reader=name, source=source, replacement=replacement.name):
                            self.assert_rejected(name, paths | {source: replacement}, source)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, add_help=False)
    parser.add_argument("--inputs", type=Path)
    args, remaining = parser.parse_known_args()
    INPUTS = args.inputs
    unittest.main(argv=[sys.argv[0], *remaining])
