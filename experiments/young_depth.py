"""T-238. Score changes in opening pace against the recipient's own trajectory."""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter
from dataclasses import dataclass
from itertools import accumulate, product
from math import prod
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
S = 10_000_000  # S01 seconds to seven decimals
MS = S // 1000
# S-T18 Table 1 and S19A. End limits in seconds, see plan.
TAGS = {
    "114b": ("JOCASTA", 23390 - 30), "119b": ("TBB", 31620 - 30),
    "061b": ("ATWOOD", 26830 - 30), "085a": ("FORK", 34260 - 30),
    "090a": ("PINCHY", 36540 - 30), "078c": ("TWEAK", 36180 - 30),
    "078a": ("FORK", 35600 - 30),  # alternate, never pooled with Tweak
    "133b": ("JONAH", 16400),
}
ADULTS = list(TAGS)[:5]
LABELS = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
CALF = "sw16_133bprh13.mat"


def checked(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Wrong input version for {path.name}")
    return path


def inputs(root):
    hashes = {name: h for h, name in (line.split() for line in
              (HERE / "inputs.sha256").read_text().splitlines())}
    for line in (HERE / "lead-runs/motion.tsv").read_text().splitlines():
        name, h, *_ = line.split("\t")
        hashes["S06/" + name] = h
    with checked(root / "labels.csv", LABELS).open(encoding="utf-8", newline="") as f:
        labels = list(csv.DictReader(f))
    # Audit all flags, independently of whether the row is scorable.
    audit = Counter((r["Focal"], int(r["Whale"]) == 1, r["IDN"] != "0") for r in labels)
    print("S19A (Focal, role 1, nonzero ID)", dict(audit))
    with checked(root / "dialogues.csv", hashes["S01/sperm-whale-dialogues.csv"]).open(
            encoding="utf-8", newline="") as f:
        calls = dict(enumerate(csv.DictReader(f), 2))
    return calls, labels, hashes


def ticks(s):
    return round(float(s) * S)


@dataclass(frozen=True)
class Opening:
    line: int
    rec: str
    role: int
    start: int
    end: int
    ipi: float
    high: float
    isolated: bool

    @property
    def plausible(self):
        return 2 < self.ipi <= self.high <= 5

    @property
    def span(self):
        return (self.end - self.start) / S


def openings(tag, calls, labels, counts):
    """Condition only on the marks through click three, sorted by third arrival."""
    rows = {i: r for i, r in calls.items() if r["REC"][2:6] == tag}
    marks, starts, triples = [], [[], []], {}
    for i, r in rows.items():
        t = ticks(r["TsTo"])
        starts[int(r["Whale"]) > 1].append(t)
        gaps = [ticks(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]
        marks.extend((u, i) for u in accumulate([t, *gaps]))
        if len(gaps) >= 2:
            triples[i] = t, gaps[0], gaps[1]
    marks.sort()
    for times in starts:
        times.sort()
    ref = [(tuple(ticks(r[k]) for k in ("TsTo", "ICI1", "ICI2")), r)
           for r in labels if r["Tag"] == "sw" + tag]
    if {r["Name"] for _, r in ref} != {TAGS[tag][0]}:
        raise ValueError("Check roster for " + tag)
    ok = []
    for i, r in rows.items():
        role = int(r["Whale"])
        if role == 1:
            counts["wearer"] += 1
            continue
        if i not in triples or min(triples[i][1:]) < 15 * MS or sum(triples[i][1:]) > 1.2 * S:
            counts["short/invalid"] += 1
            continue
        t, a, b = triples[i]
        end = t + a + b
        hits = [v for (u, c, d), v in ref if max(abs(t-u), abs(a-c), abs(b-d)) <= MS//10]
        if (len(hits) != 1 or int(hits[0]["Whale"]) <= 1 or hits[0]["IDN"] != "0"
                or hits[0]["Focal"] not in ("0.0", "")):
            counts["unconfirmed"] += 1
            continue
        other = [u for u, j in marks[bisect_left(marks, (t-2*MS,)):bisect_left(marks, (end+1,))]
                 if j != i]
        if any(abs(u-v) <= 2*MS for u in other for v in (t, t+a, end)):
            counts["crowded"] += 1
            continue
        if any(i != j and abs(u-t) <= S and u+c+d <= end
               and max(abs(a-c), abs(b-d)) <= 2*MS for j, (u, c, d) in triples.items()):
            counts["copy"] += 1
            continue
        ipi = [float(hits[0][f"IPI{k}"]) for k in (1, 2, 3)]
        ok.append(Opening(i, r["REC"], role, t, end, min(ipi), max(ipi), not other))
    print(tag, len(rows), "calls", len(marks), "clicks", len(ok), "clean")
    if tag == "133b":
        pulses = [float(r[f"IPI{k}"]) for _, r in ref for k in (1, 2, 3)]
        print(tag, "first-three IPIs", len(pulses), "at 65535", pulses.count(65535),
              "other values above 5 ms", [v for v in pulses if v > 5 and v != 65535])
        print(tag, sum(o.plausible for o in ok), "clean with all three IPIs in (2, 5] ms")
    return sorted(ok, key=lambda o: (o.end, o.line)), starts, len(rows)

class Motion:
    def __init__(self, root, tag, hashes, starts):
        year = 14 if tag.startswith("1") else 15
        name = CALF if tag == "133b" else f"sw{year}_{tag}prh10.mat"
        path = checked(root / "S06" / name, hashes["S06/" + name])
        data = loadmat(path, squeeze_me=True, variable_names=["p", "pitch", "fs"])
        self.rate = data["fs"]
        if self.rate != (12.5 if tag == "133b" else 10):
            raise ValueError("unexpected pressure rate")
        self.period = int(S / self.rate)
        self.p, self.pitch = data["p"], np.rad2deg(data["pitch"])
        self.starts = starts
        self.begin = (2430 if tag == "133b" else 10) * S
        self.stop = TAGS[tag][1] * S

    def covered(self, t):
        lo, hi = t - 193*S - S//2, t + 6*S + S//2
        if lo < self.begin or hi > self.stop or hi // self.period >= len(self.p):
            return False
        sl = slice(lo // self.period, hi // self.period + 1)
        return np.isfinite(self.p[sl]).all() and np.isfinite(self.pitch[sl]).all()

    def sample(self, t):
        sl = slice((t-S) // self.period + 1, t // self.period + 1)
        return max(0., float(np.median(self.p[sl]))), float(np.mean(self.pitch[sl]))

    def forecast(self, o, shift):
        t = o.end + shift
        depth, tilt = np.array([self.sample(t - k*6*S) for k in range(-1, 33)]).T
        # Element 0 is follow-up. Elements 1,2,3,... are now, -6 s, -12 s,...
        speed = (depth[1:-1] - depth[2:]) / 6
        activity = [[bisect_right(ts, u) - bisect_right(ts, u-12*S)
                     for u in range(o.end, o.end-181*S, -6*S)] for ts in self.starts]
        features = np.array([depth[1:32]/10, speed[:31]/.5, speed[1:]/.5,
                             tilt[1:32]/15, (tilt[1:32]-tilt[2:33])/15,
                             *[np.array(v)/3 for v in activity]])
        distances = ((features[:, 2:] - features[:, :1])**2).sum(axis=0)
        neighbors = np.argsort(distances, kind="stable")[:5] + 3
        change = np.median(depth[neighbors-1] - depth[neighbors])
        first, angle = self.sample(o.start + shift)
        prior, _ = self.sample(o.start + shift - 6*S)
        underway = (max((first-prior)/6, speed[0]) >= .2 or min(angle, tilt[1]) <= -5)
        return depth[0], max(0, depth[1]+change), max(0, 2*depth[1]-depth[2]), depth[1], underway


@dataclass
class Case:
    now: Opening
    previous: Opening
    result: tuple
    early: tuple
    late: tuple

    @property
    def block(self):
        return self.now.end // (300*S)


def select(root, tag, calls, labels, hashes, strict=False):
    counts = Counter()
    clean, starts, n = openings(tag, calls, labels, counts)
    sensor = Motion(root, tag, hashes, starts)
    if strict:
        counts["IPI"] = sum(not o.plausible for o in clean)
        clean = [o for o in clean if o.plausible]
    elif tag == "133b":
        # Screen out isolated transients. This is an audit, not the selection clock.
        intervals = np.flatnonzero(np.diff(np.r_[0, sensor.p > 50, 0])).reshape(-1, 2)
        for a, b in intervals:
            if b - a >= 5 * sensor.rate:
                print(tag, "over 50 m", a/sensor.rate, b/sensor.rate,
                      "peak", round(float(sensor.p[a:b].max()), 1))
    selected = []
    for i, o in enumerate(clean):
        previous = next((q for q in reversed(clean[:i]) if 0 < o.start-q.end <= 30*S), None)
        if previous is None:
            counts["no reference"] += 1
        elif not sensor.covered(o.end):
            counts["coverage"] += 1
        elif selected and o.end - selected[-1].now.end < 6*S:
            counts["spacing"] += 1
        else:
            selected.append(Case(o, previous, *(sensor.forecast(o, d) for d in (0, -S//2, S//2))))
    print(tag, "excluded", dict(counts), "scored", len(selected))
    if counts.total() + len(selected) != n:
        raise ValueError("incomplete accounting")
    if tag in ("078c", "133b") and not strict:
        # Negative control after selection. Change every future sensor sample
        # used by this decision and restore it before checking the next one.
        for case in selected:
            t = case.now.end
            sl = slice(t // sensor.period + 1, (t + 6*S) // sensor.period + 1)
            p, tilt = sensor.p[sl].copy(), sensor.pitch[sl].copy()
            sensor.p[sl], sensor.pitch[sl] = 9999., -1e5
            changed = sensor.forecast(case.now, 0)
            sensor.p[sl], sensor.pitch[sl] = p, tilt
            if changed[0] == case.result[0] or changed[1:] != case.result[1:]:
                raise ValueError(f"Future-sample check failed at line {case.now.line}")
        print(tag, "future-sample checks", len(selected))
    return selected

def update(h, previous, current, weight=.5):
    return np.maximum(0, h + weight * np.clip((previous-current) / .2, -1, 1))


def rotations(y, h, previous, current, blocks):
    """Rotate the current span only. Keep block membership, H and reference fixed."""
    groups = []
    for block in np.unique(blocks):
        j = blocks == block
        spans = current[j]
        groups.append([abs(y[j] - update(h[j], previous[j], np.roll(spans, k))).sum()
                       for k in range(len(spans))])
    observed = sum(group[0] for group in groups)
    if prod(map(len, groups)) <= 100_000:
        totals = np.array([sum(x) for x in product(*groups)])
    else:
        rng = np.random.default_rng(133)
        totals = np.append(observed, sum(rng.choice(g, 9999) for g in groups))
    return f"{sum(totals <= observed + 1e-10)}/{len(totals)}"


def oracle(y, h, previous, current):
    # Piecewise linear MAE changes slope at a hit or the surface.
    x = np.clip((previous-current) / .2, -1, 1)
    j = x != 0
    weights = np.clip(np.r_[0., 1., (y-h)[j]/x[j], -h[j]/x[j]], 0, 1)
    err = abs(y - update(h, previous, current, weights[:, None])).mean(axis=1)
    k = np.argmin(err)
    return f"{err[k]:.6f} at {weights[k]:.6f}"


def report(tag, cases, details):
    if not cases:
        return
    previous = np.array([c.previous.span for c in cases])
    current = np.array([c.now.span for c in cases])
    blocks = np.array([c.block for c in cases])
    y, h, trend, hold, underway = np.array([c.result for c in cases]).T
    cue = update(h, previous, current)
    gain = abs(y-h) - abs(y-cue)
    fixed = update(h, previous, .4)
    errors = [abs(y-p).mean() for p in (h, cue, trend, hold, fixed)]
    print(tag, "n faster slower blocks", len(y), sum(previous > current),
          sum(previous < current), len(set(blocks)), "better worse tie",
          sum(gain > 0), sum(gain < 0), sum(gain == 0))
    print(tag, "MAE history cue trend hold fixed", " ".join(f"{e:.6f}" for e in errors),
          f"saving {gain.mean():+.6f}", "oracle", oracle(y, h, previous, current),
          "rotation", rotations(y, h, previous, current, blocks))
    moved = update(trend, previous, current)
    # Rotate current - previous against a reference of zero to retain the whole cue.
    print(tag, f"trend + cue {abs(y-moved).mean():.6f}",
          "oracle", oracle(y, trend, previous, current),
          "whole rotation (H)", rotations(y, h, np.zeros_like(y), current-previous, blocks))
    for key, base in (("H", h), ("trend", trend)):
        sign = (previous-current) * (y-base)
        print(tag, key, "direction right wrong tie", sum(sign > 0), sum(sign < 0), sum(sign == 0))
    checks = {
        "same role and REC": [c.previous.role == c.now.role and c.previous.rec == c.now.rec
                              for c in cases],
        "isolated": [c.previous.isolated and c.now.isolated for c in cases],
        "not underway": underway == 0,
        "faster, not underway": (underway == 0) & (current < previous),
    }
    checks["isolated and same"] = np.logical_and(checks["same role and REC"], checks["isolated"])
    checks["faster"] = previous > current
    checks["slower"] = previous < current
    if tag.startswith("133b"):
        checks["invalid screen (>2 only)"] = [min(c.previous.ipi, c.now.ipi) > 2 for c in cases]
        checks["plausible IPI"] = [c.previous.plausible and c.now.plausible for c in cases]
        checks["before final excursion"] = [c.now.end < 15975*S for c in cases]
    for key, mask in checks.items():
        g = gain[mask]
        tg = (abs(y-trend) - abs(y-moved))[mask]
        print(tag, key, len(g), f"{g.mean():+.6f} trend saving {tg.mean():+.6f}" if len(g) else "NA")
    for name in ("early", "late"):
        yy, hh = np.array([getattr(c, name) for c in cases]).T[:2]
        gg = abs(yy-hh) - abs(yy-update(hh, previous, current))
        print(tag, name, f"{gg.mean():+.6f}")
    if len(set(blocks)) > 1:
        drop = [gain[blocks != b].mean() for b in np.unique(blocks)]
        print(tag, f"omit block {min(drop):+.6f} to {max(drop):+.6f}")
    if tag in ("078c", "133b", "133b-strict"):
        runs = np.cumsum(np.r_[True, np.diff([c.now.end for c in cases]) > 60*S])
        for run in np.unique(runs):
            keep = runs != run
            without = f"{gain[keep].mean():+.6f}" if keep.any() else "NA"
            print(tag, "run from line", cases[np.argmax(~keep)].now.line,
                  "n", sum(~keep), f"gain {gain[~keep].mean():+.6f}", "without", without)
    if details:
        print("case tag line previous block first3_ms prior_ms depth H cue trend fixed actual saving",
              "underway sameRECrole isolated minIPI_ms maxIPI_ms")
        for i, c in enumerate(cases):
            vals = [current[i]*1000, previous[i]*1000, hold[i], h[i], cue[i],
                    trend[i], fixed[i], y[i], gain[i]]
            print("case", tag, c.now.line, c.previous.line, c.block,
                  *(f"{v:.9f}" for v in vals), int(underway[i]),
                  int(checks["same role and REC"][i]), int(checks["isolated"][i]),
                  min(c.previous.ipi, c.now.ipi), max(c.previous.high, c.now.high))
    return np.array(errors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--calf", action="store_true", help="score only the spent May date")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    data = inputs(args.root)
    results = {}
    for tag in (["133b"] if args.calf else [*ADULTS, "078c", "078a"]):
        cases = select(args.root, tag, *data)
        results[tag] = report(tag, cases, args.details)
    if args.calf:
        cases = select(args.root, "133b", *data, strict=True)
        report("133b-strict", cases, args.details)
    else:
        adult = np.array([results[tag] for tag in ADULTS if results[tag] is not None])
        if len(adult) > 1:
            delta = adult[:, 0] - adult[:, 1]
            omit = (delta.sum()-delta) / (len(delta)-1)
            print("adult equal dates", *(f"{x:.6f}" for x in adult.mean(axis=0)),
                  f"saving {delta.mean():+.6f} omit date {min(omit):+.6f} to {max(omit):+.6f}")


if __name__ == "__main__":
    main()
