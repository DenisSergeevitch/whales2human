"""python tools/test_s06.py      needs NumPy and SciPy, no recordings. Made-up records with the known errors go in, clean ones must come out."""
import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import scipy.io

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import s06                                                             # noqa: E402

plain = scipy.io.loadmat


def record(seconds, fs=10.):
    """a made-up whale: smooth depth, posture and heading, a tag fixed at an angle, and what its sensors would read"""
    t = np.arange(int(seconds * fs)) / fs
    p = 400 * np.sin(np.pi * t / 2400) ** 2
    pitch, roll, head = .9 * np.cos(t / 300), .6 * np.sin(t / 170), np.angle(np.exp(1j * (t / 500 + np.sin(t / 90))))
    rx = lambda a: np.stack([np.stack([np.ones_like(a), 0 * a, 0 * a], -1), np.stack([0 * a, np.cos(a), np.sin(a)], -1), np.stack([0 * a, -np.sin(a), np.cos(a)], -1)], -2)
    ry = lambda a: np.stack([np.stack([np.cos(a), 0 * a, np.sin(a)], -1), np.stack([0 * a, np.ones_like(a), 0 * a], -1), np.stack([-np.sin(a), 0 * a, np.cos(a)], -1)], -2)
    rz = lambda a: np.stack([np.stack([np.cos(a), -np.sin(a), 0 * a], -1), np.stack([np.sin(a), np.cos(a), 0 * a], -1), np.stack([0 * a, 0 * a, np.ones_like(a)], -1)], -2)
    world = rx(roll) @ ry(pitch) @ rz(head)
    Aw, Mw = world @ np.array([0, 0, 1.]), 45 * world @ np.array([np.cos(.8), 0, np.sin(.8)])
    turn = (rz(np.array([.7])) @ ry(np.array([.5])))[0]
    column = lambda x: x[:, None]
    return {"p": column(p), "pitch": column(pitch), "roll": column(roll), "head": column(head), "A": Aw @ turn, "M": Mw @ turn, "Aw": Aw, "Mw": Mw, "fs": np.array([[fs]])}


def angles(m):
    """posture and heading as the files hold them, worked out from the turned axes"""
    A = m["Aw"] / np.linalg.norm(m["Aw"], axis=1, keepdims=True)
    pitch, roll = np.arcsin(np.clip(A[:, 0], -1, 1)), np.arctan2(A[:, 1], A[:, 2])
    M = m["Mw"]
    x = M[:, 0] * np.cos(pitch) - M[:, 1] * np.sin(roll) * np.sin(pitch) - M[:, 2] * np.cos(roll) * np.sin(pitch)
    return pitch, roll, np.arctan2(-(M[:, 1] * np.cos(roll) - M[:, 2] * np.sin(roll)), x)


def slide(m, turn, by):
    """the record as a file would hold it if its turn from tag to whale moved by the angle `by` (one for each sample) about the axis of the head"""
    c, s, o = np.cos(by), np.sin(by), 0 * by
    move = np.stack([np.stack([c, -s, o], -1), np.stack([s, c, o], -1), np.stack([o, o, o + 1], -1)], -2)
    m = {k: v.copy() for k, v in m.items()}
    m["Aw"], m["Mw"] = (np.einsum("nij,nj->ni", move, m[k] @ turn.T) for k in ("A", "M"))
    m["pitch"], m["roll"], m["head"] = (x[:, None] for x in angles(m))
    return m


class Repairs(unittest.TestCase):
    def setUp(self):
        self.box = tempfile.TemporaryDirectory()
        self.old = {k: os.environ.pop(k, None) for k in ("S06_REPAIR", "S06_COMPASS")}

    def tearDown(self):
        self.box.cleanup()
        os.environ.update({k: v for k, v in self.old.items() if v is not None})

    def save(self, m, tag, ending="prh10.mat"):
        f = Path(self.box.name) / (tag + ending)
        scipy.io.savemat(f, m)
        return f

    def test_faults_are_bridged_and_nothing_else_moves(self):
        m = record(4200)
        want = m["p"].copy()
        for a, b in s06.FAULTS["sw15_078b"]:
            m["p"][int(a * 10):int(b * 10) + 1] += 900
        got = s06.loadmat(self.save(m, "sw15_078b"))
        self.assertLess(np.abs(got["p"] - want).max(), 2)
        far = np.ones(len(want), bool)
        for a, b in s06.FAULTS["sw15_078b"]:
            far[max(0, int(a * 10) - 11):int(b * 10) + 13] = False
        np.testing.assert_array_equal(got["p"][far], want[far])
        self.assertEqual(got["p"].shape, want.shape)

    def test_the_record_ends_where_the_tag_came_off(self):
        got = s06.loadmat(self.save(record(23000), "sw15_061c"))
        self.assertEqual({len(got[k]) for k in ("p", "pitch", "A", "Mw")}, {218600})
        self.assertEqual(got["fs"].shape, (1, 1))

    def test_a_mirrored_sensor_is_turned_back(self):
        """the errors as #1613 and #2118 describe them, put into a clean record, for either sensor"""
        for blame in ("acc", "mag"):
            good = record(1200)
            np.testing.assert_allclose(np.concatenate(angles(good)[:2]), np.concatenate([good["pitch"], good["roll"]]).ravel(), atol=1e-6)
            m, mirror = {k: v.copy() for k, v in good.items()}, np.array([-1, 1, 1.])
            turn = m["Aw"].T @ m["A"] @ np.linalg.inv(m["A"].T @ m["A"])
            if blame == "mag":                                         # one axis of the magnetometer
                m["M"] = m["M"] * mirror
                m["Mw"] = m["M"] @ turn.T
            else:                                                      # one axis of the accelerometer, and the frame that was fitted to it
                m["A"] = m["A"] * mirror
                wrong = np.diag([1, -1, 1]) @ turn @ np.diag(mirror)
                m["Aw"], m["Mw"] = m["A"] @ wrong.T, m["M"] @ wrong.T
            m["pitch"], m["roll"], m["head"] = (x[:, None] for x in angles(m))
            f = self.save(m, "sw14_119b")
            self.assertGreater(np.abs(np.angle(np.exp(1j * (plain(f)["head"] - angles(good)[2][:, None])))).max(), .5)
            got = s06.loadmat(f, blame=blame)
            for k in ("A", "M", "Aw", "Mw"):
                np.testing.assert_allclose(got[k], good[k], atol=1e-6, err_msg=f"{k}, {blame}")
            for k, want in zip(("pitch", "roll", "head"), angles(good)):
                np.testing.assert_allclose(np.exp(1j * got[k][:, 0]), np.exp(1j * want), atol=1e-6, err_msg=f"{k}, {blame}")
            again = s06.loadmat(self.save(got, "sw14_119b"), blame=blame)
            np.testing.assert_array_equal(again["head"], got["head"])

    def table(self, tag, *rows):
        """a table of turns for this test: from, to, turn"""
        old, s06.TURNS = s06.TURNS, Path(self.box.name) / "stays.csv"
        self.addCleanup(setattr, s06, "TURNS", old)
        head = ["tag", "from_s", "to_s", "dives", "drifts", "off", *(f"{a}_{c}" for a in ("forward", "right", "up") for c in "xyz")]
        s06.TURNS.write_text("\n".join([",".join(head)] + [",".join(map(str, (tag, a, b, 1, 1, 0, *turn.ravel()))) for a, b, turn in rows]) + "\n")

    def test_a_posture_that_drifts_is_put_right_on_request(self):
        good = record(1200)
        turn = good["Aw"].T @ good["A"] @ np.linalg.inv(good["A"].T @ good["A"])
        m = slide(good, turn, np.radians(np.linspace(0, 60, 12000)))
        self.table("sw15_061b", (100, 700, turn), (900, 1200, turn))
        f, inside = self.save(m, "sw15_061b"), np.zeros(12000, bool)
        inside[1000:7000] = inside[9000:] = True
        self.assertGreater(np.abs(m["pitch"] - good["pitch"])[inside].max(), .5)
        got = s06.loadmat(f, repair=("posture",))
        for k in ("Aw", "Mw"):
            np.testing.assert_allclose(got[k][inside], good[k][inside], atol=1e-6, err_msg=k)
        for k, want in zip(("pitch", "roll", "head"), angles(good)):
            np.testing.assert_allclose(np.exp(1j * got[k][inside, 0]), np.exp(1j * want[inside]), atol=1e-6, err_msg=k)
        for k in m:
            same = slice(None) if k in ("p", "A", "M", "fs") else ~inside
            np.testing.assert_array_equal(got[k][same], m[k][same], err_msg=k)
        self.assertEqual(s06.jumps("sw15_061b"), [100, 700, 900, 1200])
        np.testing.assert_array_equal(s06.loadmat(f, repair=("posture",), variable_names="pitch")["pitch"], got["pitch"])

    def test_nothing_changes_the_posture_unasked(self):
        good = record(1200)
        turn = good["Aw"].T @ good["A"] @ np.linalg.inv(good["A"].T @ good["A"])
        m = slide(good, turn, np.radians(np.linspace(0, 60, 12000)))
        said = io.StringIO()
        with contextlib.redirect_stderr(said):
            got = s06.loadmat(self.save(m, "sw15_061b"))
        for k in ("pitch", "roll", "head", "Aw", "Mw"):
            np.testing.assert_array_equal(got[k], m[k])
        self.assertIn("add posture to S06_REPAIR", " ".join(s06.notes(got)))
        self.assertEqual(said.getvalue(), "")                          # a direct call prints nothing: only notes(m) says it
        self.assertNotIn("posture", " ".join(s06.notes(s06.loadmat(self.save(m, "sw15_061b"), variable_names=["p", "fs"]))))

    def test_a_drift_and_a_mirrored_sensor_in_one_record(self):
        for blame in ("acc", "mag"):
            good, mirror = record(1200), np.array([-1, 1, 1.])
            turn = good["Aw"].T @ good["A"] @ np.linalg.inv(good["A"].T @ good["A"])
            bad = {k: v.copy() for k, v in good.items()}
            key = "A" if blame == "acc" else "M"
            bad[key] = bad[key] * mirror
            held = np.diag([1, -1, 1]) @ turn @ np.diag(mirror) if blame == "acc" else turn          # the turn that fits the raw axes as published
            bad = slide(bad, held, np.radians(np.linspace(0, 60, 12000)))
            self.table("sw14_106b", (0, 1200, held))
            got = s06.loadmat(self.save(bad, "sw14_106b"), repair=("compass", "posture"), blame=blame)
            for k in ("A", "M", "Aw", "Mw"):
                np.testing.assert_allclose(got[k], good[k], atol=1e-6, err_msg=f"{k}, {blame}")
            for k, want in zip(("pitch", "roll", "head"), angles(good)):
                np.testing.assert_allclose(np.exp(1j * got[k][:, 0]), np.exp(1j * want), atol=1e-6, err_msg=f"{k}, {blame}")
            again = s06.loadmat(self.save(got, "sw14_106b"), repair=("compass", "posture"), blame=blame)
            np.testing.assert_array_equal(again["pitch"], got["pitch"])
            self.assertIn("left alone", " ".join(s06.notes(again)))

    def test_the_list_of_drifting_tags_is_that_of_the_table(self):
        with open(s06.TURNS) as f:
            tags = {line.split(",")[0] for line in f} - {"tag"}
        self.assertEqual({t for t in tags if s06.stays(t)}, set(s06.POSTURE))

    def test_only_what_was_asked_for_comes_back(self):
        f = self.save(record(1200), "sw14_106b")
        self.assertEqual({k for k in s06.loadmat(f, variable_names=["head", "fs"]) if k[:2] != "__"}, {"head", "fs"})
        self.assertEqual(s06.loadmat(f, variable_names="p", squeeze_me=True)["p"].shape, (12000,))

    def test_single_numbers_come_back_as_from_scipy(self):
        m = record(1200) | {"fs": np.array([[10]], np.uint8), "TAG": np.array(["sw14_106b"])}
        f = self.save(m, "sw14_106b")
        new, old = s06.loadmat(f, squeeze_me=True), plain(f, squeeze_me=True)
        self.assertEqual(30 * new["fs"], 300)
        for k in ("fs", "TAG"):
            self.assertEqual((type(new[k]), new[k]), (type(old[k]), old[k]))

    def test_other_files_and_none_stay_as_they_are(self):
        m = record(1200)
        for name, choice in (("sw17_001a", None), ("sw14_106b", ())):
            got = s06.loadmat(self.save(m, name), repair=choice)
            for k in m:
                np.testing.assert_array_equal(got[k], m[k])
        self.assertIsNone(s06.tag_of("other.mat"))

    def test_offsets_that_move_with_depth(self):
        want = record(4200, 12.5)
        m = {k: v.copy() for k, v in want.items()}
        m["p"] *= 290 / m["p"].max()
        field = want["M"] / 45
        m["M"] = field / s06.GAIN + s06.OFFSET + m["p"] * s06.PER_M
        turn = s06.turn_of(want)[0]
        m["Mw"] = m["M"] @ turn.T
        m["head"] = s06.angles(m["Aw"], m["Mw"])[2][:, None]
        for a, b in s06.FAULTS["sw16_133b"]:
            m["p"][round(a * 12.5):round(b * 12.5) + 1] += 900
        f = self.save(m, "sw16_133b", "prh13.mat")
        left = s06.loadmat(f)
        np.testing.assert_array_equal(left["head"], m["head"])
        self.assertIn("add offsets", " ".join(s06.notes(left)))
        got = s06.loadmat(f, repair=("faults", "offsets"))
        ok = np.isfinite(got["head"]).ravel()
        self.assertGreater(ok.mean(), .99)
        true = angles(want)[2]
        self.assertLess(np.abs(np.angle(np.exp(1j * (got["head"].ravel() - true))))[ok].max(), .02)
        self.assertGreater(np.abs(np.angle(np.exp(1j * (left["head"].ravel() - true)))).max(), .5)
        np.testing.assert_allclose(got["M"][ok], field[ok], atol=.02)
        np.testing.assert_array_equal(got["pitch"], m["pitch"])
        again = s06.fix({k: v for k, v in got.items() if k[:2] != "__"}, "sw16_133b", ("offsets",))
        self.assertIn("already repaired", " ".join(s06.notes(again)))
        few = s06.loadmat(f, variable_names=["head"], repair=("offsets",))
        np.testing.assert_array_equal(few["head"][ok], s06.loadmat(f, repair=("offsets",))["head"][ok])

    def test_what_is_not_repaired_is_said(self):
        self.assertIn("NOT repaired", " ".join(s06.notes(s06.loadmat(self.save(record(1200), "sw16_133b", "prh13.mat")))))

    def test_a_wrong_choice_is_refused(self):
        for bad in ({"S06_REPAIR": "fault"}, {"S06_COMPASS": "both"}):
            os.environ.update(bad)
            with self.assertRaises(ValueError):
                s06.loadmat(self.save(record(300), "sw14_106b"))
            for k in bad:
                del os.environ[k]

    def test_an_old_program_reads_repaired_records(self):
        f = self.save(record(23000), "sw15_061c")
        for i, line in enumerate(("from scipy.io import loadmat", "import scipy.io; loadmat = scipy.io.loadmat")):
            old = Path(self.box.name) / f"old{i}.py"
            old.write_text(line + "\nimport sys; print(len(loadmat(sys.argv[1])['p']))\n")
            path = {"PYTHONPATH": str(HERE / "s06_path")}
            for command, more in (([str(HERE / "s06.py"), "run", str(old)], {}), (["-I", str(HERE / "s06.py"), "run", str(old)], {}), ([str(old)], path)):
                out = subprocess.run([sys.executable, *command, str(f)], capture_output=True, text=True, env={**os.environ, **more})
                self.assertEqual(out.stdout.strip(), "218600", out.stderr)
                self.assertIn("s06.py: sw15_061c: ", out.stderr)
            out = subprocess.run([sys.executable, "-I", str(old), str(f)], capture_output=True, text=True, env={**os.environ, **path})
            self.assertNotIn("s06.py", out.stderr)                       # -I ignores PYTHONPATH: not repaired, and no line says it was
            self.assertNotEqual(out.stdout.strip(), "218600")

    def test_the_check_finds_a_missing_error(self):
        self.save(record(4200), "sw15_078b")
        with contextlib.redirect_stdout(io.StringIO()) as said:
            self.assertEqual(s06.check(self.box.name), 2)
        self.assertIn("NOT SEEN", said.getvalue())


if __name__ == "__main__":
    unittest.main()
