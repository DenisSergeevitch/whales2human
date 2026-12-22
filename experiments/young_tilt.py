"""T-287. Do faster openings improve a paired pitch forecast? See young-tilt-plan.md."""
import argparse
import csv
import runpy
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from copy import copy
from dataclasses import dataclass
from hashlib import sha256
from itertools import accumulate, product
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
SEC = 10_000_000  # ticks per second
MS = SEC // 1000
# S-T18 Table 1. Left tag, right tag, field IDs. Only adults can be callers.
DEV = [("119a", "119b", 6052, 5759), ("078a", "078c", 5151, 6070),
       ("090a", "090b", 5560, 5151)]
LATER = [("091a", "091b", 5759, 5726), ("133a", "133b", 5987, 6255)]
YOUNG = {"078c", "133b"}
RELEASE = {"119a": 33470, "119b": 31620, "078a": 35600, "090b": 32485}
ORIGIN = {"133a": 74_463_355_000}  # ticks to subtract from S01, see #238


def inputs(root, tags, fetch):
    """Reuse the repository's two pinned tables and byte-range downloader."""
    jobs = []
    for row in (HERE / "lead-runs/inputs.tsv").read_text().splitlines():
        source, digest, _, url = row.split("\t")
        if source in ("S01", "S19A"):
            path = root / ("marks.csv" if source == "S01" else "roles.csv")
            jobs.append((path, digest, url, None))
    paths = {}
    for row in (HERE / "young-tilt-files.txt").read_text().splitlines():
        name, digest, size, start, end, url = row.split()
        tag = name[5:9]
        if tag in tags:
            if Path(name).name != name or not url.startswith(
                    "https://data.mendeley.com/public-files/datasets/msvscjgtfp/files/"):
                raise ValueError("Unexpected sensor manifest entry")
            paths[tag] = root / name
            jobs.append((paths[tag], digest, url, (size, start, end)))
    if fetch:
        if root.resolve().is_relative_to(HERE.parent):
            raise ValueError("Choose a directory outside the checkout")
        obtain = runpy.run_path(str(HERE / "lead-runs/fetch.py"))["obtain"]
        with ThreadPoolExecutor(2) as pool:
            list(pool.map(obtain, jobs))
    for path, digest, _, _ in jobs:
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Wrong input version: {path.name}")
    return paths


@dataclass(frozen=True)
class Call:
    line: int
    rec: str
    t: int
    gaps: tuple
    role: int
    focal: str
    who: int

    @property
    def tag(self):
        return self.rec[2:6]

    @property
    def marks(self):
        return tuple(accumulate(self.gaps, initial=self.t))

    @property
    def span(self):
        return sum(self.gaps[:2])


def read(path, day, original=False):
    calls = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, r in enumerate(csv.DictReader(stream), 2):
            tag = r["REC"][2:6]
            if tag[:3] != day:
                continue
            start = round(float(r["TsTo"]) * SEC) - (ORIGIN.get(tag, 0) if original else 0)
            gaps = []
            for k in range(1, int(r["nClicks"])):
                dt = round(float(r[f"ICI{k}"]) * SEC)
                if dt <= 0:
                    break
                gaps.append(dt)
            calls.append(Call(line, r["REC"], start, tuple(gaps), int(r["Whale"]),
                              r.get("Focal", ""), int(r.get("IDN", 0))))
    return calls


def close(a, b, tol, n=2):
    return min(len(a.gaps), len(b.gaps)) >= n and all(
        abs(x - y) <= tol for x, y in zip(a.gaps[:n], b.gaps[:n]))


def source_line(x, originals):
    same = [y for y in originals if y.rec == x.rec and abs(y.t - x.t) <= 1
            and close(x, y, 10)]
    if len(same) == 1 and same[0].role == x.role:
        return same[0].line


def disputed(a, originals):
    # Retrospective duplicate audit only. Do not put the ending in the forecast.
    return any(y.tag != a.tag and y.role == 1 and len(y.gaps) == len(a.gaps)
               and close(a, y, 2 * MS - 1, len(a.gaps)) for y in originals)


def collision(x, calls):
    return any(y.tag == x.tag and y.t <= x.t + x.span and y.line != x.line
               and any(abs(t - u) <= 2 * MS for t in x.marks[:3]
                       for u in y.marks if u <= x.t + x.span) for y in calls)


def links(calls, originals, pair):
    left, right, *ids = pair
    roster = dict(zip((left, right), ids))
    rows = [x for x in calls if x.tag in roster]
    valid = [x for x in rows if len(x.gaps) >= 2 and min(x.gaps[:2]) >= 15 * MS]
    print(left, right, "rows, marks, prefixes", len(rows),
          sum(len(x.marks) for x in rows), len(valid))
    candidates = [(x, y, (x.t - y.t + SEC // 2) // SEC)
                  for x in valid if x.tag == left for y in valid
                  if y.tag == right and close(x, y, MS)]
    bins = Counter(k for x, y, k in candidates)
    if not bins or max(bins.values()) < 5 or list(bins.values()).count(max(bins.values())) > 1:
        print("No unique anchor")
        return
    center, n = bins.most_common(1)[0]
    linked = [(x, y) for x, y, k in candidates if k == center]
    offsets = [(x.t - y.t) / SEC for x, y in linked]
    print("candidates, bin, pairs, offset range, +/-1..10 s links", len(candidates),
          center, n, min(offsets), max(offsets), sum(bins[center + i]
          for i in range(-10, 11) if i))
    degree = Counter(x for p in linked for x in p)
    counts = Counter()
    for x, y in sorted(linked, key=lambda p: p[0].t):
        a, b = (x, y) if x.role == 1 else (y, x)
        if max(degree[x], degree[y]) > 1:
            reason = "ambiguous"
        elif a.role != 1:
            reason = "neither"
        elif b.role == 1:
            reason = "both"
        elif a.tag in YOUNG:
            reason = "young caller"
        elif (a.focal != "1.0" or a.who != roster[a.tag] or b.who != 0
              or b.focal not in ("0.0", "")):
            reason = "ID or flag"
        elif not all(source_line(z, originals) for z in (a, b)):
            reason = "unconfirmed"
        elif disputed(a, originals) or disputed(a, calls):
            reason = "other credit"
        elif collision(a, calls) or collision(b, calls):
            reason = "collision"
        else:
            reason = "linked"
        if reason in {"collision", "linked"}:
            yield a, b, reason == "collision"
        counts[reason] += 1
    print("assignment", dict(counts))

LAGS = np.r_[0, 10:181:5] * SEC


class Tag:
    def __init__(self, path, tag, calls):
        data = loadmat(path, squeeze_me=True, variable_names=["fs", "p", "pitch"])
        self.rate = int(2 * data["fs"])
        if self.rate != (25 if tag == "133b" else 20):
            raise ValueError(tag)
        self.trace = np.column_stack((data["p"], np.degrees(data["pitch"])))
        if tag in RELEASE:
            self.trace = self.trace[:(RELEASE[tag] - 30) * self.rate // 2]
        self.starts = np.array(sorted(x.t for x in calls if x.tag == tag))

    def index(self, t):
        return t * self.rate // (2 * SEC)

    def median(self, t):
        # (t - 1 s, t], including either 12 or 13 samples on 133b
        return np.median(self.trace[self.index(t - SEC) + 1:self.index(t) + 1], axis=0)

    def states(self, t, shift):
        times = t - LAGS
        count = np.searchsorted(self.starts, times, side="right") - np.searchsorted(
            self.starts, times - 10 * SEC, side="right")
        now = np.array([self.median(k + shift) for k in times])
        prior = np.array([self.median(k + shift - 4 * SEC) for k in times])
        states = np.column_stack((now, now - prior, count)) / [10, 10, 4, 10, 5]
        return now[:, 1], states


@dataclass(frozen=True)
class Score:
    a: Call
    b: Call
    p: float
    now: float
    h: float
    target: float
    approaching: bool

    def error(self, w):
        return abs(self.target - (self.h + w * (self.p - self.h)))

    @property
    def weight(self):
        return .20 / (.40 + self.b.span / SEC)

    @property
    def saving(self):
        return self.error(.25) - self.error(self.weight)


def predict(a, b, sensors, da=0, db=0):
    # A stops at its own first mark. B stops at its local third mark.
    A, B = sensors[a.tag], sensors[b.tag]
    t = b.t + b.span
    ap, ax = A.states(a.t, da)
    bp, bx = B.states(t, db)
    both = np.column_stack((ax, bx))
    distance = np.sum((both[1:] - both[0]) ** 2, axis=1)
    near = np.argsort(distance, kind="stable")[:5] + 1
    changes = [B.median(t + db - LAGS[i] + 4 * SEC)[1] - bp[i] for i in near]
    h = bp[0] + np.median(changes)
    before, onset = (B.median(b.t + db - k * SEC)[1] for k in (4, 0))
    return ap[0], bp[0], h, abs(onset - ap[0]) < abs(before - ap[0])


def score(a, b, sensors, da=0, db=0):
    for z, t in ((a, a.t + da), (b, b.t + b.span + db)):
        tag = sensors[z.tag]
        lo, hi = tag.index(t - 190 * SEC), tag.index(t + 4 * SEC)
        if lo < 0 or hi >= len(tag.trace) or not np.isfinite(tag.trace[lo:hi + 1]).all():
            return None
    p, now, h, toward = predict(a, b, sensors, da, db)
    y = sensors[b.tag].median(b.t + b.span + db + 4 * SEC)[1]
    return Score(a, b, p, now, h, y, toward)


def errors(rows):
    return np.mean([[abs(r.now - r.target), r.error(0), r.error(.25),
                     r.error(r.weight), r.saving] for r in rows], axis=0)


def summarize(label, rows):
    if rows:
        print(label, len(rows), *(f"{v:.6f}" for v in errors(rows)),
              "wins/losses", sum(r.saving > 0 for r in rows),
              sum(r.saving < 0 for r in rows))
    else:
        print(label, 0)


def challenges(rows, left, sensors):
    # Rotate spans only within the same caller-recipient direction.
    losses = []
    for tag in sorted({r.a.tag for r in rows}):
        group = [r for r in rows if r.a.tag == tag]
        losses.append([sum(r.error(group[i - j].weight) for i, r in enumerate(group))
                       for j in range(len(group))])
    observed = sum(g[0] for g in losses)
    totals = [sum(parts) for parts in product(*losses)]
    print("rotations as good incl. identity", sum(v <= observed + 1e-9 for v in totals),
          "/", len(totals))
    # MAE is piecewise linear. Examine all breakpoints, including 0 and 1.
    weights = [0, 1] + [(r.target - r.h) / (r.p - r.h) for r in rows if r.p != r.h]
    best, w = min((np.mean([r.error(w) for r in rows]), w)
                  for w in weights if 0 <= w <= 1)
    # For a constant plateau the optimum is a weighted median of breakpoints
    # or a boundary. From fast to slow, allow only equal or smaller weights.
    grid = np.unique(np.clip(weights, 0, 1))
    cost = np.zeros_like(grid)
    for span in sorted({r.b.span for r in rows}):
        cost = np.minimum.accumulate(cost[::-1])[::-1]
        cost += sum(r.error(grid) for r in rows if r.b.span == span)
    print(f"hindsight constant {w:.6f}, MAE {best:.6f},"
          f" monotone MAE {cost.min() / len(rows):.6f}")
    summarize("not already approaching", [r for r in rows if not r.approaching])
    thin, last = [], {}
    blocks = []
    for r in rows:
        times = {z.tag: z.t + z.span for z in (r.a, r.b)}
        blocks.append(times[left] // (60 * SEC))
        if all(t >= last.get(tag, 0) + 4 * SEC for tag, t in times.items()):
            thin.append(r)
            last = times
    summarize("spaced", thin)
    print("minute blocks", dict(Counter(blocks)))
    if len(set(blocks)) > 1:
        drops = [errors([r for r, b in zip(rows, blocks) if b != block])[-1]
                 for block in set(blocks)]
        print(f"drop block {min(drops):.6f} .. {max(drops):.6f}")
    for da, db in product((-SEC // 2, 0, SEC // 2), repeat=2):
        if da or db:
            shifted = [score(r.a, r.b, sensors, da, db) for r in rows]
            summarize(f"shift A {da / SEC} B {db / SEC}", [r for r in shifted if r])


def bounds(rows, contested):
    """Keep clean calls, allow any subset of the disputed ones, holding histories fixed."""
    gains, limits = [], []
    for mask in product((0, 1), repeat=len(contested)):
        group = rows + [r for flag, r in zip(mask, contested) if flag]
        if group:
            gains.append(errors(group)[-1])
            limits.append(np.mean([abs((r.weight - .25) * (r.p - r.h)) for r in group]))
    if gains:
        print(f"{len(gains)} subsets: savings {min(gains):.6f} .. {max(gains):.6f},"
              f" all admitted {gains[-1]:.6f}, maximum possible {max(limits):.6f},"
              f" primary bound {limits[0]:.6f}")


def check_cutoff(r, sensors):
    """Predict again with no samples or marked starts after either cutoff."""
    past = {}
    for z, time in ((r.a, r.a.t), (r.b, r.b.t + r.b.span)):
        tag = sensors[z.tag]
        short = copy(tag)
        short.trace = tag.trace[:tag.index(time) + 1]
        short.starts = tag.starts[tag.starts <= time]
        past[z.tag] = short
    if predict(r.a, r.b, past) != (r.p, r.now, r.h, r.approaching):
        raise ValueError(f"Future data changed prediction {r.a.line}")


def run(root, pair, paths):
    left, right = pair[:2]
    calls = read(root / "roles.csv", left[:3])
    originals = read(root / "marks.csv", left[:3], original=True)
    sensors = {k: Tag(paths[k], k, calls) for k in (left, right)}
    linked = list(links(calls, originals, pair))
    rows, contested = [], []
    for a, b, shared in linked:
        r = score(a, b, sensors)
        if r is None:
            print("missing", a.line, b.line, "shared", shared)
        else:
            check_cutoff(r, sensors)
            (contested if shared else rows).append(r)
    print("no coverage", len(linked) - len(rows) - len(contested))
    print("S19A A B, S01 A B, tags, span, P, last, H, fixed, pace, outcome,"
          " signed pace error, saving, already approaching")
    for r in rows + contested:
        fixed = r.h + .25 * (r.p - r.h)
        pace = r.h + r.weight * (r.p - r.h)
        print("shared" if r in contested else "case", r.a.line, r.b.line,
              source_line(r.a, originals),
              source_line(r.b, originals), r.a.tag, r.b.tag,
              *(f"{v:.8f}" for v in (r.b.span / SEC, r.p, r.now, r.h, fixed, pace,
                                      r.target, pace - r.target, r.saving)),
              int(r.approaching))
    print("n | MAE last, history, fixed, pace | fixed minus pace (degrees)")
    summarize(left[:3], rows)
    bounds(rows, contested)
    if rows:
        challenges(rows, left, sensors)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--later", action="store_true", help="two spent dates only")
    parser.add_argument("--fetch", action="store_true", help="only get and check inputs")
    args = parser.parse_args()
    pairs = DEV + LATER if args.fetch else LATER if args.later else DEV
    files = inputs(args.root, {tag for p in pairs for tag in p[:2]}, args.fetch)
    if not args.fetch:
        for pair in pairs:
            run(args.root, pair, files)
