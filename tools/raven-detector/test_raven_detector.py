"""python3 -m unittest test_raven_detector.py, without the internet. The proof against Raven itself is check.py"""

import io
import pathlib
import tempfile
import unittest
import wave
from contextlib import redirect_stderr, redirect_stdout
from unittest import mock

import numpy as np

import raven_detector as r

SPERM = dict(rate=16000, min_frequency=1400, max_frequency=4000, min_duration=0.008125, max_duration=0.0325, min_separation=0.0325, window=512, step=26, block=2, hop=0.496)
K = r.settings(**SPERM)
BLUE = [r.settings(2000, 70, 95, 9.984, 40.064, 1.024, 512, 26, *rest) for rest in ((60.032, 19.968, 50, 20, 4), (29.952, 1.024, 60, 30, 1))]


def clicks(seconds=30):
    """White noise with a loud short tone burst of 2.5 kHz every second"""
    x = np.random.default_rng(1).normal(0, 1000, 16000 * seconds)
    burst = 20000 * np.sin(2 * np.pi * 2500 * np.arange(80) / 16000) * np.hanning(80)
    at = np.arange(8000, 16000 * seconds - 8000, 16000)
    for a in at:
        x[a : a + 80] += burst
    return np.round(x).clip(-32768, 32767).astype(np.int32), at / 16000


def file(path, x, bits=2, channels=1):
    """The sound in the last channel, silence in the others"""
    raw = (np.asarray(x).astype("<i4") << 8 * (4 - bits)).view(np.uint8).reshape(-1, 4)[:, 4 - bits :]
    with wave.open(str(path), "wb") as w:
        w.setparams((channels, bits, 16000, 0, "NONE", ""))
        w.writeframes(np.hstack([np.zeros_like(raw)] * (channels - 1) + [raw]).tobytes())
    return path


def run(path, channel=1):
    line = ["x", str(path), "--channel", str(channel)]
    for k, v in SPERM.items():
        line += [] if k == "rate" else ["--" + k.replace("_", "-"), str(v)]
    with mock.patch("sys.argv", line), redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()) as notes:
        return r.main(), out.getvalue(), notes.getvalue()


class Settings(unittest.TestCase):
    def test_the_numbers_of_the_dialogs_become_those_seen_in_raven_tables(self):
        names = ("low", "high", "block", "hop", "shortest", "longest", "gap")
        for k, seen in (
            (K, (44, 128, 1231, 305, 5, 20, 20)),
            (r.settings(16000, 1400, 4000, 0.008, 0.032, 0.032, 256, 128, 2, 0.496), (22, 64, 250, 62, 1, 4, 4)),
            (BLUE[0], (17, 25, 4618, 1536, 768, 3082, 79)),
        ):
            self.assertEqual(tuple(k[n] for n in names), seen)

    def test_numbers_that_cannot_be_are_refused(self):
        for bad in (dict(max_frequency=9000), dict(min_frequency=5000), dict(window=500), dict(step=0), dict(step=513), dict(hop=0), dict(block=0.0001), dict(max_duration=0.001)):
            with self.assertRaises(ValueError, msg=bad):
                r.settings(**SPERM | bad)


class Finds(unittest.TestCase):
    def test_every_burst_is_found_at_its_time(self):
        x, at = clicks()
        found = r.detect(x, K)
        for a in at:
            self.assertLess(np.abs(found[:, 0] - a).min(), 0.02)

    def test_pieces_of_any_length_give_the_same_as_the_whole(self):
        x, _ = clicks()
        d, i, rng = r.Detector(K), 0, np.random.default_rng(2)
        while i < len(x):
            n = int(rng.integers(1, 40000))
            d.push(x[i : i + n])
            i += n
        np.testing.assert_array_equal(d.end(), r.detect(x, K))

    def test_a_gap_of_zeros_makes_no_finds(self):
        x, _ = clicks()
        x[16000 * 10 : 16000 * 20] = 0
        found = r.detect(x, K)
        self.assertFalse(((found[:, 1] > 10.05) & (found[:, 0] < 19.95)).any())

    def test_silence_and_sound_shorter_than_a_noise_block_give_nothing(self):
        for k in (K, *BLUE):
            for seconds in (0, 0.5, 3, 31, 65, 200):
                self.assertEqual(r.detect(np.zeros(int(seconds * k["rate"])), k).shape, (0, 3), (seconds, k["block"]))
        self.assertEqual(r.detect(clicks(2)[0][:31000], K).shape, (0, 3))

    def test_silence_inside_a_sound_is_no_selection_even_if_long_ones_are_allowed(self):
        x = np.random.default_rng(4).normal(0, 1000, 2000 * 300)
        x[2000 * 120 : 2000 * 155] = 0
        for k in BLUE:
            found = r.detect(x, k)
            self.assertFalse(((found[:, 0] >= 120.2) & (found[:, 1] <= 154.8)).any())


class Files(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = pathlib.Path(folder.name) / "a.wav"
        self.x = clicks(12)[0]

    def test_16_24_and_32_bits_and_the_second_channel_give_the_same_table(self):
        tables = {run(file(self.path, self.x, bits, channels), channels) for bits in (2, 3, 4) for channels in (1, 2)}
        texts = {t.replace("Spectrogram 1\t2", "Spectrogram 1\t1") for _, t, _ in tables}
        self.assertEqual({said for said, _, _ in tables}, {None})
        self.assertEqual(len(texts), 1)
        self.assertGreater(len(texts.pop().splitlines()), 10)

    def test_a_file_that_is_cut_off_is_refused(self):
        file(self.path, self.x)
        self.path.write_bytes(self.path.read_bytes()[:-32001])
        said, table, _ = run(self.path)
        self.assertIn("1.0 s of sound are missing", said)
        self.assertEqual(table, "")

    def test_the_settings_are_told_in_steps_and_a_sound_that_is_too_short_is_named(self):
        self.assertIn("(5 to 20 steps) between 1375 and 4000 Hz", run(file(self.path, self.x))[2])
        self.assertIn("shorter than one noise block", run(file(self.path, self.x[:16000]))[2])
        self.x[16000 * 4 : 16000 * 8] = 0
        self.assertIn(" s are silence", run(file(self.path, self.x))[2])

    def test_a_channel_that_is_not_there_is_refused(self):
        for channel in (0, 2):
            said, table, _ = run(file(self.path, self.x), channel)
            self.assertIn(f"no channel {channel}", said)
            self.assertEqual(table, "")


if __name__ == "__main__":
    unittest.main()
