"""Predict the next marked search click. See plan.md for the frozen design."""

import argparse
import csv
import hashlib
import sys
from collections import Counter
from contextlib import redirect_stdout
from datetime import datetime
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from beat_pace import follow  # direction only, no Train filtering or phase()

DATES = ("2017-07-16", "2017-09-18", "2017-10-28")
S, MS = 100_000, 100  # ticks
DRAW = 999
MARKS_SHA256 = "27d0303b636fb5cd0ea0050d2b13ab5579d5d35877a9456e7d2f16a582b08fc5"


def minutes(folder, day, counts):
    file = folder / "S08K" / f"{day}.npy"
    hashes = dict(line.split()[::-1] for line in (ROOT / "beat-pace.sha256").read_text().splitlines())
    if hashlib.sha256(file.read_bytes()).hexdigest() != hashes[file.name]:
        raise ValueError(f"wrong digest: {file.name}")
    data = np.load(file, allow_pickle=False).astype(np.int64)
    if not np.all(np.diff(data[:, 0]) >= 0):
        raise ValueError("unsorted marks")
    counts["marks"] = len(data)
    starts = []
    for line in (ROOT / "beat-clicks.md5").read_text().splitlines():
        _, name, date = line.split()
        if date == day:
            # The detector uses filename times to whole seconds, including at joins.
            starts.append(datetime.strptime(Path(name).stem[5:20], "%Y%m%d_%H%M%S"))
    offsets = np.array([int((t - starts[0]).total_seconds()) for t in starts])
    bad = np.flatnonzero(np.diff(offsets) != 60)
    skip = set(bad) | set(bad + 1)
    counts["files"], counts["skip"] = len(starts), len(skip)
    for i, start in enumerate(offsets * S):
        if i not in skip:
            lo, hi = data[:, 0].searchsorted([start, start + 60 * S])
            counts["used_marks"] += int(hi - lo)
            yield starts[i].strftime("%H%M%S"), data[lo:hi] - [start, 0], lo


def scored_minutes(day):
    """All detections in the contributing files, before any track assignment."""
    text = Path(__file__).with_name("marks.txt").read_text(encoding="ascii")
    if hashlib.sha256(text.encode("ascii")).hexdigest() != MARKS_SHA256:
        raise ValueError("wrong digest: marks.txt")
    for block in text.split("> ")[1:]:
        stem, *rows = block.splitlines()
        _, date, minute, _ = stem.split("_")
        if date == day.replace("-", ""):
            table = np.loadtxt(rows, dtype=np.int64, ndmin=2)
            lo = int(table[0, 0]) - 1
            if not np.array_equal(table[:, 0], lo + 1 + np.arange(len(table))):
                raise ValueError(f"non-contiguous table rows: {stem}")
            yield minute, table[:, 1:], lo


def export_marks(folder):
    """Select files from the full run and keep every row, including rejected marks."""
    stems = {}
    for line in (ROOT / "beat-clicks.md5").read_text().splitlines():
        _, name, day = line.split()
        stem = Path(name).stem
        stems[day, stem.split("_")[2]] = stem
    for day in DATES:
        for minute, data, lo in minutes(folder, day, Counter()):
            if next(issue(data, lo, Counter()), None) is None:
                continue
            print(">", stems[day, minute])
            for row, (time, delay) in enumerate(data, lo + 1):
                print(row, time, delay)


class Track:
    def __init__(self, rows, data, lo):
        keep = rows[np.r_[True, np.diff(data[rows, 0]) > 30 * MS]]
        self.row = lo + keep + 1  # 1-based in that date's table
        self.t, self.d = data[keep].T
        n = self.t.searchsorted(30 * S)
        self.history = np.diff(self.t[:n])
        if n < 18:
            return
        self.direction = np.median(self.d[:n])
        gaps = np.diff(self.t)
        five = np.lib.stride_tricks.sliding_window_view(gaps, 5)
        m = np.median(five, axis=1)
        self.pace = np.r_[np.zeros(5), m]
        reg = (300 * MS <= m) & (m <= 1200 * MS) & (abs(five - m[:, None]).max(1) * 4 <= m)
        self.regular = np.r_[np.zeros(5, bool), reg]
        self.trend = (np.r_[0, gaps] - self.pace) / (20 * MS)


def possible_echo(a, b):
    # Compare every alignment of 12 pre-decision gaps.
    match = abs(a[:, None] - b) <= 1.5 * MS
    if match.sum() < 10:
        return False
    return any(np.convolve(match.diagonal(i), np.ones(12), "valid").max() >= 10
               for i in range(12 - len(a), len(b) - 11))


def eligible(a, b, ix):
    j = a.t.searchsorted(b.t[ix], side="right") - 1
    ix, j = ix[j >= 5], j[j >= 5]
    age = b.t[ix] - a.t[j]
    ok = (b.regular[ix] & a.regular[j] & (age >= 30 * MS)
          & (4 * age <= 5 * a.pace[j]) & (abs(b.d[ix] - a.d[j]) >= 5000))
    return ix[ok], j[ok]


def nominate(tracks, b, counts):
    ix = np.flatnonzero(b.t < 28 * S)
    best = None
    for a in tracks:  # ascending first row breaks ties
        if a is b:
            continue
        if abs(a.direction - b.direction) < 5000:
            counts["close_pairs"] += 1
            continue
        if possible_echo(a.history, b.history):
            counts["echo_pairs"] += 1
            continue
        i, j = eligible(a, b, ix)
        if len(i) < 12:
            counts["short_pairs"] += 1
            continue
        counts["qualified_pairs"] += 1
        if best is None or len(i) > len(best[1]):
            best = a, i, j
    return best


def fit(x, y, penalties):
    return np.linalg.solve(x.T @ x + np.diag(penalties), x.T @ y)


def circle(phase):
    return np.column_stack((np.cos(phase), np.sin(phase)))


def predict(a, b, train_i, train_j, test_i, test_j):
    n = len(train_i)
    i, j = np.r_[train_i, test_i], np.r_[train_j, test_j]
    x = np.column_stack((np.ones(len(i)), a.trend[j], b.trend[i]))
    z = circle(2 * np.pi * (b.t[i] - a.t[j]) / a.pace[j])
    clock = circle(2 * np.pi * (b.t[i] - a.t[0]) / np.median(a.history))
    # Training outcomes always close before second 30.
    y = np.clip((np.diff(b.t, append=60 * S)[train_i] - b.pace[train_i]) / MS, -50, 50)
    targets = np.column_stack((y, y + 10 * z[:n, 0]))
    base = x @ fit(x[:n], targets, [0, 10, 10])
    residuals = targets - base[:n]

    def correction(features):
        centred = features - features[:n].mean(0)
        coef = fit(centred[:n], residuals, [50, 50])
        return centred[n:] @ coef, coef[:, 0]

    move, beta = correction(z)
    rival, _ = correction(clock)
    # Rotated prediction = baseline + const + u*cos(angle) + v*sin(angle).
    u = z[n:] @ beta
    v = z[n:] @ [beta[1], -beta[0]]
    const = -z[:n].mean(0) @ beta
    return np.column_stack((base[n:], move, rival[:, 0], z[n:, 0], u, v, np.full(len(u), const)))


def issue(data, lo, counts):
    linked = follow(data[:, 0] / S, data[:, 1] / 1e4)
    tracks = [Track(r, data, lo) for r in sorted(linked, key=lambda r: r[0])]
    counts["tracks"] += len(tracks)
    counts["linked_marks"] += sum(map(len, linked))
    counts["retained_marks"] += sum(len(t.t) for t in tracks)
    tracks = [t for t in tracks if len(t.history) >= 17]
    counts["ready"] += len(tracks)
    for b in tracks:
        chosen = nominate(tracks, b, counts)
        if chosen is None:
            continue
        a, ti, tj = chosen
        counts["nominated"] += 1
        ix = np.flatnonzero((b.t >= 30 * S) & (b.t < 58 * S))
        counts["potential"] += len(ix)
        i, j = eligible(a, b, ix)
        if len(i):
            counts["tested_pairs"] += 1
            counts["fit_rows"] += len(ti)
            yield a, b, i, j, predict(a, b, ti, tj, i, j)


def prefix_check(data, lo, batches):
    """Truncate the input at each decision and repeat tracking, nomination and forecast."""
    def decisions(groups):
        return {(b.t[k], b.row[k], a.row[l]): p for a, b, i, j, pred in groups
                for k, l, p in zip(i, j, pred)}

    full = decisions(batches)
    for t in sorted({key[0] for key in full}):
        past = decisions(issue(data[data[:, 0] <= t], lo, Counter()))
        if past.keys() != {key for key in full if key[0] <= t}:
            raise ValueError("later marks changed eligibility")
        for key in past:
            if key[0] == t:
                np.testing.assert_allclose(full[key], past[key], rtol=0, atol=1e-9)
    return len(full)


def evaluate(folder, day, rng):
    counts = Counter()
    cases = []
    rotations = np.zeros(DRAW)
    source = scored_minutes(day) if folder is None else minutes(folder, day, counts)
    for minute, data, lo in source:
        batches = list(issue(data, lo, counts))
        if not batches:
            continue
        counts["prefix_checked"] += prefix_check(data, lo, batches)
        for a, b, i, j, pred in batches:
            base, plant_base, move, plant_move, rival, cos, u, v, const = pred.T
            gap = np.diff(b.t, append=61 * S)[i]
            err = (gap - b.pace[i]) / MS
            y = np.clip(err, -50, 50)
            planted = y + 10 * cos - plant_base
            angle = rng.uniform(0, 2 * np.pi, DRAW)
            rotated = const + np.outer(np.cos(angle), u) + np.outer(np.sin(angle), v)
            rotations += np.sum((y - base)**2 - (y - base - rotated)**2, axis=1)
            close = np.min(abs((b.t[i] + gap)[:, None] - a.t), axis=1) <= 15 * MS
            sep = np.minimum(abs(a.direction - b.direction), abs(b.d[i] - a.d[j]))
            counts["early"] += int(sum(err < -50))
            counts["late"] += int(sum(err > 50))
            counts["missing_1500"] += int(sum(gap > 1.5 * S))
            counts["near_A_in_band"] += int(sum(close & (abs(err) <= 50)))
            for k, r in enumerate(i):
                cases.append((day, minute, a.row[j[k]], b.row[r], b.t[r] / S,
                              (b.t[r] - a.t[j[k]]) / MS, sep[k] / 1e4, b.pace[r] / MS,
                              gap[k] / MS if gap[k] <= 1.5 * S else np.nan,
                              abs(err[k]) <= 50 and not close[k], y[k], base[k],
                              move[k], rival[k], planted[k], plant_move[k]))
    print(day, dict(counts))
    if not cases:
        raise ValueError(f"no support on {day}")
    rows = np.rec.fromrecords(cases, names=(
        "day,minute,A,B,t_s,age,sep,pace,next_ms,clean,y,baseline,move,clock,plant_err,plant_move"))
    return rows, rotations / len(rows)


def scores(d):
    e = d.y - d.baseline
    return np.array([np.mean(x**2) for x in
                     (e, e - d.move, e - d.clock, d.plant_err, d.plant_err - d.plant_move)])


def summary(groups, rotations):
    print("date minutes N wins losses base phase clock plant_base plant_phase (ms^2)")
    supported = True
    for d in groups:
        minutes_used = len(set(d.minute))
        supported &= minutes_used >= 10 and len(d) >= 100
        gain = (d.y - d.baseline)**2 - (d.y - d.baseline - d.move)**2
        print(d.day[0], minutes_used, len(d), sum(gain > 0), sum(gain < 0),
              *(f"{x:.10f}" for x in scores(d)))
    table = np.array([scores(d) for d in groups])
    base, phase, clock, plant, shifted = table.mean(0)
    gains = table[:, 0] - table[:, 1]
    print("equal-date", *(f"{x:.10f}" for x in table.mean(0)))
    print(f"gain {base-phase:.8f} clock {base-clock:.8f} plant {plant-shifted:.8f}")
    print("omit dates in order", *(f"{np.delete(gains, i).mean():.8f}" for i in range(3)))
    cross = np.mean([np.mean((d.y - d.baseline) * d.move) for d in groups])
    square = np.mean([np.mean(d.move**2) for d in groups])
    scale = max(cross, 0) / square if square else 0
    print(f"gain for scale s = {2*cross:.8f} s - {square:.8f} s^2, "
          f"best s {scale:.8f}, gain {scale*max(cross, 0):.8f}")
    null = np.mean(rotations, axis=0)
    p95 = np.percentile(null, 95)
    print(f"rotation mean {null.mean():.8f} p95 {p95:.8f} >= observed {sum(null >= base-phase)}/{DRAW}")
    sizes = Counter((r.day, r.minute) for d in groups for r in d)
    biggest = min(sizes, key=lambda k: (-sizes[k], k))
    print("largest", *biggest, sizes[biggest])
    survives = min(gains) > 0 and base - phase >= 1 and phase < clock and base - phase > p95
    for name, keep in [
        ("separation", lambda d: d.sep >= 1),
        ("age", lambda d: d.age >= 100),
        ("omit largest", lambda d: (d.day != biggest[0]) | (d.minute != biggest[1])),
        ("clean", lambda d: d.clean),
    ]:
        subsets = [d[keep(d)] for d in groups]
        g = [np.subtract(*scores(x)[:2]) if len(x) else np.nan for x in subsets]
        print(name, [len(x) for x in subsets], "gain", *(f"{v:.8f}" for v in g), f"mean {np.mean(g):.8f}")
        survives &= np.mean(g) > 0
    if not supported or plant - shifted < 1:
        print("inconclusive")
    else:
        print("candidate" if survives else "retire")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("folder", type=Path, nargs="?", help="directory containing S08K/")
    source.add_argument("--replay", action="store_true", help="use the 21 scored files in marks.txt")
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--cases", action="store_true", help="send CSV to stdout and summary to stderr")
    output.add_argument("--export-marks", action="store_true", help="write scored minutes from S08K to stdout")
    args = parser.parse_args()
    if args.export_marks:
        if args.replay:
            parser.error("--export-marks requires the full tables")
        export_marks(args.folder)
        return
    rng = np.random.default_rng(20261222)
    with redirect_stdout(sys.stderr if args.cases else sys.stdout):
        if args.replay:
            print("Scored minutes only. Use S08K for exclusions and displaced pairs.")
        groups, rotations = zip(*(evaluate(args.folder, day, rng) for day in DATES))
        summary(groups, rotations)
    if args.cases:
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(groups[0].dtype.names)
        for d in groups:
            writer.writerows(d)


if __name__ == "__main__":
    main()
