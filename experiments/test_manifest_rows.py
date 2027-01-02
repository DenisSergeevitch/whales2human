"""Seven programs that read data must accept new rows in inputs.sha256 and refuse a damaged row they use.

Standard library only, no data. Third-party imports are replaced by stand-ins.
python3 -I -B experiments/test_manifest_rows.py
"""
import os
import runpy
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

HERE = Path(__file__).resolve().parent
# Also the analysis modules beside other_audio.py. They do not read the manifest.
STANDINS = "numpy scipy scipy.signal soundfile xlrd field tails residual geometry pulses".split()
COPIES = """burst_input.py two_bin.py external_clock_input.py pulse_swap_input.py s04_biff.py
dive-depth.sha256 may-audio.sha256 paired-opening.sha256 sensor-shape.sha256
hidden-opening-pairs later-returns descent-coordination""".split()


def load(path):
    """Run a program file with stand-ins, its own folder first on the path."""
    with patch.object(sys, "path", [str(path.parent), *sys.path]):
        return runpy.run_path(str(path))


# How to reach each check with an empty data folder, and the message just after it.
READERS = {
    "two_bin.py": (lambda p, d: load(p)["read"](d), "Expected a regular study file"),
    "external_clock_input.py": (lambda p, d: load(p)["load"](d), "Missing or unexpected file"),
    "pulse_swap_input.py": (lambda p, d: load(p)["_pins"](), "passed"),
    "hidden-opening-pairs/corpus.py": (lambda p, d: load(p)["sheets"](d, "S04"), "No such file"),
    "later-returns/run.py": (lambda p, d: load(p)["load"](d), "No such file"),
    "later-returns/check.py": (lambda p, d: load(p), "No such file"),
    "descent-coordination/other_audio.py": (lambda p, d: load(p)["may"](d), "No such file"),
}
S01 = "S01/sperm-whale-dialogues.csv"
SHEET = "S04/sw143a_Coda_1.xls"
OLD = (HERE / "inputs.sha256").read_text(encoding="utf-8").splitlines()


def damaged(path):
    [row] = [r for r in OLD if r.endswith("  " + path)]
    others = [r for r in OLD if r != row]
    flipped = ("1" if row[0] == "0" else "0") + row[1:]
    return {
        "Study checksum mismatch": others + [flipped],
        "Missing study input": others,
        "Duplicate study input": OLD + [row],
    }


class ManifestRows(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        self.lab = self.root / "experiments"
        self.lab.mkdir()
        for name in COPIES:
            copy = shutil.copytree if (HERE / name).is_dir() else shutil.copyfile
            copy(HERE / name, self.lab / name)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.root)

    def outcome(self, program, rows):
        (self.lab / "inputs.sha256").write_text("\n".join(rows) + "\n", encoding="utf-8")
        data = self.root / "no-data"
        mocks = {name: MagicMock() for name in STANDINS}
        with patch.dict(sys.modules, mocks), patch.object(sys, "argv", [program, str(data)]):
            try:
                READERS[program][0](self.lab / program, data)
            except (ValueError, FileNotFoundError) as error:
                return str(error)
        return "passed"

    def test_new_rows_are_accepted(self):
        more = ["0" * 64 + "  S9999/new-table.csv", "1" * 64 + "  S04/sw140b_Coda_19.xls"]
        for program, (_, after) in READERS.items():
            for rows in (OLD, OLD + more):
                with self.subTest(program=program, rows=len(rows)):
                    self.assertIn(after, self.outcome(program, rows))

    def test_damaged_rows_stop_the_program(self):
        for program in READERS:
            uses = (SHEET, S01) if program in ("two_bin.py", "external_clock_input.py") else (SHEET,)
            for path in uses:
                for message, rows in damaged(path).items():
                    with self.subTest(program=program, path=path, message=message):
                        self.assertEqual(message, self.outcome(program, rows))

    def test_programs_accept_the_changed_readers(self):
        """The programs that pin a reader by checksum must know its present version."""
        with patch.dict(sys.modules, {name: MagicMock() for name in STANDINS}):
            for part in ("score", "association", "phase"):
                load(HERE / f"external_clock_{part}.py")
            load(HERE / "two_bin_evidence.py")["library"]()
            load(HERE / "pulse_swap_field.py")["library"]()
            with patch.object(sys, "argv", ["pulse_swap.py", str(self.root / "no-data"), "/none"]):
                with self.assertRaisesRegex(ValueError, "Missing S04 directory"):
                    load(HERE / "pulse_swap.py")["inputs"]()


if __name__ == "__main__":
    unittest.main()
