"""Selected mechanism check using original AEON recordings. See follow-up.md."""
import csv
import hashlib
from itertools import product
import json
import os
from pathlib import Path
import sys
import tempfile

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check import bins, distance, regroup
from grid import MISSING, sweep
from source import AXES, CSV, calendar, readings, table, verify

UNIT = 10**6


def selected(folder):
    for year in AXES:
        for f, t, az in readings(calendar(year), folder):
            q = sweep(f, t, az, UNIT)
            v = q.nearby[1::2]
            choose = ((q.nearby != MISSING).all(0) & (v.min(0) < 0) & (v.max(0) > 0))
            if choose.any():
                yield f, t, az, np.argwhere(choose)


def detector():
    for entry in (HERE / "detector.sha256").read_text().splitlines():
        sha, name = entry.split()
        data = (HERE.parent / name).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(data).hexdigest() != sha:
            raise ValueError(f"Check the version of {name}")
    sys.path.insert(0, str(CSV))
    import slow
    return slow


def from_audio(f, audio, slow):
    import soundfile
    with (CSV / "sha256.csv").open() as file:
        row, = [r for r in csv.DictReader(file) if r["recording"].split(".")[1] == f.stamp]
    name = row["recording"]
    path = audio / Path(row["file"]).name
    with path.open("rb") as stream:
        assert path.stat().st_size == int(row["bytes"])
        assert hashlib.file_digest(stream, "sha256").hexdigest() == row["sha256"]
    with soundfile.SoundFile(path) as s:
        assert s.channels == 4 and s.samplerate == 16000
        wave = s.read(-1, dtype="float32", always_2d=True).T
    lander = slow.lander
    assert not lander.quiet(wave)[0]
    peaks = lander.usable(lander.detect(wave)[0]).astype("f4")
    del wave
    settings = json.loads((CSV / "array.json").read_text())[str(f.year)]
    cal = {k: np.array(v) for k, v in settings.items()}
    d, v = lander.directions(peaks, cal, 11.8)
    t, az = d[:, 0].astype(float), lander.azel(v, cal["up"])[0]
    old = {int(float(r["bearing"])): r["clicks_in_5s"] for r in table(f.year, "listeners")
           if r["recording"] == name and r["who"] == "listener"}
    n, = {len(s) for s in old.values()}
    original = {int(c): np.minimum(np.histogram(x, 5*np.arange(n+1))[0], 35)
                for c, x in slow.listeners(t, az, f.callers)}
    agree = sum(c in original and np.array_equal(original[c], [int(k, 36) for k in s])
                for c, s in old.items())
    print("published / sound / identical direction and full bin row",
          len(old), len(original), agree)
    keep = np.all(distance(az[:, None], f.callers, 1) > 15, axis=1)
    print("usable, directed, outside caller exclusion", len(peaks), len(d), int(keep.sum()))
    # Numerical check of the selected examples only. Use the original functions
    # with full-precision caller bearings and listener angles at the cell midpoints.
    bouts = slow.bouts(t, az, d[:, 1], d[:, 9])
    published = [(r["begin"], r["bearing"]) for r in table(f.year, "bouts")
                 if r["recording"] == name]
    rebuilt = [(f"{v[0]:.2f}", f"{v[5]:.1f}") for v in bouts]
    print("original detector reproduces printed begins and bearings",
          sorted(published) == sorted(rebuilt))

    def literal(phase, index, split, expected):
        calls = [v[5] - phase for v in bouts]
        hits = dict(slow.listeners(t, az - phase, calls))
        x = hits.get(index - 180, np.array([]))
        x = x[(x >= (split-12)*5) & (x < (split+12)*5)]
        print("unrounded phase", f"{phase:.7f}", "same in-window peaks",
              np.array_equal(x, np.sort(expected)), "active", *bins(x, split))

    return t[keep], az[keep], literal, peaks


def detail(f, t, az, j, k, literal=None):
    """Check all cells directly, including isolated boundary outcomes."""
    out = sweep(f, t, az, UNIT)
    delta = out.nearby[:, j, k]
    start = f.starts[k]
    minute = (t >= (start-12)*5) & (t < (start+12)*5)
    states = {-1: {}, 1: {}}
    for key, expected in zip(out.key, delta):
        hit = [(i, m) for i, m in regroup(t, az, key, UNIT)
               if distance(2*UNIT*i + key, 2*UNIT*f.original[j], 2*UNIT) <= 12*UNIT]
        if not hit:
            assert expected == MISSING
            continue
        (i, m), = hit
        b, a = bins(t[m], start)
        assert expected == a-b
        if key % 2 and a != b:
            state = int(i), frozenset(m[minute[m]]), b, a
            states[1 if a > b else -1].setdefault(state, int((key-1)//2))
    edges = np.r_[out.key[::2]//2, UNIT]
    widths = np.diff(edges)
    sign = np.sign(delta[1::2])
    sign[delta[1::2] == MISSING] = MISSING
    print("widths in microdegrees (-, zero, +, missing)",
          *(widths[sign == i].sum() for i in (-1, 0, 1, MISSING)),
          "always matched", bool(np.all(delta != MISSING)))
    if all(states.values()):
        def rank(pair):
            ((i, u, *_), (h, v, *_)) = pair
            return i != h, len(u ^ v), states[-1][pair[0]], states[1][pair[1]]
        pair = min(product(states[-1], states[1]), key=rank)
        (i, u, b, a), (h, v, d, c) = pair
        print("same index possible", i == h, "selected before/after", b, a, "vs", d, c,
              "peaks shared/union", len(u & v), len(u | v),
              "open cell left edges", *rank(pair)[2:])
        if literal is not None:
            for (index, peaks, *_), left in zip(pair, rank(pair)[2:]):
                right = edges[np.searchsorted(edges, left)+1]
                literal((left+right)/(2*UNIT), index, start, t[list(peaks)])
    return edges, sign, bool(np.all(delta != MISSING))


def compare(x, y):
    edges = np.union1d(x[0], y[0])
    a, b = [s[np.searchsorted(e, edges[:-1], side="right")-1] for e, s, _ in (x, y)]
    both = [int(np.diff(edges)[(a == i) & (b == i)].sum()) for i in (-1, 1)]
    print("both negative / both positive widths", *both, "survives", y[2] and min(both) > 0)


def main(folder, audio):
    verify(folder)
    slow = detector()
    for f, t, az, cases in selected(folder):
        print(f.stamp, "released peaks after screens", len(t), flush=True)
        u, angle, literal, _ = from_audio(f, audio, slow)
        for j, k in cases:
            print("published listener and eligible start, one-based", j+1, k+1)
            print("release")
            x = detail(f, t, az, j, k)
            print("sound")
            y = detail(f, u, angle, j, k, literal)
            compare(x, y)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Keep assertions enabled.")
    with tempfile.TemporaryDirectory() as cache:
        os.environ["NUMBA_CACHE_DIR"] = cache
        main(Path(sys.argv[1]), Path(sys.argv[2]))
