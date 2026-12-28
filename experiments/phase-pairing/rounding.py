"""Inspect alternative cut positions. Never substitutes for either exact replay."""

import math
import sys
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from itertools import product
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import arrivals  # noqa: E402
import choice as c  # noqa: E402
import confidence  # noqa: E402
import frontier  # noqa: E402
import subsample as sub  # noqa: E402


class Audit:
    def __init__(self):
        self.blocks = []

    def capture(self, vla, samples, start):
        """Observe the four original peak arrays before the clock and lag conversions."""
        peak, picks = vla.peak, []

        def save(*args):
            value = peak(*args)
            picks.append(value)
            return value

        with patch.object(vla, "peak", save):
            rows, noise = vla.clicks(samples)
        if len(rows):
            center, upper, lower, bottom = picks
            local = np.column_stack([upper, center, lower, bottom])
            np.testing.assert_array_equal(center / c.RATE, rows[:, 0])
            np.testing.assert_array_equal(
                local[:, [0, 2, 3]] - center[:, None], rows[:, 1:4]
            )
            z = rows.astype("float32")
            keep = z[:, 11] > z[:, 13]
            raw = np.column_stack([rows[:, 0] + start, z[:, 1:4], keep])
            self.blocks.append((local[keep], start * c.RATE, raw))
        return rows, noise

    def select(self, t, delays, links):
        # Integer block offsets are even, so this preserves nearest-even parity.
        local = np.concatenate([a for a, _, _ in self.blocks])
        base = np.concatenate([np.full(len(a), offset) for a, offset, _ in self.blocks])
        assert len(local) == len(t)
        self.native = (np.rint(local).astype(int) + base[:, None])[links]
        self.halves = int(np.sum(local[links] % 1 == 0.5))
        self.t = t[links[:, 0]]
        self.lag = delays[links[:, 0], 2]
        self.bottom = local[links[:, 0], 3] + base[links[:, 0]]

    def variants(self, track, marks):
        stored = np.rint(marks).astype(int)
        single = stored.copy()
        print(
            "native halves",
            self.halves,
            "of",
            stored.size,
            "changed cuts",
            np.sum(stored != self.native),
        )
        if track == 303:
            hits = np.flatnonzero(abs(self.t - 7539.6538) <= 0.0001)
            if len(hits) != 1:
                print("single pick unavailable, matches", len(hits))
            else:
                i = hits.item()
                residual = (
                    Fraction(float(self.t[i])) * c.RATE
                    + Fraction(float(self.lag[i]))
                    - Fraction(147264495, 2)
                )
                print(
                    "link",
                    i,
                    "native",
                    float(self.bottom[i]),
                    "stored",
                    float(marks[i, 0, 3]),
                )
                print(
                    "stored inputs minus 73632247.5",
                    residual,
                    "samples",
                    float(residual),
                )
                single[i, 0, 3] = self.native[i, 0, 3]
                print("rounded stored", stored[i, 0, 3], "native", single[i, 0, 3])
        return {"stored": stored, "native": self.native, "single": single}


def scores(audio, ticks, time):
    wave, good = c.cuts(audio, ticks)
    starts = c.groups(ticks, time, good, 5)
    if not len(starts):
        raise ValueError("No five-link groups to score")
    z = c.features(wave)[0][:, 0]
    j = starts[:, None]
    options = j + np.arange(1, 4)
    a = sum(sub.maxima(z, r, r, j + 2, options) for r in (j, j + 4)) / 2
    return np.floor(time[starts] / 60).astype(int), a


def report(track, data):
    minutes, values = data[track]
    train = np.concatenate(
        [x[:, ::2].max(1) for k, (_, x) in data.items() if (k == 671) != (track == 671)]
    )
    cut = np.sort(train, axis=0)[math.ceil(0.90 * len(train)) - 1]
    print("track", track, "groups", len(minutes), "budget", len(minutes) * 3 // 20)
    for step in (0, -1):
        s = values[..., step]
        counts = c.evaluate(s, cut[step]).sum(0)
        print(
            "grid",
            sub.STEPS[step],
            "cut",
            f"{cut[step]:.6f}",
            "top right wrong abstain false",
            *counts[:5],
        )
        if step == 0:
            groups = [s[minutes == m] for m in np.unique(minutes)]
            best = frontier.combine(groups, confidence.monotone)
            print("integer bound", best[3 * len(minutes) // 20])
        else:
            sub.ceilings(s, minutes, sub.ERROR)


def selection(folder, raw, data):
    t, delays, keep = raw[:, 0], raw[:, 1:4], raw[:, 4].astype(bool)
    times = [6903.7438, 6974.0700, 7076.7715, 7531.3333]
    hits = [np.flatnonzero(abs(t - second) <= 0.0001) for second in times]
    if any(len(x) != 1 for x in hits):
        print("selection unavailable, matches", *map(len, hits))
        return
    indices = np.concatenate(hits)
    stem = "2018_0707_065929"
    curves = arrivals.directions(stem, arrivals.FILES[stem][1])
    train = data[671][1][:, ::2, 0].max(axis=1)
    cut = np.sort(train)[math.ceil(0.90 * len(train)) - 1]
    print(
        "303 selection, observed",
        "".join(map(str, keep[indices].astype(int))),
        "August cut",
        f"{cut:.6f}",
    )
    print("mask links groups budget top right wrong abstain false bound")
    with arrivals.sf.SoundFile(folder / f"SHRU_{stem}.flac") as audio:
        for bits in product((0, 1), repeat=4):
            use = keep.copy()
            use[indices] = bits
            with redirect_stdout(StringIO()):
                marks = arrivals.match(t[use], delays[use], curves[303], curves[304])
                ticks = np.rint(marks).astype(int)
                wave, good = c.cuts(audio, ticks)
                time = marks[:, 0, 1] / c.RATE
                starts = c.groups(ticks, time, good, 5)
            s = c.candidates(*c.features(wave), starts)["phase"]
            minutes = np.floor(time[starts] / 60).astype(int)
            if np.array_equal(keep, use):
                np.testing.assert_array_equal(minutes, data[303][0])
                np.testing.assert_allclose(s, data[303][1][..., 0], rtol=0, atol=1e-10)
            budget = 3 * len(starts) // 20
            groups = [s[minutes == m] for m in np.unique(minutes)]
            best = frontier.combine(groups, confidence.monotone)[budget]
            counts = c.evaluate(s, cut).sum(0)
            print(
                "".join(map(str, bits)),
                len(ticks),
                len(starts),
                budget,
                *counts[:5],
                best,
            )


def main(folder):
    audit = Audit()
    data = {"stored": {}, "native": {}, "single": {}}
    print("Diagnostic only. Link counts and timing hashes can differ from choice.txt.")
    for k, marks, audio in c.inputs(folder, audit=audit):
        if k == 303:
            july = np.concatenate([raw for _, _, raw in audit.blocks])
        variants = audit.variants(k, marks)
        for name, ticks in variants.items():
            print(name)
            if name != "stored" and np.array_equal(ticks, variants["stored"]):
                data[name][k] = data["stored"][k]
            else:
                data[name][k] = scores(audio, ticks, marks[:, 0, 1] / c.RATE)
    for name, tracks in data.items():
        print("reading", name)
        for k in tracks:
            report(k, tracks)
    selection(folder, july, data["stored"])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
