"""T-408. From tagged first clicks to matched forecasts of one pitch cycle."""
import argparse
import csv
from bisect import bisect_left, bisect_right, insort
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from functools import cache
from hashlib import sha256
from math import acos, cos, log, log1p, pi, sin
from pathlib import Path
from runpy import run_path
from statistics import median

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
DEV = {"106a": 30655, "114b": 23390, "119b": 31620, "061b": 26830,
       "078a": 35600, "085a": 34260, "090b": 32485}  # release seconds
REPLAY = ("091a", "097a", "100b", "103a", "115b", "133a", "134a")
NS, TWO_MS = 10**9, 2_000_000
HZ = np.arange(15, 41) / 100


def checked(path):
    for manifest in ("inputs.sha256", "recipient-pace.sha256"):
        for line in (HERE.parent / manifest).read_text().splitlines():
            digest, name = line.split()
            if path.name == Path(name).name and sha256(path.read_bytes()).hexdigest() == digest:
                return path
    raise ValueError(f"Unknown input or wrong hash for {path.name}")


@dataclass
class Call:
    row: int
    rec: str
    role: int | None
    t: int
    marks: list
    short: bool
    ipi: Decimal | None


def read_calls(root, tags):
    days = {tag[:3] for tag in tags}
    data = defaultdict(list)
    with checked(root / "dswp-2014-2016-retagged-maor-2025.csv").open(
            encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r["Tag"][2:]
            if tag[:3] not in days:
                continue
            marks = [round(Decimal(r["TsTo"]) * NS)]
            n = int(r["nClicks"])
            for j in range(1, min(n, 41)):
                gap = round(Decimal(r[f"ICI{j}"] or 0) * NS)
                if gap <= 0:
                    break
                marks.append(marks[-1] + gap)
            ipis = [Decimal(r[f"IPI{j}"] or 0) for j in range(1, 41)]
            good = [v for v in ipis if 0 < v < 10]
            role = int(float(r["Focal"])) if r["Focal"] else None
            data[tag].append(Call(i, r["REC"], role, marks[0], marks, len(marks) < n,
                                  median(good) if len(good) >= 3 else None))
    return {k: sorted(v, key=lambda c: (c.t, c.row)) for k, v in data.items()}


def same_train(a, b):
    return (not a.short and not b.short and len(a.marks) == len(b.marks) >= 3
            and all(abs(x - y) < TWO_MS for x, y in zip(np.diff(a.marks), np.diff(b.marks))))


def audit_links(tag, data, details):
    """Retrospective checks only. One row of B can get at most one source credit."""
    links = defaultdict(list)
    for other, rows in data.items():
        if other == tag or other[:3] != tag[:3]:
            continue
        hits = sorted((a.t - b.t, b.row, a.row, a.role)
                      for b in data[tag] for a in rows if same_train(a, b))
        offsets = [h[0] for h in hits]
        best = max((offsets[i:bisect_right(offsets, t + 2 * NS)]
                    for i, t in enumerate(offsets)), key=len, default=[])
        print("offset", tag, other, len(rows), len(best), median(best) / NS if len(best) >= 5 else "-")
        if len(best) < 5:
            continue
        center = median(best)
        for shift in (-30, 0, 30):
            near = [h for h in hits if abs(h[0] - center - shift * NS) <= NS]
            left, right = Counter(h[1] for h in near), Counter(h[2] for h in near)
            for _, b, a, role in near:
                if role == 1:
                    unique = left[b] == right[a] == 1
                    links[b, shift].append(unique)
                    if details:
                        print("link", tag, b, other, a, shift, int(unique))
    return links


def detrend(y):
    u = np.arange(y.shape[-1]) - (y.shape[-1] - 1) / 2
    return y - y.mean(-1, keepdims=True) - (y @ u)[..., None] * u / (u @ u)


@cache
def waves(fs):
    # Removing a line from both sides fits the same wave as a joint regression.
    t = np.arange(1 - round(12 * fs), 1) / fs
    angle = 2 * pi * HZ[:, None] * t
    basis = detrend(np.stack((np.cos(angle), np.sin(angle)), axis=1))
    return basis, np.linalg.pinv(basis.transpose(0, 2, 1))


class Track:
    def __init__(self, pitch, depth, fs, starts):
        self.pitch, self.depth, self.fs, self.starts = pitch, depth, fs, starts
        self.tick = round(NS / fs)

    def history(self, t):
        k = (t - 1) // self.tick
        window = slice(k + 1 - round(12 * self.fs), k + 1)
        if t < 12 * NS or k >= len(self.pitch):
            return "coverage", None
        y, p = self.pitch[window], self.depth[window]
        if not np.isfinite(y + p).all():
            return "coverage", None
        z = detrend(y)
        basis, inverse = waves(self.fs)
        beta = inverse @ z
        sse = ((z - np.einsum("ij,ijk->ik", beta, basis))**2).sum(axis=1)
        j = np.argmin(sse)
        a, b = beta[j]
        amp = np.hypot(a, b)
        fit = 1 - sse[j] / (z @ z) if z @ z > 1e-20 else 0
        if amp < 1 or fit < .50:
            return "rhythm", None
        # Coefficients relative to t, including the fractional sample since k.
        angle = 2 * pi * HZ[j] * (t - k * self.tick) / NS
        x = (a * cos(angle) + b * sin(angle)) / amp
        yphase = (b * cos(angle) - a * sin(angle)) / amp
        speed = (p[-1] - self.depth[(t - 5 * NS - 1) // self.tick]) / 5
        i = bisect_left(self.starts, t)
        n = i - bisect_left(self.starts, t - 30 * NS)
        since = min(30, (t - self.starts[i - 1]) / NS) if i else 30
        return "eligible", np.array([x, yphase, HZ[j], log(amp), fit, y.mean(),
                                     p[-1], speed, log1p(n), since])

    def target(self, t, f):
        # Half-open bounds as integer ratios avoid losing a tick at exact ties.
        start, h = t + NS // 2, round(100 * f)
        i = -(-start // self.tick)
        j = -(-(start * h + 100 * NS) // (self.tick * h))
        y = self.pitch[i:j]
        if j > len(self.pitch) or not np.isfinite(y).all():
            return None
        u = (np.arange(i, j) * self.tick - t) / NS
        w = 2 * pi * f * u
        matrix = np.column_stack((np.ones(len(u)), u, np.cos(w), np.sin(w)))
        coef = np.linalg.lstsq(matrix, y, rcond=None)[0][-2:]
        return coef / max(1, np.linalg.norm(coef))


def distance(x, z):
    angle = acos(min(1, max(-1, x[:2] @ z[:2])))
    delta = abs(x - z)
    norm = [angle / (pi / 3), delta[2] / .05, delta[3] / log(3), delta[6] / 40,
            delta[7] / .75]
    if max(norm) > 1 + 1e-12:
        return None
    return sum(norm) + delta[4] + delta[5] / 20 + delta[8]


@dataclass
class Pair:
    tag: str
    row: int
    rec: str
    lag: float
    x: np.ndarray
    y: np.ndarray
    early: tuple | None
    flags: set


def spaced(times, t):
    return bisect_right(times, t - 8 * NS) == bisect_left(times, t + 8 * NS)


def analyze(root, tag, data, details):
    file, = (root / "S06").glob(f"sw??_{tag}prh*.mat")
    d = loadmat(checked(file), variable_names=["pitch", "p", "fs"], squeeze_me=True)
    fs = float(d["fs"])
    if fs != (12.5 if tag == "134a" else 10) or d["p"].shape != d["pitch"].shape:
        raise ValueError(tag)
    end = round(fs * (DEV[tag] - 30)) if tag in DEV else len(d["p"])
    rows = data[tag]
    starts = [c.t for c in rows]
    track = Track(np.degrees(d["pitch"][:end]), d["p"][:end], fs, starts)
    marks = sorted((t, c.row) for c in rows for t in c.marks)
    reserved = []

    def competing(lo, hi, row=None):
        left = bisect_left(marks, (lo,))
        right = bisect_right(marks, (hi, float("inf")))
        return any(r != row for _, r in marks[left:right])

    def match(t, x):
        best = None
        for n in range(40, 361):
            u = t - n * (NS // 2)
            if not spaced(reserved, u) or competing(u - TWO_MS, u):
                continue
            if bisect_left(starts, u - NS) != bisect_right(starts, u):
                continue
            _, z = track.history(u)
            if z is not None:
                dist = distance(x, z)
                if dist is not None and (best is None or dist < best[0]):
                    best = dist, u, z
        return best

    def observe(t, u, x, z):
        if x is None or z is None:
            return None
        a, b = track.target(t, x[2]), track.target(u, z[2])
        if a is None or b is None:
            return None
        return np.stack((x, z)), np.stack((a, b))

    def select(c):
        t = c.t
        if c.role != 0:
            return "focal" if c.role == 1 else "unknown"
        if competing(t - TWO_MS, t, c.row):
            return "conflict"
        if bisect_left(starts, t - NS) < bisect_left(starts, t):
            return "recent"
        status, x = track.history(t)
        if x is None:
            return status
        if not spaced(reserved, t):
            return "spacing"
        insort(reserved, t)
        best = match(t, x)
        if best is None:
            return "unmatched"
        _, u, z = best
        insort(reserved, u)
        seen = observe(t, u, x, z)
        if seen is None:
            return "missing"
        a, b = t - 8 * NS, u - 8 * NS
        early = observe(a, b, track.history(a)[1], track.history(b)[1])
        pairs.append(Pair(tag, c.row, c.rec, (t - u) / NS, *seen, early, set()))
        return "scored"

    pairs = []
    counts = Counter()
    for c in rows:
        status = select(c)
        counts[status] += 1
        if details and status != "scored":
            print("skip", tag, c.row, status)
    print("inventory", tag, "rows", len(rows), "marks", len(marks), "truncated",
          sum(c.short for c in rows), "rec", len({c.rec for c in rows}), "scored_rec",
          len({p.rec for p in pairs}), dict(counts))

    # From here down, future marks, pulse measures and other tags are for audit only.
    links = audit_links(tag, data, details)
    own = [c.ipi for c in rows if c.role == 1 and c.ipi is not None]
    by_row = {c.row: c for c in rows}
    conflicts = sum(c.role == 1 and bool(links[c.row, 0]) for c in rows)
    print("roles", tag, "focal_with_focal_link", conflicts)
    for pair in pairs:
        c = by_row[pair.row]
        f = pair.flags
        if c.short:
            f.add("short")
        if competing(c.t, c.t + NS // 2, c.row):
            f.add("competing")
        if any(a.role == 1 and abs(a.t - c.t) <= 5 * NS for a in rows):
            f.add("near_self")
        if any(a != c and abs(a.t - c.t) <= 2 * NS and same_train(a, c) for a in rows):
            f.add("copy")
        if not f:
            f.add("clean")
        if conflicts:
            f.add("disputed_date")
        if len(own) >= 10 and c.ipi is not None:
            f.add("pulse_known")
            if abs(c.ipi - median(own)) > Decimal(".10"):
                f.add("distinct")
        if links[c.row, 0] == [True]:
            f.add("linked")
        elif links[c.row, 0]:
            f.add("ambiguous")
        for shift in (-30, 30):
            if links[c.row, shift] == [True]:
                f.add(f"decoy{shift:+d}")
        for t, x, label in zip((c.t, c.t - round(pair.lag * NS)), pair.x, ("arrival", "control")):
            i = bisect_right(starts, t)
            if i < len(starts) and (starts[i] - t) / NS < .5 + 1 / x[2]:
                f.add("next_" + label)
    return pairs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--replay", action="store_true", help="test on later dates")
    parser.add_argument("--details", action="store_true", help="every decision and miss")
    args = parser.parse_args()
    tags = tuple(DEV) + (REPLAY if args.replay else ())
    table = read_calls(args.root, tags)
    pairs = [p for tag in tags for p in analyze(args.root, tag, table, args.details)]
    run_path(str(HERE / "score.py"))["report"](pairs, DEV, args.replay, args.details)
