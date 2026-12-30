"""Audit one previously selected boat and tag match without fitting to motion."""

from collections import Counter, defaultdict
import csv
import hashlib
import math
from pathlib import Path
import sys

import numpy as np

EXP = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(EXP / f) for f in ("five-dives", "matched-search-rhythm", "click-imprint")]
import match
import run as rhythm
import order
from score import SHIFTS, reversed_gaps, vector

TAG = "sw15_100b"
START = 22152
FILE = "D15_20150410_180526"


def boat_file(root):
    pulses = defaultdict(set)
    for _, r in match.rows(root / "S120/IPI_dataset.xlsx"):
        if (r.get("A") != "2015" or not r.get("B", "").startswith("1")
                or r.get("D", "").strip() != FILE):
            continue
        t = float(r.get("E", "nan"))
        if math.isfinite(t) and t >= 0:
            values = pulses[t]
            x = float(r.get("F", "nan"))
            if math.isfinite(x):
                values.add(x)
    return match.train(list(pulses), boat=True), pulses


def longest(boat, tag, mapped, ticks, hits):
    """Return retained indices. A skipped original mark always breaks the run."""
    i, j = np.where(np.abs(mapped[:, None] - ticks) <= 6)
    if len(i) != hits or len(np.unique(i)) != hits or len(np.unique(j)) != hits or not hits:
        raise ValueError("not a one-to-one match")
    contiguous = np.ones(hits - 1, dtype=bool)
    for (_, raw, index), ix in ((boat, i), (tag, j)):
        gap = np.diff(raw[ix])
        contiguous &= (np.diff(index[ix]) == 1) & (gap >= 0.25) & (gap <= 1.5)
    edges = np.r_[0, np.flatnonzero(~contiguous) + 1, hits]
    lengths = np.diff(edges)
    k = np.argmax(lengths)
    section = slice(edges[k], edges[k + 1])
    return i[section], j[section], lengths


def shared(boat, marks):
    with match.checked(EXP / "labels-use/dives.csv").open() as f:
        ends = [int(r["end_s"]) for r in csv.DictReader(f)
                if r["tag"] == TAG and int(r["start_s"]) == START]
    if len(ends) != 1 or ends[0] < START + 600:
        raise ValueError("check dive bounds")
    tag = match.train(marks[(marks >= START) & (marks < START + 600)])
    rel = boat[0] - boat[0][0]
    ticks = match.ticks(tag[0] - 1000 * START)
    fit = match.fit(rel, ticks)["main"]
    if len(rel) != 308 or fit != (307, -3, 53715):
        raise ValueError(("check file 43", len(rel), fit))
    hits, step, offset = fit
    mapped = match.ticks(rel, step) + offset
    i, j, lengths = longest(boat, tag, mapped, ticks, hits)
    if len(i) != 55:
        raise ValueError(("check original run", len(i)))
    print("all original run lengths >=48 in file order", lengths[lengths >= 48])
    a, b = tag[1][j], START + mapped[i] / 200
    print("retained ranks (boat, opening)", i[[0, -1]] + 1, j[[0, -1]] + 1)
    print("original ranks (boat, full list)", boat[2][i[[0, -1]]] + 1,
          np.searchsorted(marks, a[[0, -1]]) + 1)
    print("spans s (tag, boat mapped)", round(float(np.ptp(a)), 6), round(float(np.ptp(b)), 6))
    print("max error ms (grid, original tag)", 5 * abs(mapped[i] - ticks[j]).max(),
          round(float(1000 * abs(a - b).max()), 6))
    return a, b, boat[1][i]


def overlap(times, early, late):
    if len(early) != 189:
        raise ValueError("check calibration blocks")
    pairs = rhythm.match(np.asarray(late)) if min(len(early), len(late)) >= 20 else []
    partner = {}
    if len(pairs) >= 5:
        for i, j in pairs:
            partner[i], partner[j] = int(j + 1), int(i + 1)
    print("late pairs", len(pairs))
    for name, rows in (("early", early), ("late", late)):
        common = [(i + 1, int(np.isin(t, times).sum()), partner.get(i) if name == "late" else None)
                  for i, t in enumerate(rows) if t[-1] >= times[0] and t[0] <= times[-1]]
        print(name, "block, shared marks, partner", common,
              "full", sum(n == 48 for _, n, _ in common))


def checked_lines(path, digest):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(path.name)
    return data.decode().splitlines()


def coverage(a, b, rows):
    lo, hi = min(a[0], b[0]) - 17.4, max(a[-1], b[-1]) + 17.4
    covered = Counter()
    phases = Counter()
    for r in rows:
        if r["tag"] != TAG:
            continue
        x, y = int(r["start_s"]), int(r["end_s"])
        if r["tag_position"] == "ok":
            covered.update(range(x, y))
        phases[r["phase_b"]] += int(((x <= a) & (a < y)).sum())
    ok = 0 <= lo and hi < 33917 and all(covered[t] == 1 for t in range(int(lo), int(hi) + 1))
    return ok, +phases


def scores(diff, times):
    """Untrained trace score. Reverse and adjacent exchanges preserve both endpoints."""
    def trace(t):
        return np.square(vector(diff, t)).sum(axis=1)
    return np.r_[trace(times), trace(reversed_gaps(times))[0], trace(order.adjacent(times))[0]]


def passes(row):
    return bool(row[0] > max(row[1], row[2], row[5]))


def windows(raw, a, b, ok):
    assert SHIFTS == (0, -17, 17, -0.25, 0.25)
    print("sensor window schedule actual -17 +17 -0.25 +0.25 reversed adjacent")
    for sensor in ("A", "M"):
        diff = np.diff(raw[sensor].astype(float), 2, axis=0)
        both = []
        for start in range(8):
            pair = []
            for name, times in (("tag", a), ("boat", b)):
                row = scores(diff, times[start:start + 48])
                print(sensor, start + 1, name, *(f"{v:.12f}" for v in row))
                pair.append(passes(row))
            both.append(all(pair))
        print(sensor, "joint wins", sum(both), "windows", [i + 1 for i, win in enumerate(both) if win])
        if sensor == "A":
            print("Decision:", ("pass" if both[0] else "miss") if ok else "abstain")


def pulse_mode(values):
    x = np.array([next(iter(v)) for v in values if len(v) == 1])
    x = x[(x >= 2) & (x <= 6)]
    if not len(x):
        return 0, math.nan, 0.0
    # Same grid as T-2547, using only the shared marks and no spreadsheet dependency.
    grid = np.arange(2, 6.0025, 0.005)
    y = grid[np.exp(-0.5 * ((grid[:, None] - x) / 0.05) ** 2).sum(axis=1).argmax()]
    return len(x), y, np.mean(abs(x - y) <= 0.1)


def candidate(n, share, distances):
    if (n >= 20 and share >= 0.4 and distances[0][0] <= 0.05 + 1e-9
            and distances[1][0] >= 0.1 - 1e-9):
        return distances[0][1]
    return "abstain"


def pulse_check(values):
    n, peak, share = pulse_mode(values)
    print("phase intervals, mode ms, concentration", n, f"{peak:.3f}", f"{share:.6f}")
    refs = defaultdict(list)
    for line in checked_lines(EXP / "photo-names/output.txt",
                              "edee5098c567f9d4d506df1621d8e209a55917fe652222d803027cff1500a774"):
        if line.startswith("| J |"):
            _, who, day, _, value, *_ = line.strip("|").split(" | ")
            if day != "2015-04-10":
                refs[who].append(float(value))
    distances = sorted((abs(peak - np.median(v)), w) for w, v in refs.items())
    print("distance ms to other-day medians", [(w, round(float(d), 6)) for d, w in distances])
    return candidate(n, share, distances)


def main(root):
    clicks, bounds, pins = order.inputs(root / "S429C/clall.txt")
    if bounds[TAG] != (0, 33917) or bounds["sw15_100a"][1] != 20510:
        raise ValueError("check wear times")
    boat, pulses = boat_file(root)
    a, b, observed = shared(boat, clicks[TAG])
    print("IPI rule vs proposed wearer 5979", pulse_check([pulses[t] for t in observed]))
    # T-2858 camera estimates for the two tag origins, both in the 08:00 hour.
    since_removal = (54 * 60 + 27 + a[0]) - (8 * 60 + 36 + bounds["sw15_100a"][1])
    print("first tag mark minus 100a removal s", f"{since_removal:.3f}")
    raw, _, early, late = order.record(TAG, root / "S06", clicks, bounds, pins)
    overlap(a, early, late)
    labels = EXP / "behaviour-labels"
    rows = checked_lines(labels / "bouts.csv", (labels / "bouts.sha256").read_text().split()[0])
    ok, phases = coverage(a, b, csv.DictReader(rows))
    print("position ok", ok, "depth phases", dict(phases))
    windows(raw, a, b, ok)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
