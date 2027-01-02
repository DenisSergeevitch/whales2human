"""Input and replay contracts. No network or private recordings."""

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from quick import example, evaluate
from replay import validate_inputs, run, ROOT
from transfer_data import available


class Inputs(unittest.TestCase):
    def test_cli_example(self):
        demo = example()
        flags = evaluate(demo)
        self.assertTrue(flags["base"]["both_vetoed"])
        self.assertFalse(flags["combined"]["both_vetoed"])
        reversed_case = dict(demo, times_us=list(reversed(demo["times_us"])))
        other = evaluate(reversed_case)
        for k, x in flags.items():
            self.assertEqual(x["X_to_Y"], other[k]["Y_to_X"])
            self.assertEqual(x["Y_to_X"], other[k]["X_to_Y"])

    def test_bad_units(self):
        case = example()
        case["times_us"][0][1] *= 0.001
        with self.assertRaises(ValueError):
            evaluate(case)
        case = example()
        del case["times_us"]
        with self.assertRaises(ValueError):
            evaluate(case)

    def test_ledger(self):
        with TemporaryDirectory() as d:
            p = Path(d)
            (p / "test").write_bytes(b"abc")
            manifest = {"test": "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"}
            validate_inputs(p, manifest)
            (p / "test").write_bytes(b"abd")
            with self.assertRaises(ValueError):
                validate_inputs(p, manifest)

    def test_output_guards(self):
        with TemporaryDirectory() as d:
            p = Path(d).resolve()
            for a, b in [
                (ROOT, p / "new"),
                (p / "cache", ROOT),
                (p / "cache", p),
                (p / "cache", p / "cache" / "waves" / "report"),
            ]:
                with self.assertRaises(ValueError):
                    run(p / "parent", a, b, network=False)
            self.assertEqual(list(p.iterdir()), [])

    def test_missing_sensor(self):
        self.assertEqual(available(82, "D"), [0, 1, 3])
        self.assertEqual(available(87, "D"), [0, 1, 3])
        self.assertEqual(available(83, "B"), [0, 1, 2, 3])


if __name__ == "__main__":
    unittest.main()
