"""T-803 / #836. Compare within- and cross-receiver spectral order."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import median
import sys

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sensor_shape import may_inputs

PINS = {
    "sensor-shape.sha256": "bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac",
    "recipient/wham.csv": "174da5e37dd2e53d43c804602d2522ee46a1c7b1fb1aa88a8c4013bc96cdf3a0",
    "lead-runs/clips.sha256": "16dd0636f179672581261743da1467e4d50fbd73b7ac1e902bf4d6f0f42b94c7",
}
ROLES = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def check(path, pin):
    if sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(path.name)


def match(calls, hide):
    # Repeat T-202 with optional deletion of the third timestamp.
    a, b = [[r for k in calls if k.startswith(tag) for r in calls[k]]
            for tag in ("sw140a", "sw140b")]
    hits = defaultdict(list)
    degree = Counter()
    for x, y in product(a, b):
        if len(x.marks) != len(y.marks) or len(x.marks) < 4:
            continue
        offset = y.marks - x.marks
        if max(abs(np.diff(np.delete(offset, 2) if hide else offset))) <= 120:
            hits[x.file, y.file].append((x, y, int(offset[0])))
            degree.update((x.key, y.key))
    for key, group in sorted(hits.items()):
        single = [(x, y, d) for x, y, d in group if degree[x.key] == degree[y.key] == 1]
        good = []
        if len(single) >= 4:
            for x, y, d in single:
                others = [v for u, _, v in single if u.key != x.key]
                if abs(d - median(others)) <= 900:
                    good.append((x, y))
        print("match", *key, "hidden" if hide else "all", len(group), len(single), len(good))
        yield from good


@dataclass
class Row:
    group: str
    lines: tuple
    roles: tuple
    start: np.ndarray
    end: np.ndarray
    signs: np.ndarray
    peak: float
    hidden: bool


def measure(group, lines, roles, views, ms, hidden=False, shift=0):
    starts, ends, chunks = [], [], []
    for x, marks in views:
        t = marks[:3]
        if min(np.diff(marks)) < 20*ms or t[0] < 20*ms or t[2]+20*ms > len(x):
            return None
        starts.append(t[0]-16*ms)
        ends.append(t[2]+4*ms)
        chunks.append([[x[q:q+4*ms] for q in t + (shift+k)*ms] for k in (0, -16)])
    waves = np.array(chunks)  # view, mark/background, position, sample
    peaks = np.max(abs(waves), axis=-1)
    if not peaks.all():
        return None
    mag = abs(np.fft.rfft(waves, n=256*ms//60, axis=-1))[..., 9:69]
    padded = np.pad(mag, ((0, 0), (0, 0), (0, 0), (4, 4)), mode="edge")
    mean = np.lib.stride_tricks.sliding_window_view(padded, 9, axis=-1).mean(axis=-1)
    signs = np.sign(np.diff(mag-mean, axis=-1))
    return Row(group, lines, roles, np.array(starts), np.array(ends), signs,
               peaks[:, 0].max(), hidden)


def disjoint(rows):
    last = defaultdict(lambda: np.zeros(2, dtype=int))
    for r in sorted(rows, key=lambda r: (r.group, r.end[0], r.lines)):
        if np.all(r.start >= last[r.group]):
            last[r.group] = r.end
            yield r


def scores(row, target):
    # Rows A->B, B->A, A->A, B->B. Mean across 59 frequency steps.
    return np.array([50*(1+(row.signs[i, :, :2] *
                            target.signs[j, :, 2:3]).mean(axis=-1))
                     for i, j in ((0, 1), (1, 0), (0, 0), (1, 1))])


def contrast(matrix):
    return matrix[..., 1]-matrix[..., 0]


def fmt(values):
    return " ".join(f"{x:.6f}" for x in np.ravel(values))


def report(label, rows, detail=False, rotate=False):
    if not rows:
        print(label, "empty")
        return
    s = np.stack([scores(r, r) for r in rows])
    mean = s.mean(axis=0)
    cross = mean[:2].mean(axis=0)
    within = mean[2:].mean(axis=0)
    gains = contrast(s[:, :2, 0].mean(axis=1))
    print(label, len(rows), "cross 1 2 gain", fmt(cross[0]), fmt(contrast(cross[0])),
          "within 1 2 gain", fmt(within[0]), fmt(contrast(within[0])),
          "background gains cross within", fmt([contrast(cross[1]), contrast(within[1])]))
    if not detail:
        return
    print("directions AB BA AA BB, first second", fmt(mean[:, 0]),
          "gains", fmt(contrast(mean[:, 0])))
    ties = np.isclose(gains, 0, atol=1e-10)
    print("wins ties losses", sum((gains > 0) & ~ties), sum(ties), sum((gains < 0) & ~ties))
    for i, r in enumerate(rows):
        print("row", r.group, *r.lines, *r.roles, int(r.hidden), f"{r.peak:.6f}",
              fmt(s[i, :, 0]), "cross gain", fmt(gains[i]))
    if len(rows) > 1:
        omits = (sum(gains)-gains)/(len(gains)-1)
        print("drop link", fmt([min(omits), max(omits)]))
    if rotate:
        for by_role in (False, True):
            strata = defaultdict(list)
            for r in rows:
                strata[r.group, r.roles if by_role else ()].append(r)
            values = []
            for group in strata.values():
                n = len(group)
                if n >= 2:
                    for i, r in enumerate(group):
                        fake = group[(i+n//2) % n]
                        values.append([scores(r, z)[:2, 0, 1].mean() for z in (r, fake)])
            print("rotate", "roles" if by_role else "all", len(values),
                  fmt(np.mean(values, axis=0)) if values else "-")


def may(data):
    calls, audio = may_inputs(data / "S04")
    blind = {(a.key, b.key) for a, b in match(calls, True)}
    groups = defaultdict(list)
    for a, b in match(calls, False):
        groups[a.file, b.file].append((a, b))
    for key, group in sorted(groups.items()):
        print("window", *key)

        def build(a, b, shift=0):
            return measure("/".join(key), (a.row, b.row), (a.role, b.role),
                           [(audio[r.file], r.marks) for r in (a, b)], 60,
                           (a.key, b.key) in blind, shift)

        raw = [r for a, b in group if (r := build(a, b)) is not None]
        kept = list(disjoint(raw))
        report("unthinned", raw)
        report("paired", kept, True, True)
        report("below-ceiling", [r for r in kept if r.peak < .999])
        report("single-credit", [r for r in kept if sum(r.roles) == 1])
        report("hidden-third", [r for r in kept if r.hidden])
        chosen = {r.lines for r in kept}
        for shift in (-1, 1):
            report(f"shift {shift}", [r for a, b in group if (a.row, b.row) in chosen
                                     and (r := build(a, b, shift)) is not None])


def stereo(data):
    rate = 120000
    hashes = {k: v for v, k in (s.split() for s in
              (HERE / "lead-runs/clips.sha256").read_text().splitlines() if s)}
    parts = defaultdict(list)
    with (HERE / "recipient/wham.csv").open() as f:
        for row in csv.DictReader(f):
            name = "S07/" + row["file"]
            check(data / name, hashes[name])
            x, fs = sf.read(data / name)
            assert fs == rate and x.ndim == 2 and x.shape[1] == 2 and row["tag"] == "061b"
            start, end = (Fraction(row[k])*rate for k in ("start_s", "end_s"))
            assert round(end-start) == len(x)
            parts[row["group"]].append((start, x))
    assert sum(map(len, parts.values())) == 47
    shared = frames = 0
    for group, clips in sorted(parts.items()):
        origin = min(t for t, x in clips)
        clips = [(round(t-origin), x) for t, x in clips]
        size = max(i+len(x) for i, x in clips)
        joined = np.zeros((size, 2))
        seen = np.zeros(size, bool)
        for i, x in clips:
            span = slice(i, i+len(x))
            mask = seen[span]
            np.testing.assert_array_equal(joined[span][mask], x[mask])
            shared += mask.sum()
            joined[span] = x
            seen[span] = True
        assert seen.all()
        frames += size
        yield group, origin, joined
    print("stereo groups frames shared", len(parts), frames, shared)


def march(data):
    path = data / "S19A/roles.csv"
    check(path, ROLES)
    marks = []
    flow = Counter()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            if row["Tag"] != "sw061b":
                continue
            flow["rows"] += 1
            if row["Focal"] not in ("1.0", "0.0") or int(row["nClicks"]) < 3:
                flow["role/count"] += 1
                continue
            t, x, y = [Fraction(row[k] or "0") for k in ("TsTo", "ICI1", "ICI2")]
            if min(x, y) < Fraction(1, 50):
                flow["short"] += 1
                continue
            marks.append((i, int(float(row["Focal"])), (t, t+x, t+x+y)))
    options = defaultdict(list)
    for group, origin, xy in stereo(data):
        for i, role, times in marks:
            samples = np.array([round(t*120000-origin) for t in times])
            r = measure(group, (i,), (role,), [(x, samples) for x in xy.T], 120)
            if r is not None:
                options[i].append(r)
    raw = [z[0] for z in options.values() if len(z) == 1]
    kept = list(disjoint(raw))
    print("March", dict(flow), "unplaced", len(marks)-len(options),
          "multiple", len(options)-len(raw), "used groups", len({r.group for r in kept}))
    report("stereo-unthinned", raw)
    report("stereo", kept, True, True)
    for g in sorted({r.group for r in kept}):
        report(f"omit-group {g}", [r for r in kept if r.group != g])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    args = parser.parse_args()
    for filename, pin in PINS.items():
        check(HERE / filename, pin)
    may(args.data)
    march(args.data)
