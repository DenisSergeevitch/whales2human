"""The band limited energy detector of Raven Pro, in the open. With their settings it gives the selections of the published tables that we could test, begin and end

    python3 raven_detector.py SOUND.wav --min-frequency 1400 --max-frequency 4000 --min-duration 0.008125 --max-duration 0.0325 \\
        --min-separation 0.0325 --window 512 --step 26 --block 2 --hop 0.496 > selections.txt

The names are those of Raven's dialogs, times in seconds, window and step in samples. The output is a table in Raven's format. Needs numpy and scipy. What the numbers mean and how it was checked: README.md
"""

import argparse
import sys
import wave

import numpy as np
from scipy import fft, signal


def settings(rate, min_frequency, max_frequency, min_duration, max_duration, min_separation, window, step, block, hop, percentile=20, occupancy=70, snr=5):
    """The numbers of the dialogs in windows and bins. The lowest bin is rounded down and the highest up, times go to the nearest number of steps"""

    if not 0 <= min_frequency < max_frequency <= rate / 2:
        raise ValueError(f"The lowest frequency must be under the highest, and that at most half the sampling rate, {rate / 2:g} Hz")
    if window < 2 or window & (window - 1) or not 1 <= step <= window:
        raise ValueError("The window must be a power of 2, and the step from 1 to the window")

    def steps(seconds):
        return round(seconds * rate / step)

    k = dict(
        rate=rate, window=window, step=step, low=int(min_frequency * window / rate), high=int(np.ceil(max_frequency * window / rate)), block=steps(block), hop=steps(hop),
        shortest=steps(min_duration), longest=steps(max_duration), gap=steps(min_separation), percentile=percentile, filled=occupancy / 100, snr=snr,
    )  # fmt: skip
    if min(k["block"], k["hop"]) < 1 or k["longest"] < max(1, k["shortest"]):
        raise ValueError("Noise block, noise hop and the longest duration must be a step or longer, and the shortest duration no longer than the longest")
    return k


def runs(yes):
    """First and one past the last of each stretch of True"""
    edge = np.flatnonzero(np.diff(np.concatenate([[False], *yes, [False]])))
    return edge[::2], edge[1::2]


class Detector:
    """Takes the sound in pieces of any length: push(), push() ... end()"""

    def __init__(self, k):
        self.k, self.shape = k, signal.windows.hann(k["window"], sym=False).astype(np.float32)
        self.sound, self.power, self.first, self.over, self.silent, self.blocks = np.empty(0, np.float32), np.empty(0), 0, [], [], 0

    def push(self, sound):
        """Power of the band in every frame. Single precision fits the published tables"""
        k, x = self.k, np.concatenate([self.sound, np.asarray(sound, np.float32)])
        n = max(0, (len(x) - k["window"]) // k["step"] + 1)
        power = np.empty(n)
        if n:
            frames = np.lib.stride_tricks.sliding_window_view(x, k["window"])[:: k["step"]]
            for i in range(0, n, 4096):
                X = fft.rfft(frames[i : min(n, i + 4096)] * self.shape)[:, k["low"] : k["high"] + 1]
                power[i : i + len(X)] = (X.real**2 + X.imag**2).sum(1, dtype=float)
        self.sound, self.power = x[n * k["step"] :].copy(), np.concatenate([self.power, power])
        while (self.blocks + 1) * k["block"] <= self.first + len(self.power):
            self.line()

    def line(self):
        """One noise level for a whole block: a percentile of the last window that begins no later than the block. Windows begin every hop and are as long as a block"""
        k, b = self.k, self.blocks * self.k["block"]
        window, block = (self.power[a - self.first :][: k["block"]] for a in (b // k["hop"] * k["hop"], b))
        self.over.append(block >= np.percentile(window, k["percentile"]) * 10 ** (k["snr"] / 10))
        self.silent.append(block == 0)
        self.blocks += 1
        keep = self.blocks * k["block"] // k["hop"] * k["hop"]
        self.power, self.first = self.power[keep - self.first :].copy(), keep

    def end(self):
        """Begin, end and occupancy of each selection, in seconds. Frames over the line are joined over gaps that are too short, then kept if the whole is neither too short nor too long and filled enough. In silence every frame counts as over the line, so a selection that is nothing but silence is dropped"""
        k = self.k
        if not self.blocks:
            return np.empty((0, 3))  # shorter than a noise block: no result, says the manual
        if self.blocks * k["block"] < self.first + len(self.power):
            self.line()
        a, z = runs(self.over)
        if not len(a):
            return np.empty((0, 3))
        cut = np.flatnonzero(a[1:] - z[:-1] >= k["gap"])
        first, last = np.r_[0, cut + 1], np.r_[cut, len(a) - 1]
        start, length = a[first], z[last] - a[first]
        filled = np.add.reduceat(z - a, first) / length
        quiet, sound = runs(self.silent)
        silent = np.r_[0, sound][np.searchsorted(quiet, start, "right")] >= start + length
        ok = (length >= k["shortest"]) & (length <= k["longest"]) & (filled >= k["filled"]) & ~silent
        begin = (start[ok] * k["step"] + (k["window"] - 1) / 2) / k["rate"]
        return np.c_[begin, begin + length[ok] * k["step"] / k["rate"], filled[ok]]


def detect(sound, k):
    d = Detector(k)
    d.push(sound)
    return d.end()


def pieces(path, channel=1):
    """The samples of one channel of a WAV file of whole numbers, ten million at a time"""
    with wave.open(path) as w:
        size, channels, left = w.getsampwidth(), w.getnchannels(), w.getnframes()
        if not 1 <= channel <= channels:
            raise ValueError(f"There is no channel {channel}, the file has {channels}")
        while raw := w.readframes(10_000_000):
            b = np.frombuffer(raw[: len(raw) // (channels * size) * channels * size], np.uint8).reshape(-1, channels, size)[:, channel - 1]
            left -= len(b)
            if size == 1:
                yield b[:, 0].astype(np.float32) - 128
            else:
                x = np.zeros((len(b), 4), np.uint8)
                x[:, 4 - size :] = b
                yield (x.view("<i4")[:, 0] >> 8 * (4 - size)).astype(np.float32)
        if left:
            raise ValueError(f"The file is cut off: {left / w.getframerate():.1f} s of sound are missing at its end")


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("sound", help="a WAV file of 8, 16, 24 or 32 bits")
    for name, text in (
        ("min-frequency", "Hz"),
        ("max-frequency", "Hz"),
        ("min-duration", "s"),
        ("max-duration", "s"),
        ("min-separation", "s"),
        ("block", "noise block size, s"),
        ("hop", "noise hop size, s"),
    ):
        p.add_argument("--" + name, type=float, required=True, help=text)
    p.add_argument("--window", type=int, required=True, help="samples, a power of 2, Hann")
    p.add_argument("--step", type=int, required=True, help="samples from one window to the next: 26 of 512 is an overlap of 95%%")
    for name, value, text in (("percentile", 20, "noise percentile"), ("occupancy", 70, "minimum occupancy, %%"), ("snr", 5, "signal to noise ratio threshold, dB")):
        p.add_argument("--" + name, type=float, default=value, help=f"{text}, {value} if not given")
    p.add_argument("--channel", type=int, default=1)
    o = vars(p.parse_args())
    path, channel = o.pop("sound"), o.pop("channel")
    try:
        with wave.open(path) as w:
            d = Detector(settings(w.getframerate(), **o))
        for x in pieces(path, channel):
            d.push(x)
    except wave.Error as error:
        return f"{path}: {error}. It must be a WAV file with whole numbers of 8 to 32 bits, no floating point"
    except (ValueError, OSError) as error:
        return f"{path}: {error}"
    found, k, seconds = d.end(), d.k, o["step"] / d.k["rate"]
    print(
        f"{len(found)} selections of {k['shortest'] * seconds:.4g} to {k['longest'] * seconds:.4g} s ({k['shortest']} to {k['longest']} steps) between {k['low'] * k['rate'] / k['window']:g} and {k['high'] * k['rate'] / k['window']:g} Hz, "
        f"{o['snr']:g} dB over the noise in {o['occupancy']:g}% of the steps. Noise from {k['block'] * seconds:.4g} s ({k['block']} steps), every {k['hop'] * seconds:.4g} s ({k['hop']} steps)."
        + ("" if d.blocks else " The sound is shorter than one noise block, so nothing can be found.")
        + (f" {silent * seconds:.4g} s are silence, all zeros: do not trust selections beside them." if (silent := sum(int(x.sum()) for x in d.silent)) else ""),
        file=sys.stderr,
    )
    print("Selection\tView\tChannel\tBegin Time (s)\tEnd Time (s)\tLow Freq (Hz)\tHigh Freq (Hz)\tOccupancy")
    for i, (a, z, filled) in enumerate(found, 1):
        print(f"{i}\tSpectrogram 1\t{channel}\t{a:.9f}\t{z:.9f}\t{o['min_frequency']:.3f}\t{o['max_frequency']:.3f}\t{filled:.4f}")


if __name__ == "__main__":
    sys.exit(main())
