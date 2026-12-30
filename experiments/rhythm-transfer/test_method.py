"""Synthetic checks only. No recordings or network required."""

import csv
import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import transfer as tr


class TransferTests(unittest.TestCase):
    def test_orthogonal_changes_and_reflection(self):
        rng = np.random.default_rng(124)
        d = np.diff(rng.normal(size=(1200, 3)), 2, axis=0)
        times = np.arange(48)*.77 + 40
        v = tr.vector(d, times)
        rotation, _ = np.linalg.qr(rng.normal(size=(3, 3)))
        for axes in (rotation, np.diag([-1, 1, 1])):
            changed = tr.vector(d @ axes, times)
            self.assertFalse(np.allclose(v, changed))
            np.testing.assert_allclose(tr.gram(v), tr.gram(changed), atol=1e-14)

    def test_gram_keeps_changes_in_relative_direction(self):
        x = np.ones((5, 3))
        y = x.copy()
        y[0] *= -1
        self.assertEqual((x*x).sum(), (y*y).sum())
        self.assertNotEqual(tr.gram(x.ravel())[1], tr.gram(y.ravel())[1])

    def test_each_wearer_once(self):
        records = dict(a=1., b=0., c=0.)
        out = tr.average(records, dict(a=1, b=2, c=2))
        self.assertEqual(np.mean(list(out.values())), .5)

    def test_full_omission_removes_both_sides_and_reweights(self):
        ids = {"1a": 1, "1b": 2, "2a": 2, "2b": 3, "3a": 4, "3b": 1,
               "4a": 3, "4b": 5}
        values = dict(zip(ids, [8, 7, 1, 0, 9, 6, 0, 1]))
        self.assertAlmostEqual(tr.without_dates(values, ids, 1), 2/3)

    def test_identity_guards(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(tr.matched.order, "check"):
            path = Path(folder) / "test.csv"
            keys = {t: spec[0] for t, spec in tr.TRAIN.items()}
            for i, (_, a, b) in tr.TEST.items():
                first, second, _ = tr.source.PAIRS[i]
                keys.update({first: a[0], second: b[0]})
            with path.open("w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["Tag", "IDN", "Name"])
                for tag, key in keys.items():
                    writer.writerow(["sw"+tag[5:], key, "name"+str(key)])
            train, test = tr.identities(path)
            self.assertTrue(set(train.values()).isdisjoint(test.values()))
            with path.open("a") as f:
                f.write("sw106a,5759,name5759\n")
            with self.assertRaises(ValueError):
                tr.identities(path)

    def test_calibration_does_not_touch_targets(self):
        calls = []
        fake = {"train": (1, 2)}
        with patch.object(tr, "TRAIN", fake), patch.object(tr.matched.order, "blocks",
                return_value=([1, 2], [])), patch.object(tr, "features",
                return_value=np.ones((2, 3, 15))), patch.object(tr, "template",
                return_value=np.ones(15)):
            with redirect_stdout(io.StringIO()):
                tr.fit({"train": 1}, {"train": [], "test": []}, {"train": (0, 1)}, calls.append)
        self.assertEqual(calls, ["train"])

    def test_anchor_times_and_directions(self):
        t = np.arange(48)*.8
        rows = np.array([t, 100+t+.005*np.sin(t)])
        pairs = tr.matched.match(rows)
        self.assertEqual(pairs.tolist(), [[0, 1]])
        alt = tr.matched.swap(rows[pairs], tr.matched.ANCHORS)
        np.testing.assert_array_equal(alt[..., tr.matched.ANCHORS],
                                      rows[pairs][..., tr.matched.ANCHORS])
        self.assertTrue(np.all(np.any(alt != rows[pairs], axis=-1)))

    def test_time_step_exclusion(self):
        self.assertIsNone(tr.native("sw15_091a", np.array([6400, 6414])))
        late = np.array([6462, 6500])
        np.testing.assert_allclose(tr.native("sw15_091a", late), late-11.23)


if __name__ == "__main__":
    unittest.main()
