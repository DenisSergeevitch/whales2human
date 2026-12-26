import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path

import h5py
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import itertools

import search as s


def panel(a=(), b=()):
    sets = {(j, r): list(k) for j, k in s.KNOWN.items() for r in s.BUOYS}
    sets.update({(80, r): list(a) for r in s.BUOYS})
    sets.update({(81, r): list(b) for r in s.BUOYS})
    return sets, {v: [] for v in s.views()}


class Verdict(unittest.TestCase):
    def test_absent_passes(self):
        self.assertEqual(s.verdict(*panel()), ("pass", {80: "absent", 81: "absent"}))

    def test_one_identified_key_rejects(self):
        self.assertEqual(
            s.verdict(*panel(a=[12])), ("reject", {80: "key 12", 81: "absent"})
        )

    def test_ties_and_disagreement_stay_unresolved(self):
        self.assertEqual(s.verdict(*panel(a=[1, 2]))[1][80], "unresolved")
        sets, sham = panel(a=[12])
        sets[80, "C"] = [13]
        self.assertEqual(s.verdict(sets, sham)[1][80], "unresolved")
        sets[80, "C"] = []
        self.assertEqual(
            s.verdict(sets, sham), ("reject", {80: "unresolved", 81: "absent"})
        )

    def test_any_shifted_hit_invalidates_even_a_control(self):
        sets, sham = panel()
        sham[78, "D"] = [5]
        self.assertEqual(s.verdict(sets, sham), ("invalid", {}))

    def test_failed_control_removes_that_buoy_only(self):
        sets, sham = panel()
        sets[78, "A"] = []
        sets[80, "A"] = [9]
        self.assertEqual(s.usable(sets, s.BUOYS), ["B", "C", "D"])
        self.assertEqual(s.verdict(sets, sham)[0], "pass")
        sets[79, "B"] = [81, 82]
        self.assertEqual(s.verdict(sets, sham), ("inconclusive", {}))

    def test_missing_view_is_not_absence(self):
        sets, sham = panel()
        del sets[80, "A"]
        self.assertEqual(s.verdict(sets, sham)[1][80], "unresolved")


class Rule(unittest.TestCase):
    def test_planted_key_found_and_missing_key_silent(self):
        gen = np.random.default_rng(27)
        drives = gen.normal(size=(5, s.RATE))
        delay = 4000
        ys = []
        for i in range(4):
            y = gen.normal(size=s.RATE)
            y[delay + 20 * i :] += drives[3][: s.RATE - delay - 20 * i]
            ys.append(y)
        hits = s.c.scan.hits
        self.assertEqual(hits(s.c.match(s.c.bank(drives), ys, delay)), [3])
        self.assertEqual(hits(s.c.match(s.c.bank(drives), ys, delay + s.SHAM)), [])
        rest = np.delete(drives, 3, axis=0)
        self.assertEqual(hits(s.c.match(s.c.bank(rest), ys, delay)), [])

    def test_delays_leave_no_gap(self):
        edges = sorted([0, *s.DELAYS])
        self.assertEqual((edges[0], edges[-1], len(edges)), (-3200, 3200, 9))
        self.assertTrue(all(b - a == 800 for a, b in itertools.pairwise(edges)))

    def test_known_starts_without_their_key(self):
        rows = s.left_out(s.HERE.parent / "drive-contrast/evidence/7-aligned.tsv")
        self.assertEqual(len(rows), 12)
        self.assertTrue(all(a >= 0.15 > b for a, b in rows.values()))


class Extract(unittest.TestCase):
    def test_reads_second_seven_and_rejects_another_recording(self):
        fmt = s.c.cuts.FMT
        t0 = datetime.strptime(s.NAME[:20], fmt)
        gen = np.random.default_rng(4)
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "local.hdf5"
            known, wanted = {}, {}
            with h5py.File(path, "w") as f:
                f.attrs["start_time"] = t0.isoformat()
                for j, start in s.STARTS.items():
                    g = f.create_group(
                        "emissions/" + (t0 + timedelta(seconds=start)).strftime(fmt)
                    )
                    for k in ("x", "y", "depth"):
                        g[f"track/{k}"] = np.arange(21.0) + j
                for b in s.BUOYS:
                    r = f.create_group("recorders/Rec-" + b)
                    for k in ("x", "y", "depth"):
                        r[f"track/{k}"] = np.arange(1657.0) / 10
                    for i, p in enumerate(s.c.cuts.PHONES):
                        ch = r.create_dataset(
                            "channels/Tetra-" + p,
                            shape=(1657 * s.RATE,),
                            dtype="<f4",
                            chunks=(s.RATE,),
                        )
                        ch.attrs["sample_rate"] = s.RATE
                        ch.attrs["signal_unit"] = "Pa"
                        ch.attrs["start_time"] = t0.isoformat()
                        for j, start in s.STARTS.items():
                            for sec, store in ((12, known), (7, wanted)):
                                x = gen.normal(size=s.RATE).astype("<f4")
                                ch[
                                    (start + sec) * s.RATE : (start + sec + 1) * s.RATE
                                ] = x
                                store[f"{j}{b}-{i}.f32"] = x.tobytes()
                    for j, start in s.STARTS.items():
                        for sec, store in ((12, known), (7, wanted)):
                            gap = (start + sec) / 10 - (sec + j)
                            store[f"{j}{b}.f64"] = np.asarray(
                                [np.sqrt(gap**2 + gap**2 + gap**2)], "<f8"
                            ).tobytes()
            pins = {k: sha256(v).hexdigest() for k, v in known.items()}
            out = Path(d) / "seven27"
            self.assertEqual(s.extract(path, out, pins), 80)
            for name, data in wanted.items():
                self.assertEqual((out / name).read_bytes(), data, name)
            self.assertEqual(len(s.manifest(out).splitlines()), 80)
            pins["80C-2.f32"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "not pinned 80C-2"):
                s.extract(path, Path(d) / "other", pins)

    def test_all_real_pins_exist(self):
        self.assertLessEqual(set(s.names()), set(s.pins()))


if __name__ == "__main__":
    unittest.main()
