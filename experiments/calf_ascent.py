"""T-289. Forecast one calf's rise from the plots in Tønnesen et al. (2018)."""

import argparse
import itertools
from bisect import bisect_right
from dataclasses import dataclass
from functools import partial
from hashlib import sha256
from math import comb
from pathlib import Path
from statistics import mean, median

import pymupdf

PDF = "01387e071c0ba05f8888f8b0b9d69d581d850291fb56a184e8ef9ebfa49ea0cf"
# Fig. 3 in page points from top left. x at zero and 30 min in a–d,
# x at final labelled tick and its value (seconds) in e–h.
AXES = [
    (121.879, 203.905, 184.999, 100),
    (220.881, 298.354, 289.842, 1000),
    (319.884, 379.100, 405.253, 2000),
    (418.887, 493.807, 503.257, 600),
]
NAMES = ("I", "II", "III", "IV")


def points(path):
    """Flatten rare cubic segments between straight sections of a depth trace."""
    yield path["items"][0][1]
    for op, *nodes in path["items"]:
        if op == "c":
            for j in range(1, 101):
                u = j / 101
                w = [comb(3, k) * u**k * (1 - u) ** (3 - k) for k in range(4)]
                yield tuple(sum(a * b for a, b in zip(w, axis)) for axis in zip(*nodes))
        elif op != "l":
            raise ValueError(op)
        yield nodes[-1]


def interpolate(trace, t, past_only=False):
    if not trace[0][0] <= t <= trace[-1][0]:
        raise ValueError("outside profile")
    i = bisect_right(trace, (t, float("inf"))) - 1
    a, start = trace[i]
    if past_only or a == t:
        return start
    b, end = trace[i + 1]
    return start + (end - start) * (t - a) / (b - a)


@dataclass
class Dive:
    name: str
    profile: list
    start: float  # first coloured mark in seconds from beginning of dive
    blue: float  # first blue mark on same axis, retrospective
    tag: float  # corresponding red or blue start in Fig. 1c, seconds
    marks: list  # seconds from zoom origin, pulse interval in ms

    def warn(self, threshold=2.0, since=-1, small=False):
        for j in range(4, len(self.marks)):
            group = self.marks[j - 4 : j + 1]
            if group[0][0] < since:
                continue
            matched = all((p < threshold if small else p > threshold) for t, p in group)
            if group[-1][0] - group[0][0] <= 10 and matched:
                return j, group[-1][0]
        return None


def layers(paths, low, high, left, right):
    for p in paths:
        x, y, u, v = p["rect"]
        if left <= x and u <= right and low <= y and v <= high and p["type"] == "s":
            c = p["color"]
            if c == (1, 0, 0) or (0.29 < c[0] < 0.31 and c[2] > 0.9):
                yield (x, u, c[2] > 0.9)


def extract(pdf):
    if sha256(pdf.read_bytes()).hexdigest() != PDF:
        raise ValueError("expected the S-T18 article PDF")
    with pymupdf.open(pdf) as doc:
        a, b = doc[3].get_drawings(), doc[5].get_drawings()
    # Fig. 1c. The four coloured stretches are separated by more than 10 min.
    (tag_trace,) = [p for p in a if 194 < p["rect"].y0 < 255 and len(p["items"]) > 1000]
    overview = [
        ((x - 217.894) * 18000 / 254.833, (y - 200.497) * 800 / 48.415) for x, y in points(tag_trace)
    ]
    colours = sorted(layers(a, 200, 248, 217, 456))
    origins = [
        (x - 217.894) * 18000 / 254.833
        for i, (x, _, _) in enumerate(colours)
        if i == 0 or x - colours[i - 1][1] > 10
    ]
    if len(origins) != 4:
        raise ValueError("Fig. 1c colour groups")
    dives = []
    for name, tag, (zero, end, tick, seconds) in zip(NAMES, origins, AXES):
        scale = 1800 / (end - zero)
        (black,) = [
            p
            for p in b
            if zero - 0.1 < p["rect"].x0 < zero + 0.1
            and 382 < p["rect"].y0 < 384
            and len(p["items"]) > 300
        ]
        profile = [((x - zero) * scale, (y - 382.999) * 600 / 46.915) for x, y in points(black)]
        spans = list(layers(b, 382, 438, zero, zero + 87))
        start = (min(x for x, u, blue in spans) - zero) * scale
        first_blue = (min(x for x, u, blue in spans if blue) - zero) * scale
        length = (max(u for x, u, blue in spans) - zero) * scale - start
        marks = []
        for p in b:
            x, y, u, v = p["rect"]
            mid = (x + u) / 2
            if (
                zero - 0.1 < mid < zero + 87
                and 467 < (y + v) / 2 < 524
                and p["fill"] == (0, 0, 0)
                and len(p["items"]) == 4
            ):
                t = (mid - zero) * seconds / (tick - zero)
                marks.append((t, round(4 - ((y + v) / 2 - 467.586) * 3 / 47.585, 3)))
        marks.sort(key=lambda m: m[0])  # stable, preserving paint order on ties
        dive = Dive(name, profile, start, first_blue, tag, marks)
        alarm = dive.warn()
        if alarm is None:
            raise ValueError(f"expected a qualifying run on the pinned input for {name}")
        j, dt = alarm
        print(
            f"{name}: {len(marks)} IPIs, {sum(p > 2 for t, p in marks)} high,"
            f" {sum(abs(p - 2) <= 0.010001 for t, p in marks)} near 2,"
            f" mark {j + 1}, span {dt - marks[j - 4][0]:.2f} s,"
            f" zoom end discrepancy {length - marks[-1][0]:+.2f} s,"
            f" start {start:.2f}, blue {first_blue:.2f}, tag {tag:.2f}"
        )
        source_check(b, zero, tick, seconds, dive, j)
        dives.append(dive)
    return dives, overview, a


def forecast(depth, t, past=None):
    before = past or depth
    now = before(t)
    last = 4 * (before(t - 15) - now)
    history = (last + before(t - 60) - now) / 2
    prior = before(t - 30) - now
    return prior, depth(t) - depth(t + 60), history, history + 15, last


def show(label, rows):
    print(f"\n{label}   seconds  prior30  rise60  history  update  last15  errH  errU   gain (m)")
    errors, gains, clean = [], [], []
    for name, t, (prior, y, h, u, last) in rows:
        eh, eu = abs(y - h), abs(y - u)
        errors.append((eh, eu, abs(y), abs(y - last)))
        gains.append(eh - eu)
        if prior < 10:
            clean.append((eh - eu, y >= 30))
        values = t, prior, y, h, u, last, eh, eu, eh - eu
        print(f"{name:>4}", " ".join(f"{x:8.2f}" for x in values))
    print(
        "MAE history/update/hold/last15",
        *(f"{mean(e):.3f}" for e in zip(*errors)),
        f"gain {mean(gains):+.3f}, improved {sum(g > 0 for g in gains)}/{len(rows)},"
        f" rises {sum(r[2][1] >= 30 for r in rows)},"
        f" fresh {sum(hit for g, hit in clean)}/{len(clean)}",
    )
    if clean:
        print(f"gain excluding prior rises {mean(g for g, hit in clean):+.3f}")
    if len(gains) > 1:
        print("omit in order", *(f"{(sum(gains) - g) / (len(gains) - 1):+.3f}" for g in gains))


def source_check(paths, zero, tick, seconds, dive, index):
    """Cross-check x positions using the other two rows of Fig. 3."""
    when = [zero + t * (tick - zero) / seconds for t, _ in dive.marks[index - 4 : index + 1]]
    for label, y0, slope, base in [
        ("angle", 557.145, -50 / 14.61, 0),
        ("level", 618.686, -50 / 28.021, 150),
    ]:
        dots = []
        for p in paths:
            x, y, u, v = p["rect"]
            if p["type"] == "f" and len(p["items"]) == 4 and abs((y + v) / 2 - y0) < 29:
                dots.append(((x + u) / 2, base + ((y + v) / 2 - y0) * slope))
        matches = [[value for pos, value in dots if abs(pos - x) <= 0.003] for x in when]
        if any(len(m) != 1 for m in matches):
            raise ValueError("ambiguous marker alignment")
        values = [m[0] for m in matches]
        print(f"  {label} range {min(values):.1f} to {max(values):.1f}")


def bound(rows):
    residuals = [y - h for name, t, (prev, y, h, u, last) in rows]
    errors = [abs(y - 15) for name, t, (prev, y, h, u, last) in rows]
    shift = max(0, median(residuals))
    print(
        f"hold + 15 MAE {mean(errors):.3f}, hindsight history + {shift:.3f}"
        f" MAE {mean(abs(x - shift) for x in residuals):.3f}"
    )


def sweep(at_shift, hz=1):
    grid = [at_shift(s / hz) for s in range(-15 * hz, 15 * hz + 1)]

    def gain(row):
        _, _t, (_, y, h, u, _) = row
        return abs(y - h) - abs(y - u)

    free = list(zip(*grid))
    common = [mean(map(gain, rows)) for rows in grid]
    print(
        f"gain across common shifts {min(common):+.2f} to {max(common):+.2f},"
        f" nonpositive {sum(g <= 0 for g in common)}/{len(grid)}"
    )
    gaps = []
    for rows in grid:
        best = max(0, median(y - h for _, _, (_, y, h, _, _) in rows))
        gaps.append(mean(abs(y - h - best) - abs(y) for _, _, (_, y, h, _, _) in rows))
    print(
        f"best fixed update minus hold MAE across shifts {min(gaps):+.3f} to {max(gaps):+.3f},"
        f" no better {sum(g >= 0 for g in gaps)}/{len(grid)}"
    )
    print(
        "independent shifts, gain range",
        *(f"{mean(fn(map(gain, cases)) for cases in free):+.2f}" for fn in (min, max)),
    )
    print("maximum rise per dive", *(f"{max(r[2][1] for r in cases):.2f}" for cases in free))


def sensors(directory, dives, overview):
    import numpy as np
    from scipy.io import loadmat

    def read(tag, digest):
        path = directory / f"sw16_115{tag}prh10.mat"
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("unexpected S06 input " + path.name)
        m = loadmat(path, variable_names=["p", "fs", "pitch"], squeeze_me=True)
        if m["fs"] != 10:
            raise ValueError("unexpected sample rate")
        return m["p"], np.degrees(m["pitch"])

    p, pitch = read("a", "e4defb825a88139d08d59353bf1c89cfd71f46edb02bfdf8225e3b7d9767514d")
    other, _ = read("b", "e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274")
    sec = np.arange(1, int(overview[-1][0]) + 1)
    depth = np.interp(sec, *zip(*overview))
    start = np.flatnonzero(depth > 50)[0]
    train = slice(start, start + 600)
    grid = np.arange(-180, 181)

    def align(raw):
        # Choose lag solely on the first descent. Permit a constant depth bias.
        error = raw[10 * (sec[train] + grid[:, None])] - depth[train]
        mad = np.median(abs(error - np.median(error, axis=1)[:, None]), axis=1)
        lag = int(grid[mad.argmin()])
        print("lag", lag, "s, first descent MAD", round(float(min(mad)), 3))
        for delta in (0, lag):
            ok = (sec + delta > 1) & (10 * (sec + delta) < len(raw))
            sensor = raw[10 * (sec[ok] + delta)]
            print(
                f"  offset {delta}, seconds {sum(ok)},"
                f" corr {np.corrcoef(sensor, depth[ok])[0, 1]:.5f},"
                f" MAE {np.mean(abs(sensor - depth[ok])):.2f}"
            )
        return lag

    def episodes(raw, hz=10):
        ids = np.flatnonzero(raw > 50)
        return [
            g for g in np.split(ids, np.flatnonzero(np.diff(ids) > 120 * hz) + 1) if len(g) > 10 * hz
        ]

    print("\nFig. 1c vs S06. Count >50 m episodes with >10 s of samples, joining breaks up to 120 s.")
    print("overview maxima", *(round(float(max(depth[g])), 1) for g in episodes(depth, hz=1)))
    for tag, raw in (("115b", other), ("115a", p)):
        print(tag, "maxima", *(round(float(max(raw[g])), 1) for g in episodes(raw)))
        offset = align(raw)
        if tag == "115a":
            lag = offset

    def rows(delta):
        out = []
        for d in dives:
            t = d.tag + d.warn()[1] + delta
            i = int(t * 10)
            if i < 600 or i + 600 >= len(p):
                raise ValueError("missing follow-up")
            out.append((d.name, i / 10, forecast(lambda dt, i=i: p[i + dt * 10], 0)))
        return out

    for delta in dict.fromkeys([0, lag, lag - 120, lag - 15, lag + 15]):
        show(f"Tag {delta:+d}", rows(delta))
    bound(rows(lag))
    sweep(lambda s: rows(lag + s))
    sweep(lambda s: rows(lag + s), hz=10)
    for name, t, _ in rows(lag):
        i = round(t * 10)
        (g,) = [g for g in episodes(p) if g[0] <= i <= g[-1]]
        peak = g[-1] - 6000 + np.argmax(p[g[-1] - 6000 : g[-1] + 1])
        last = g[p[g] >= 100][-1]
        direction = np.corrcoef(pitch[g[:-10]], p[g[:-10]] - p[g[:-10] + 10])[0, 1]
        print(f"{name} pitch vs one-second rise r {direction:+.2f}")
        print(
            f"{name} mean pitch last 15s {np.mean(pitch[i - 149 : i + 1]):+.1f} deg,"
            f" seconds to late maximum {(peak - i) / 10:.1f}, to 100m {(last - i) / 10:.1f}"
        )


def jonah(directory, profile, t):
    from scipy.io import loadmat

    mat = directory / "sw16_133bprh13.mat"
    if (
        sha256(mat.read_bytes()).hexdigest()
        != "83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3"
    ):
        raise ValueError("unexpected 133b file")
    data = loadmat(mat, variable_names=["p", "fs"], squeeze_me=True)
    if data["fs"] != 12.5:
        raise ValueError("unexpected 133b sample rate")
    p = data["p"]

    def depth(s):
        return p[int((2342.5 + s) * 12.5)]  # PR #238, clock origin measured in file seconds

    err = [abs(depth(s) - interpolate(profile, s)) for s in range(1, int(profile[-1][0]))]
    print(f"J median depth discrepancy {median(err):.2f} m")
    for shift in (0, -15, 15, -120):
        show(f"133b {shift:+d}", [("J1", t + shift, forecast(depth, t + shift))])


def labelled(paths, directory):
    """Separate, retrospective check. First deep blue stroke per excursion in Fig. 1."""
    for name, left, top, scale in [
        ("J", 217.895, 61.794, 400 / 53.794),
        ("R", 217.894, 131.482, 400 / 53.794),
        ("A", 217.894, 200.497, 800 / 48.415),
    ]:
        (line,) = [p for p in paths if abs(p["rect"].y0 - top) < 2 and len(p["items"]) > 1000]
        profile = [((x - left) * 18000 / 254.833, (y - top) * scale) for x, y in points(line)]
        depth = partial(interpolate, profile)
        down = [b for (a, y), (b, z) in itertools.pairwise(profile) if y <= 50 < z]
        starts = sorted(
            (x - left) * 18000 / 254.833
            for x, u, blue in layers(paths, top - 3, top + 54, 217, 544)
            if blue
        )
        chosen = {}
        for t in starts:
            if depth(t) > 50:
                chosen.setdefault(bisect_right(down, t), t)
        print(
            f"\nFig. 1 {name}, excursions {len(down)}, blue strokes {len(starts)},"
            f" shallow {sum(depth(t) <= 50 for t in starts)}, selected {len(chosen)}"
        )
        if directory and name == "J":
            jonah(directory, profile, chosen[1])
        for shift in (0, -120, -15, 15):
            rows = []
            for event, onset in chosen.items():
                t = onset + shift
                if profile[0][0] + 60 <= t <= profile[-1][0] - 60:
                    rows.append((name + str(event), t, forecast(depth, t)))
                else:
                    print("incomplete", name, event, t)
            if rows:
                show(f"Fig. 1 {name} {shift:+d}", rows)


def run(pdf, directory):
    dives, overview, paths = extract(pdf)

    def plotted(delta=0, cutoff=2, vertices=False, blue=None):
        rows = []
        for d in dives:
            if blue == "onset":
                t = d.blue
            else:
                _j, offset = d.warn(cutoff, d.blue - d.start if blue else -1)
                t = d.start + offset + delta
            read = partial(interpolate, d.profile)
            past = partial(read, past_only=True) if vertices else None
            rows.append((d.name, t, forecast(read, t, past)))
        return rows

    primary = plotted()
    show("Primary", primary)
    bound(primary)
    for label, settings in [
        ("Earlier", {"delta": -120}),
        ("-15s", {"delta": -15}),
        ("+15s", {"delta": 15}),
        ("Past vertices", {"vertices": True}),
        ("Low", {"cutoff": 1.99}),
        ("High", {"cutoff": 2.01}),
        ("Blue onset", {"blue": "onset"}),
        ("Blue run", {"blue": "run"}),
    ]:
        show(label, plotted(**settings))
    sweep(plotted)
    for label, threshold, small in [("Any", 0, False), ("Small", 2, True)]:
        rows = []
        for d in dives:
            alarm = d.warn(threshold, small=small)
            if alarm is None:
                print(label, d.name, "no run")
                continue
            t = d.start + alarm[1]
            rows.append((d.name, t, forecast(partial(interpolate, d.profile), t)))
        show(label, rows)
    labelled(paths, directory)
    if directory:
        sensors(directory, dives, overview)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--tags", type=Path, help="directory containing S06 day 115 and 133 files")
    args = parser.parse_args()
    run(args.pdf, args.tags)
