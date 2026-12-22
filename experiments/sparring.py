"""T-130. Read two energy panels in Berkenbaum et al. arXiv:2609.12593v1."""

import argparse
import hashlib
from collections import Counter
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from statistics import fmean

import numpy as np
from pypdf import PdfReader
from scipy.signal import find_peaks

SHA = "7488d49345b84da6364e8e38933ccd4db3ac206b452c4ff6d4b494ed068e38aa"


@dataclass(frozen=True)
class Scene:
    number: int
    page: int
    start: int
    end: int
    x0: float
    pixels_per_s: float
    expected: tuple


SCENES = (Scene(3, 37, 33, 48, 91.5 - 743/14, 743/14, (102, 95)),
          Scene(8, 16, 0, 23, 38.5, 761.5/22, (82, 53)))


def digitize(pdf, scene, threshold=1.5):
    image = pdf.pages[scene.page - 1].images[0].image
    if image.size != (1946, 2149) or image.mode != "RGB":
        raise ValueError("Expected the original RGB panel")
    # Panel b. Colour differences cancel white and neutral grey marks.
    r, g, b = np.asarray(image, dtype=float)[:421, 964:1800].transpose(2, 0, 1)
    orange = (14 * (r - g) + 51 * (g - b)) / 2062
    teal = (38 * (g - b) - 30 * (r - g)) / 2062

    def stems(plane):
        # Below all markers. Use local prominence, never a later train's level.
        peaks, _ = find_peaks(plane[420, 35:], height=.16, prominence=.10, wlen=5)
        return [int(x) + 35 for x in peaks]

    ali, daren = stems(orange), stems(teal)
    if (len(ali), len(daren)) != scene.expected:
        raise ValueError(f"Scene {scene.number} disagrees with Table II")
    # Marker tops as row numbers. Smaller y means higher received energy.
    tops = {}
    for x in daren:
        rows = np.flatnonzero(teal[100:400, x] >= threshold)
        tops[x] = 100 + int(rows[0]) if rows.size else None
    return ali, tops


@dataclass(frozen=True)
class Case:
    t: float
    u: int
    v: int
    a: int
    b: int
    rise: float
    observed: int

    @property
    def update(self):
        return max(-1., min(1., self.rise / 4))

    @property
    def baseline(self):
        return max(0., self.v + (self.v - self.u + self.b - self.a) / 4)

    def errors(self):
        forecasts = (self.v, self.v + (self.v - self.u) / 4, self.baseline,
                     self.baseline + self.update, self.baseline - self.update)
        return tuple(abs(max(0., f) - self.observed) for f in forecasts)


def windows(scene, tracks, dx=0, grid=0., omit=None, daren_times=None):
    ali, tops = tracks

    def times(xs, role):
        overrides = daren_times if role == "Daren" and daren_times else {}
        return [(overrides.get(x, scene.start + (x + dx - scene.x0) / scene.pixels_per_s), x)
                for x in xs if (role, x) != omit]

    orange, teal = times(ali, "Ali"), times(tops, "Daren")

    def count(left):
        return sum(left <= s < left + .5 for s, _ in orange)

    def peak(left):
        ys = [tops[x] for s, x in teal if left <= s < left + .5]
        return len(ys), min((y for y in ys if y is not None), default=None)

    cases, tally = [], Counter()
    for k in range(2, 2 * (scene.end - scene.start)):
        t = scene.start + k / 2 + grid
        if t - 1 < scene.start or t + .75 > scene.end:
            continue
        u, v = count(t - 1), count(t - .5)
        (a, y0), (b, y1) = peak(t - 1), peak(t - .5)
        if not min(u, v, a, b):
            tally["no_history"] += 1
            continue
        if y0 is None or y1 is None:
            tally["no_peak"] += 1
            continue
        rise = (y0 - y1) / 9.7
        outcome = count(t + .25)
        cases.append(Case(t, u, v, a, b, rise, outcome))
        tally["scored" if outcome else "no_return"] += 1
    return cases, tally


def scored(cases):
    return [c for c in cases if c.observed]


def averages(cases):
    return tuple(map(fmean, zip(*(c.errors() for c in cases))))


def shifts(cases):
    # Every cyclic shift of Daren's level updates, including identity.
    return [fmean(abs(c.observed - max(0., c.baseline + cases[i-k].update))
                  for i, c in enumerate(cases)) for k in range(len(cases))]


def fmt(seq):
    return " ".join(f"{x:.5f}" for x in seq)


def summary(scene, tracks, details, daren_times=None):
    cases, tally = windows(scene, tracks, daren_times=daren_times)
    rows = scored(cases)
    print("scene", scene.number, "Ali Daren unreadable", *map(len, tracks),
          sum(y is None for y in tracks[1].values()), dict(tally))
    if details:
        print("t Ali_old Ali_recent Daren_old Daren_recent dB_change shared cue_forecast",
              "observed errors(persist own shared cue opposite)")
        for c in cases:
            print(c.t, c.u, c.v, c.a, c.b, fmt((c.rise, c.baseline,
                  max(0., c.baseline + c.update))), c.observed or "missing",
                  fmt(c.errors()) if c.observed else "")
    gains = [c.errors()[2] - c.errors()[3] for c in rows]
    print("wins ties losses", sum(g > 0 for g in gains), gains.count(0),
          sum(g < 0 for g in gains))
    print("MAE persist own shared cue opposite", fmt(averages(rows)))
    null = shifts(rows)
    print("mean nonzero rotation MAE", fmt([fmean(null[1:])]))
    return rows, null


def check(tracks, **args):
    gain, sizes = [], []
    for scene, pair in zip(SCENES, tracks):
        rows = scored(windows(scene, pair, **args)[0])
        sizes.append(len(rows))
        errors = averages(rows)
        gain.append(errors[2] - errors[3])
    return fmean(gain), sizes


def sensitivity(pdf, tracks):
    for args in (dict(dx=-1), dict(dx=1), dict(grid=-.125), dict(grid=.125)):
        gain, sizes = check(tracks, **args)
        print(args, sizes, "gain", fmt([gain]))
    strong = [digitize(pdf, scene, 2.) for scene in SCENES]
    gain, sizes = check(strong)
    print("edge 2.0", sizes, "gain", fmt([gain]))

    # Drop one extracted mark, never one forecast. Rebuild both histories
    # and all later observations in the affected scene.
    trials = []
    for i, (scene, pair) in enumerate(zip(SCENES, tracks)):
        other = scored(windows(SCENES[1-i], tracks[1-i])[0])
        ref = averages(other)
        for role, xs in zip(("Ali", "Daren"), pair):
            for x in xs:
                subset = scored(windows(scene, pair, omit=(role, x))[0])
                err = averages(subset)
                gain = (err[2] - err[3] + ref[2] - ref[3]) / 2
                trials.append((gain, scene.number, role, x, len(subset) + len(other)))
    print("one-click omissions", len(trials), "positive", sum(g > 0 for g, *_ in trials))
    for label, row in (("min", min(trials)), ("max", max(trials))):
        print(label, "gain scene role x total_scored", fmt(row[:1]), *row[1:])


def review_times(scene, tracks, times):
    """Match the four track-4 timestamps in review 6431604142 to plotted levels."""
    if scene.number != 3 or not all(34.5 <= t < 35 for t in times) or not all(
            right > left for left, right in zip(times, times[1:])):
        raise ValueError("Expected four ordered scene 3 times in [34.5, 35)")
    mapped = {}
    for row, t in zip((152, 154, 156, 159), times, strict=True):
        pos = scene.x0 + (t - scene.start) * scene.pixels_per_s
        matches = [x for x in tracks[1] if abs(x - pos) <= 1]
        if len(matches) != 1 or matches[0] in mapped:
            raise ValueError(f"Track 4 index {row} has no unique match within one pixel")
        x = matches[0]
        plotted = scene.start + (x - scene.x0) / scene.pixels_per_s
        print("track 4 index, x, plot s, review s, plot minus review ms",
              row, x, fmt((plotted, t, 1000 * (plotted - t))))
        mapped[x] = t
    before, after = (windows(scene, tracks, daren_times=v)[0] for v in (None, mapped))
    old, new = ({c.t: c for c in cases} for cases in (before, after))
    print("scene 3 issue times removed / added", sorted(old.keys() - new.keys()),
          sorted(new.keys() - old.keys()))
    print("changed common histories", sorted(t for t in old.keys() & new.keys()
                                             if old[t] != new[t]))
    return mapped


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--review-times", type=float, nargs=4,
                        metavar=("T152", "T154", "T156", "T159"),
                        help="substitute four scene 3 Daren times (seconds) from PR 130")
    args = parser.parse_args()
    if hashlib.sha256(args.paper.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected arXiv:2609.12593v1 PDF")
    pdf = PdfReader(args.paper)
    tracks = [digitize(pdf, scene) for scene in SCENES]
    correction = None
    if args.review_times:
        print("Post-review sensitivity: four track 4 times, remaining times and levels from plots")
        correction = review_times(SCENES[0], tracks[0], args.review_times)
    else:
        print("Original plot clock")
    results = [summary(s, pair, args.details, correction if s.number == 3 else None)
               for s, pair in zip(SCENES, tracks)]
    errors = list(map(fmean, zip(*(averages(rows) for rows, _ in results))))
    print("equal-scene MAE persist own shared cue opposite", fmt(errors))
    print("shared minus cue", fmt([errors[2] - errors[3]]))
    null = [fmean(pair) for pair in product(*(v for _, v in results))]
    print("rotations no worse including identity",
          sum(v <= errors[3] + 1e-12 for v in null), "/", len(null))
    if correction is None:
        sensitivity(pdf, tracks)


if __name__ == "__main__":
    main()
