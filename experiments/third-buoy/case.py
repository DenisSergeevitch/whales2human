"""Post-score examples. Recheck the Jan 4 detector gap and the Dec 29 false agreement."""
from fractions import Fraction
from itertools import combinations
from math import dist
from pathlib import Path
import sys

import numpy as np
from scipy.signal import butter, sosfilt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audio
import pulse
import separation

PANEL = HERE / "supplement"
DAY = "2024-01-04"


def project(a, b, seq):
    _, left, mid, right, _ = seq
    return round(a + Fraction((mid-left)*(b-a), right-left))


def examples():
    rows = audio.rows(PANEL / "gaps.csv")
    for date, target, anchor in [("2023-12-29", "A", 2935297), (DAY, "C", 2187996)]:
        views = [r for r in rows if (r["date"], r["target"], int(r["a"])) ==
                 (date, target, anchor)]
        first, other = views
        assert [r["keep"] for r in views] == ["1", "0"]
        assert all(first[k] == other[k] for k in "pabn")
        a, b = int(first["a"]), int(first["b"])
        seqs = {}
        for r in views:
            seq = tuple(int(r["w"+k]) for k in "PAMBN")
            seqs[r["witness"]] = seq
            q = project(a, b, seq)
            assert q == int(r["at_q"])
            print(date, r["witness"], "predicts", q, "hit", r["q"])
        if date != DAY:
            yield date, seqs, views
            continue
        match, = [r for r in audio.rows(PANEL / "matches.csv") if r["state"] == "single"]
        assert all(match[k] == first[k] for k in ("date", "target", "a", "b"))
        seqs["D"] = tuple(int(match[k]) for k in ("dp", "da", "m", "db", "dn"))
        ref = project(a, b, seqs["D"])
        assert ref == int(match["r"])
        peak = int(first["at_q"]) + int(first["offset"])
        assert peak == int(other["at_q"]) + int(other["offset"])
        seqs[target] = int(first["p"]), a, peak, b, int(first["n"])
        print(date, "D projects to", ref, "C peak", peak)
        print("120 ms early and late hits", first["early"], first["late"])
        for k in ("q", "half", "linear", "mirror"):
            print(k, "absolute ms from D", abs(int(first["at_"+k])-ref)/16)
        yield date, seqs, views


def spacing(tracks, day, seqs, views):
    def xyz(dev, sample):
        t, *pos = tracks[day, dev].T
        return [np.interp(sample/16000, t, axis) for axis in pos]

    if day != DAY:
        r = views[0]
        seqs = dict(seqs, A=(int(r["p"]), int(r["a"]), None, int(r["b"]), int(r["n"])))
    for u, v in combinations(sorted(seqs), 2):
        excess = [abs(i-j)*1468/16000 - dist(xyz(u, i), xyz(v, j))
                  for i, j in zip(seqs[u], seqs[v]) if i is not None and j is not None]
        print(day, u+v, "max excess m", round(max(excess), 3), "across", len(excess), "times")


def noise(cache, g):
    row, = [r for r in audio.manifest(PANEL) if r["date"] == DAY and r["device"] == "C"]
    x = audio.read(cache, row)
    # Direct four-channel power on explicit eight-sample windows. No steering.
    sos = butter(4, (2000, 7600), "bandpass", fs=16000, output="sos")
    y = sosfilt(sos, x, axis=1).astype("f4")

    def energy(times):
        z = y[:, times[:, None] + np.arange(-4, 4)]
        return np.square(z, dtype="f8").sum(axis=(0, 2))/8

    q = int(g["at_q"])
    grid = q + np.arange(-64, 65)
    power = energy(grid)
    peak = grid[power.argmax()]
    assert peak == q + int(g["offset"])
    ordinary = pulse.detect(x)
    direction, = ordinary.u[ordinary.t == int(g["a"])]
    for shift in (0, 8000):
        start = ((q+shift)//16000)*16000 - shift
        median = np.median(energy(start + np.arange(0, 16000, 8)))
        marks = pulse.detect(x, pad=shift) if shift else ordinary
        close = marks.t[(abs(marks.t-q) <= 64) & (marks.u @ direction >= pulse.CONE)]
        print("background start s", start/16000, "power ratio", round(power.max()/median, 6),
              "dB", round(10*np.log10(power.max()/median), 5), "ordinary marks", close)
        assert close.tolist() == ([peak] if shift else [])


if __name__ == "__main__":
    cases = list(examples())
    if len(sys.argv) > 1:
        cache = Path(sys.argv[1]).resolve()
        # A full replay is optional. Only C on Jan 4 is needed for the noise check.
        audio.main(cache, PANEL, only=(DAY, "C"))
        tracks = separation.original(cache, PANEL)
        for day, seqs, views in cases:
            spacing(tracks, day, seqs, views)
            if day == DAY:
                noise(cache, views[0])
