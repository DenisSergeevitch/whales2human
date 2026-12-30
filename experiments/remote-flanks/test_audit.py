"""Executable checks; examples are synthetic and never enter the field counts."""

import runpy
import tempfile
import unittest
import zipfile
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
M = runpy.run_path(str(HERE / "audit.py")) if (HERE / "audit.py").exists() else {}


class Checks(unittest.TestCase):
    def test_input(self):
        self.assertIn("verified", M)
        want = {"a.xls": sha256(b"ok").hexdigest()}
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "data.zip"
            for names, data, valid in [
                ([], b"", False),
                (["a.xls"], b"bad", False),
                (["x/a.xls", "y/a.xls"], b"ok", False),
                (["x/a.xls"], b"ok", True),
            ]:
                with zipfile.ZipFile(path, "w") as z:
                    for n in names:
                        z.writestr(n, data)
                if valid:
                    self.assertEqual(M["verified"](path, want), {"a.xls": b"ok"})
                else:
                    with self.assertRaises(ValueError):
                        M["verified"](path, want)
            (Path(d) / "a.xls").write_bytes(b"ok")
            self.assertEqual(M["verified"](Path(d), want), {"a.xls": b"ok"})
        self.assertEqual(len(M["manifest"]()), 33)

    def test_dedup_and_clock(self):
        self.assertIn("keep", M.keys())
        rows = [
            ("CETI23-109", 1, (0, 100000, 210000)),
            ("CETI23-109", 2, (0, 100000, 210000)),
            ("CETI23-116", 1, (0, 101000, 211000)),
            ("CETI23-116", 2, (0, 102000, 212000)),
        ]
        self.assertEqual([c.line for c in M["keep"](rows, False)], [1, 2])
        self.assertEqual(len(M["keep"](rows, True)), 3)
        self.assertEqual(M["dated"]("CETI23-109"), M["dated"]("CETI23-116"))
        self.assertIsNone(M["dated"]("CETI23-213b"))
        self.assertEqual(M["dated"]("CETI22-027"), "2022-07-09")
        self.assertEqual(len(set(M["blocks"](M["manifest"]()).values())), 14)

    def test_numeric_reader(self):
        self.assertIn("times", M.keys())
        self.assertEqual(M["times"]([0.0, 0.111, "", 0.235]), (0, 111000, 235000))
        for bad in ([0.0, 0.1001], [0.0, "no"]):
            with self.assertRaises(ValueError):
                M["times"](bad)

    def test_position_and_relocation(self):
        self.assertIn("select", M.keys())
        row = M["Row"]

        def episode(i, x):
            b = tuple((i * 5000 + z) * 1000 for z in (0, 300, 600, 780, 940))
            a = tuple((i * 5000 + x + z) * 1000 for z in (0, 137, 261))
            return [row("t", i * 2, b, "d"), row("t", i * 2 + 1, a, "d")]

        data = episode(1, 320) + episode(2, 650) + episode(3, 319)
        ok, why = M["select"](data)
        self.assertEqual([p.k for p in ok], [2, 3])
        self.assertEqual(why["margin"], 1)
        self.assertTrue(M["swap"](*ok))
        self.assertFalse(M["swap"](ok[0], ok[0]))
        self.assertEqual(
            M["position"](
                (0, 300000, 600000, 780000, 940000),
                (350000, 650000, 950000, 1130000, 1290000),
            ),
            "echo",
        )
        self.assertEqual(
            M["position"]((0, 300000, 600000, 780000, 940000), (350000, 601000)),
            "collision",
        )
        self.assertEqual(
            M["select"](data + [row("t", 44, (5500000, 5600000), "d")])[0], [ok[1]]
        )

    def test_maximum_and_certificate(self):
        self.assertIn("solve", M.keys())
        import itertools

        for v in itertools.product((0, 1), repeat=9):
            edges = {i: [j for j in range(3) if v[3 * i + j]] for i in range(3)}
            brute = max(
                sum(j in edges[i] for i, j in enumerate(p))
                for p in itertools.permutations(range(3))
            )
            pairs = M["solve"](edges)
            self.assertEqual(len(pairs), brute)
            self.assertEqual(len(set(pairs.values())), brute)
            self.assertTrue(all(y in edges[x] for x, y in pairs.items()))

    def test_gate(self):
        self.assertIn("gate", M.keys())
        self.assertFalse(M["gate"]([50] * 6))
        self.assertFalse(M["gate"]([2] * 7))
        self.assertFalse(M["gate"]([10] * 6 + [0]))
        self.assertTrue(M["gate"]([3] * 6 + [2]))
        self.assertEqual(M["reference"]([5.0] * 7), (5.0, 0.015625, 5.0))
        self.assertFalse(M["lead"]((5.0, 0.01, 0.0), [1.0, 1.0]))
        self.assertFalse(M["lead"]((5.0, 0.01, 1.0), [1.0, -1.0]))
        self.assertTrue(M["lead"]((5.0, 0.05, 1.0), [1.0, 1.0]))

    def test_held_scores(self):
        self.assertIn("audit", M.keys())
        import contextlib
        import io

        row = M["Row"]

        def sample(n):
            rows = []
            for i in range(n):
                for j in range(3):
                    for k, lag in enumerate((320, 650)):
                        t = 5000000 * (2 * j + k)
                        f = f"a{i}"
                        b = (0, 300, 600, 780, 940 if k == 1 else 965)
                        a = (lag, lag + 137, lag + 261)
                        for z in (b, a):
                            rows.append(
                                row(f, len(rows) + 1, tuple(t + v * 1000 for v in z), f)
                            )
            return rows

        with contextlib.redirect_stdout(io.StringIO()):
            s = M["audit"]("sample", sample(6))
            self.assertEqual(len(s), 6)
            self.assertEqual(sum(map(len, s.values())), 18)
            self.assertEqual(
                M["decision"](s, []),
                "STOP: insufficient support; timing contrast not computed",
            )
            v = M["audit"]("sample", sample(7))
            self.assertEqual(M["decision"](v, [v, v]), "NO LEAD")

    def test_rehearsal_roles(self):
        self.assertIn("adapt", M.keys())
        from types import SimpleNamespace

        c = SimpleNamespace(group="f", day="d", row=8, marks=(0.0, 0.18), focal=True)
        self.assertFalse(M["adapt"]([c], True, {10})[0].allowed)
        self.assertEqual(M["adapt"]([c], False, {10})[0].day, "birth")
        self.assertEqual(M["adapt"]([c], True, set())[0].t, (0, 180000))


if __name__ == "__main__":
    unittest.main()
