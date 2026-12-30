"""Exhaustive straight-ray branch audit of the pinned T-1469 windows."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
from math import copysign, dist, isfinite, sqrt
from pathlib import Path
from statistics import median
import subprocess

BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
TOP = Path(__file__).resolve().parents[2]
PREFIX = "experiments/s09-3of4-pace-"
DIGEST = {
    "rows": "134529f1f1df9711bf2cd8fa8b871118284511fdcd9ce45138f6bdfcdf9bd399",
    "clicks": "3e87f2f5e5309a4ba319fc3d878bd9c79dab26c3e2634011b8ef4179eba60119",
    "buoys": "e2c1b58334afd401fc720371ef51886ce9b990c8e4654dc770160618f015d457",
}
PANELS = [(1469.1, 600), (1450, 600), (1500, 600), (1469.1, 1000)]
KEYS = ("wave", "date", "file", "seg_start")


@dataclass
class Window:
    key: tuple
    time: float
    pair: tuple
    points: list
    delays: list

    @property
    def date(self):
        return self.key[1]

    @property
    def pair_key(self):
        return self.key, tuple(sorted(self.pair))


def table(name):
    rel = PREFIX + name + ".tsv"
    path = TOP / rel
    data = path.read_bytes() if path.is_file() else subprocess.check_output(
        ["git", "show", f"{BASE}:{rel}"], cwd=TOP
    )
    if sha256(data).hexdigest() != DIGEST[name]:
        raise ValueError(f"Input digest mismatch: {rel}")
    return csv.DictReader(data.decode("utf-8").splitlines(), delimiter="\t")


def key(row):
    return tuple(row[field] for field in KEYS) + (row["ref"],)


def order(ref):
    return ref + "ABCD".replace(ref, "")


def read_windows():
    tracks = defaultdict(list)
    for row in table("clicks"):
        if row["is_3of4"] != "0":
            continue
        delays = [float(row[f"tau_{b}_ms"]) for b in order(row["ref"])[1:]]
        tracks[key(row), row["tid"]].append((float(row["t_rel_s"]), delays))
    for track in tracks.values():
        track.sort(key=lambda item: item[0])
    positions = {}
    for row in table("buoys"):
        idx = key(row), float(row["t0_rel"])
        if idx in positions:
            raise ValueError(f"Duplicate buoy geometry: {idx}")
        positions[idx] = [
            tuple(float(row[f"{b}_{axis}"]) for axis in "xyz")
            for b in order(row["ref"])
        ]

    result = []
    for row in table("rows"):
        trf = float(row["dcausal_trf_s"])
        lb = float(row["dcausal_lbfgs_s"])
        flag = max(trf, lb) <= 4 and abs(trf - lb) <= .5
        if flag != bool(int(row["causal_verified"])):
            raise ValueError("Published flag mismatch")
        if not flag:
            continue
        g = key(row)
        t0 = float(row["t0_rel"])
        pair = row["tid_a"], row["tid_b"]
        medians = []
        for tid in pair:
            past = [td for t, td in tracks[g, tid] if t < t0][-7:]
            medians.append(tuple(median(axis) for axis in zip(*past, strict=True)))
        if any(len(td) != 3 or not all(map(isfinite, td)) for td in medians):
            raise ValueError(f"Missing complete history: {g}, {t0}, {pair}")
        if abs(dist(*medians) - float(row["sep_ms"])) > 0.0001:
            raise ValueError(f"Published separation mismatch: {g}, {t0}, {pair}")
        result.append(Window(g, t0, pair, positions[g, t0], medians))
    if len(result) != 140:
        raise ValueError("Published panel count mismatch")
    return result


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def solve_affine(p, d):
    mat = [
        [*row, (dot(row, row) - diff ** 2) / 2, -diff]
        for row, diff in zip(p, d, strict=True)
    ]
    for j in range(3):
        pivot = max(range(j, 3), key=lambda i: abs(mat[i][j]))
        mat[j], mat[pivot] = mat[pivot], mat[j]
        gain = mat[j][j]
        if abs(gain) < 1e-12:
            return None
        mat[j] = [x / gain for x in mat[j]]
        for i in range(3):
            if i != j:
                mat[i] = [x - mat[i][j] * y for x, y in zip(mat[i], mat[j], strict=True)]
    return tuple(row[3] for row in mat), tuple(row[4] for row in mat)


def polynomial_roots(a, b, c):
    if abs(a) <= 1e-12:
        if abs(b) <= 1e-12:
            return None if abs(c) <= 1e-12 else []
        return [-c / b]
    disc = b ** 2 - 4 * a * c
    if disc < -1e-12:
        return []
    q = -(b + copysign(sqrt(max(0., disc)), b)) / 2
    return [-b / (2 * a)] if q == 0 else [q / a, c / q]


def roots(points, delays, speed, depth):
    ref = points[0]
    scale = max(dist(ref, p) for p in points[1:])
    if scale == 0:
        return None
    p = [tuple((x-y)/scale for x, y in zip(row, ref, strict=True)) for row in points[1:]]
    d = [t * speed / (1000 * scale) for t in delays]
    affine = solve_affine(p, d)
    if affine is None:
        return None
    u, v = affine
    ranges = polynomial_roots(dot(v, v) - 1, 2 * dot(u, v), dot(u, u))
    if ranges is None:
        return None

    center = [sum(axis) / 4 for axis in zip(*points, strict=True)]
    valid = []
    for r in sorted(ranges):
        if r < 0 or any(r + di < 0 for di in d):
            continue
        x = tuple(ref[i] + scale * (u[i] + r * v[i]) for i in range(3))
        if any(abs(x[i] - center[i]) > 25000.000001 for i in (0, 1)):
            continue
        if not -depth - 1e-6 <= x[2] <= -1 + 1e-6:
            continue
        dt = [(dist(x, p_i) - dist(x, ref)) * 1000 / speed for p_i in points[1:]]
        if max(abs(a-b) for a, b in zip(dt, delays, strict=True)) > 1e-5:
            continue
        if all(dist(x, y) > 1e-5 for y in valid):
            valid.append(x)
    return valid


def measure(window, speed, depth):
    a, b = [roots(window.points, td, speed, depth) for td in window.delays]
    if a is None or b is None:
        return "singular", a, b, []
    if not a or not b:
        return "no exact pair", a, b, []
    ref = window.points[0]
    corr = [(dist(x, y) + dist(y, ref) - dist(x, ref)) / speed for x, y in product(a, b)]
    lo, hi = min(corr), max(corr)
    if hi < 4 - 1e-6:
        label = "all below"
    elif lo > 4 + 1e-6:
        label = "all above"
    elif lo < 4 - 1e-6 and hi > 4 + 1e-6:
        label = "straddles"
    else:
        label = "boundary"
    return label, a, b, corr


def report(windows):
    for speed, depth in PANELS:
        print(f"speed={speed:g} m/s max_depth={depth} m")
        labels = defaultdict(Counter)
        roots_by_count = Counter()
        pairs = defaultdict(set)
        for window in windows:
            label, a, b, corr = measure(window, speed, depth)
            labels[window.date][label] += 1
            for r in (a, b):
                roots_by_count["singular" if r is None else str(len(r))] += 1
            pairs[label].add(window.pair_key)
            if label in ("straddles", "all above", "boundary"):
                print(f"  {label}: {window.date} {window.key[2]} {window.time:g} s "
                      f"tracks {'/'.join(window.pair)}, [{min(corr):.9f}, {max(corr):.9f}] s")
        total = sum(labels.values(), Counter())
        print("  total:", dict(sorted(total.items())))
        print("  source-window root counts:", dict(sorted(roots_by_count.items())))
        overall_pairs = set().union(*pairs.values())
        print("  unique track pairs:", len(overall_pairs),
              "by label (can overlap):", {k: len(v) for k, v in sorted(pairs.items())})
        for date, counts in sorted(labels.items()):
            print(f"  {date}:", dict(sorted(counts.items())),
                  "omission:", dict(sorted((total - counts).items())))


if __name__ == "__main__":
    report(read_windows())
