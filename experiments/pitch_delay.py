"""T-132. Test a delay in pitch after the first recorded click of another voice."""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from functools import lru_cache
from itertools import product
from math import atan2, cos, log2, pi, sin
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat


# One T-37 tag per day and the launch cutoffs (seconds, before 30 s buffer).
DAYS = {"106a": ("2014-04-16", 30655), "114b": ("2014-04-24", 23390),
        "119b": ("2014-04-29", 31620), "061b": ("2015-03-02", 26830),
        "078a": ("2015-03-19", 35600), "085a": ("2015-03-26", 34260),
        "090b": ("2015-03-31", 32485), "103a": ("2016-04-12", None)}
NS, TICK = 10**9, 10**8
LAGS = np.arange(-5, 6)  # 100 ms units
FREQ = np.arange(15, 41) / 100  # primary starts at index 5
PARTNERS = {"106a": ["106b"], "119b": ["119a"], "078a": ["078b", "078c"], "090b": ["090a"]}


def checked(root, name):
    manifest = Path(__file__).with_name("inputs.sha256")
    hashes = {Path(p).name: h for h, p in (line.split() for line in manifest.read_text().splitlines())}
    hashes["calls.csv"] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    hashes["sw16_103aprh10.mat"] = "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d"
    path = root/name
    if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[name]:
        raise ValueError(f"Unexpected release of {name}")
    return path


@dataclass
class Call:
    row: int
    rec: str
    focal: bool
    t: int
    marks: list
    ipi: Decimal | None
    short: bool


def read_calls(root, tags):
    data = defaultdict(list)
    with checked(root, "calls.csv").open(newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            tag = r["Tag"][2:]
            if tag not in tags:
                continue
            marks = [round(float(r["TsTo"])*NS)]
            n = int(float(r["nClicks"]))
            for j in range(1, min(n, 41)):
                gap = float(r[f"ICI{j}"] or 0)
                if not gap > 0:
                    break
                marks.append(marks[-1] + round(gap*NS))
            pulses = [Decimal(r[f"IPI{j}"] or 0) for j in range(1, 41)]
            valid = [v for v in pulses if 0 < v < 10]
            ipi = median(valid) if len(valid) >= 3 else None
            data[tag].append(Call(i, r["REC"], float(r["Focal"]) == 1, marks[0],
                                  marks, ipi, len(marks) < n))
    return data


def linked(rows, partners, details):
    """Audit the original local assignments after scoring. Never pool tag views."""
    matches = set()
    decoys = set()
    for tag, others in partners.items():
        pairs = []
        for b in rows:
            if b.short or len(b.marks) < 3:
                continue
            gaps = np.diff(b.marks)
            for a in others:
                if a.short or len(a.marks) != len(b.marks):
                    continue
                if max(abs(gaps - np.diff(a.marks))) < 2_000_000:
                    pairs.append((a.t-b.t, b.row, a.row, a.focal))
        pairs.sort()
        offsets = [p[0] for p in pairs]
        windows = [offsets[i:bisect_right(offsets, t+2*NS)] for i, t in enumerate(offsets)]
        best = max(windows, key=len, default=[])
        print("offset", tag, len(best), median(best)/NS if len(best) >= 5 else "-")
        if len(best) < 5:
            continue
        for shift, keep in [(0, matches), (30*NS, decoys)]:
            near = [p for p in pairs if abs(p[0]-median(best)-shift) <= NS]
            left = Counter(p[1] for p in near)
            right = Counter(p[2] for p in near)
            for _, b, a, focal in near:
                if focal and left[b] == right[a] == 1:
                    keep.add(b)
                    if details:
                        print("link", tag, shift//NS, b, a)
    return matches, decoys


def detrend(x):
    """Project out a line along the last axis."""
    t = np.arange(x.shape[-1]) - (x.shape[-1]-1)/2
    return x - x.mean(axis=-1, keepdims=True) - (x*t).sum(axis=-1, keepdims=True)*t/(t@t)


# Regress detrended histories on detrended sinusoids (same as including a line).
ANGLE = 2*pi*FREQ[:, None]*np.arange(-119, 1)/10
BASIS = detrend(np.stack([np.cos(ANGLE), np.sin(ANGLE)], axis=1))
INVERSE = np.linalg.pinv(BASIS.transpose(0, 2, 1))


@dataclass
class Cycle:
    k: int
    f: float
    phase: float
    amplitude: float
    fraction: float
    depth: float
    speed: float

    def distance(self, ref):
        d = abs(self.depth-ref.depth)
        freq = abs(self.f-ref.f)
        amp = abs(log2(self.amplitude/ref.amplitude))
        if d > 30 or freq > .05 + 1e-12 or amp > 1:
            return None
        angle = self.phase - ref.phase
        return (d/30 + freq/.05 + amp + abs(self.speed-ref.speed)
                + abs(self.fraction-ref.fraction) + abs(atan2(sin(angle), cos(angle)))/pi)

    def scores(self, pitch, shift=0):
        times = np.arange(5, 45)
        actual = detrend(pitch[self.k + times - shift])
        norm = np.linalg.norm(actual)
        if norm < 1e-12:
            return np.zeros(len(LAGS))
        angle = self.phase + 2*pi*self.f*(times - LAGS[:, None])/10
        templates = detrend(np.cos(angle))
        return (templates @ actual) / (norm * np.linalg.norm(templates, axis=1))


def cycle(k, pitch, depth, first=5):
    y = detrend(pitch[k-119:k+1])
    coeff = INVERSE @ y
    errors = ((y - np.einsum("ij,ijk->ik", coeff, BASIS))**2).sum(axis=1)
    j = first + np.argmin(errors[first:])
    a, b = coeff[j]
    fraction = 1 - errors[j]/(y@y) if y@y > 1e-20 else 0
    return Cycle(k, FREQ[j], atan2(-b, a), np.hypot(a, b), fraction,
                 depth[k], (depth[k] - depth[k-50])/5)


@dataclass
class Result:
    tag: str
    row: int
    scores: np.ndarray
    pre: np.ndarray
    mock: np.ndarray
    ref: np.ndarray | None
    isolated: bool
    distinct: bool
    frequency: float
    extended: np.ndarray
    extended_mock: np.ndarray
    slower: bool


def analyze(root, tag, series, details):
    day, release = DAYS[tag]
    path = checked(root, f"sw{day[2:4]}_{tag}prh10.mat")
    d = loadmat(path, variable_names=["p", "pitch", "fs"], squeeze_me=True)
    if d["fs"] != 10 or d["p"].shape != d["pitch"].shape:
        raise ValueError(tag)
    end = (release-30)*10 if release else len(d["p"])
    depth, pitch = d["p"][:end], np.degrees(d["pitch"][:end])

    @lru_cache(None)
    def screen(k):
        if k < 169 or k+44 >= len(depth) or not np.isfinite(
                pitch[k-169:k+45] + depth[k-169:k+45]).all():
            return "coverage", None
        fit = cycle(k, pitch, depth)
        if fit.fraction < .5 or fit.amplitude < 1:
            return "rhythm", None
        return "kept", fit

    starts = sorted(c.t for c in series)
    marks = sorted((t, c.row) for c in series for t in c.marks)

    def other(c, lo, hi):
        left = bisect_left(marks, (lo,))
        right = bisect_right(marks, (hi, float("inf")))
        return any(row != c.row for _, row in marks[left:right])

    used = set()

    def match(fit):
        options = []
        for k in range((fit.k-1200+49)//50*50, fit.k+1201, 50):
            if k in used or abs(k-fit.k) < 200:
                continue
            if bisect_left(starts, (k-50)*TICK) != bisect_right(starts, (k+50)*TICK):
                continue
            _, ref = screen(k)
            if ref:
                dist = fit.distance(ref)
                if dist is not None:
                    options.append((dist, abs(k-fit.k), k, ref))
        if options:
            ref = min(options)[-1]
            used.add(ref.k)
            return ref
        return None

    own = [c.ipi for c in series if c.focal and c.ipi is not None]
    count = Counter(rows=len(series), recs=len({c.rec for c in series}), marks=len(marks),
                    truncated=sum(c.short for c in series))
    ready = 0
    results = []
    recs = set()
    for c in sorted(series, key=lambda a: (a.t, a.row)):
        k = (c.t-1)//TICK
        if c.focal:
            reason = "focal"
        elif other(c, c.t-2_000_000, c.t):
            reason = "conflict"
        elif bisect_left(starts, c.t-NS) != bisect_left(starts, c.t):
            reason = "recent"
        else:
            reason, fit = screen(k)
            if fit and k < ready:
                reason = "spacing"
        count[reason] += 1
        if reason != "kept":
            if details:
                print("skip", tag, c.row, reason)
            continue
        ready = k+50
        recs.add(c.rec)
        ref = match(fit)
        isolated = (not other(c, c.t, c.t+NS//2)
                    and not any(a.focal and abs(a.t-c.t) <= 5*NS for a in series))
        distinct = (len(own) >= 10 and c.ipi is not None
                    and abs(c.ipi - median(own)) > Decimal(".10"))
        extended = cycle(k, pitch, depth, first=0)
        result = Result(tag, c.row, fit.scores(pitch), cycle(k-50, pitch, depth).scores(pitch),
                        fit.scores(pitch, 3), ref.scores(pitch) if ref else None,
                        isolated, distinct, fit.f, extended.scores(pitch),
                        extended.scores(pitch, 3), extended.f < .20)
        results.append(result)
        if details:
            print("event", tag, c.row, k, f"{fit.f:.2f}", ref.k if ref else "-",
                  int(isolated), int(distinct), *(f"{v:.10f}" for v in
                  [result.scores[5], result.scores[8], gain(result.scores),
                   gain(result.pre), gain(result.mock)]),
                  f"{gain(result.ref):.10f}" if ref else "-",
                  f"{extended.f:.2f}", f"{gain(result.extended):.10f}")
    print("inventory", day, tag, dict(count), "scored_recs", len(recs))
    return results


def gain(scores):
    return scores[8] - scores[5]


def summarize(results, matches, decoys):
    groups = defaultdict(list)
    for r in results:
        groups[r.tag].append(r)

    def evaluate(label, measure):
        values = {tag: [measure(r) for r in rows] for tag, rows in groups.items()}
        values = {t: [v for v in group if v is not None] for t, group in values.items()}
        means = [np.mean(v) for v in values.values() if v]
        print(label, sum(map(len, values.values())), len(means),
              f"{np.mean(means):+.9f}" if means else "-", "by day",
              *(f"{np.mean(v):+.6f}" if v else "-" for v in values.values()))

    def wins(rows):
        return sum(gain(r.scores) > 0 for r in rows)

    averages = []
    for tag, rows in groups.items():
        avg = np.mean([r.scores for r in rows], axis=0)
        averages.append(avg)
        print("day", tag, len(rows), wins(rows), sum(r.ref is not None for r in rows),
              f"{avg[5]:+.9f}", f"{avg[8]:+.9f}", f"{gain(avg):+.9f}")
    if not averages:
        print("no forecasts")
        return
    overall = np.mean(averages, axis=0)
    print("total", len(results), wins(results), f"{overall[5]:+.9f}",
          f"{overall[8]:+.9f}", f"{gain(overall):+.9f}")
    print("correlations -500 to +500 ms", *(f"{v:.6f}" for v in overall))
    gains = np.array([gain(x) for x in averages])
    if len(gains) > 1:
        flips = [gains @ signs for signs in product((-1, 1), repeat=len(gains))]
        print("sign flips", sum(v >= gains.sum()-1e-12 for v in flips), "/", len(flips))
        print("deleting each", *(f"{v:+.9f}" for v in (gains.sum()-gains)/(len(gains)-1)))
    evaluate("matched", lambda r: gain(r.scores) if r.ref is not None else None)
    evaluate("reference", lambda r: gain(r.ref) if r.ref is not None else None)
    evaluate("excess", lambda r: gain(r.scores)-gain(r.ref) if r.ref is not None else None)
    evaluate("before", lambda r: gain(r.pre))
    evaluate("advance", lambda r: r.scores[2]-r.scores[5])
    evaluate("shifted target", lambda r: gain(r.mock))
    evaluate("isolated", lambda r: gain(r.scores) if r.isolated else None)
    evaluate("distinct IPI", lambda r: gain(r.scores) if r.distinct else None)
    evaluate("IPI without 119b", lambda r: gain(r.scores) if r.distinct and r.tag != "119b" else None)
    evaluate("lower", lambda r: gain(r.scores) if r.frequency == .20 else None)
    evaluate("interior", lambda r: gain(r.scores) if .20 < r.frequency < .40 else None)
    evaluate("upper", lambda r: gain(r.scores) if r.frequency == .40 else None)
    evaluate("extended ordinary", lambda r: r.extended[5])
    evaluate("extended delay", lambda r: r.extended[8])
    evaluate("extended gain", lambda r: gain(r.extended))
    print("extended below .20", sum(r.slower for r in results),
          "wins", sum(gain(r.extended) > 0 for r in results))
    evaluate("extended shifted target", lambda r: gain(r.extended_mock))
    if matches is not None:
        evaluate("linked", lambda r: gain(r.scores) if r.row in matches else None)
        evaluate("linked IPI", lambda r: gain(r.scores) if r.row in matches and r.distinct else None)
        evaluate("linked extended", lambda r: gain(r.extended) if r.row in matches else None)
        evaluate("decoy", lambda r: gain(r.scores) if r.row in decoys else None)


def synthetic():
    """Uninterrupted rhythms and a known three-sample delay, no whale input."""
    k = 119
    t = np.arange(-k, 45)/10
    depth = np.zeros_like(t)
    for hz in (.18, .30):
        for lag in (0, 3):
            scores = []
            for phase in np.deg2rad(np.arange(360)):
                pitch = 3*np.cos(2*pi*hz*t + phase)
                fit = cycle(k, pitch, depth)
                if fit.fraction < .5 or fit.amplitude < 1:
                    continue
                broad = cycle(k, pitch, depth, first=0)
                scores.append([gain(m.scores(pitch, lag)) for m in (fit, broad)])
            print("synthetic Hz", hz, "lag ms", lag*100, "accepted", len(scores),
                  "primary/extended gains", *(f"{v:+.9f}" for v in np.mean(scores, axis=0)),
                  "wins", *np.sum(np.array(scores) > 0, axis=0))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path)
    parser.add_argument("--synthetic", action="store_true", help="Run without source data")
    parser.add_argument("--transfer", action="store_true", help="Only 12 April 2016")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    if args.synthetic:
        synthetic()
        return
    if args.directory is None:
        parser.error("supply the input directory or use --synthetic")
    tags = [t for t in DAYS if (t == "103a") == args.transfer]
    views = [] if args.transfer else [t for other in PARTNERS.values() for t in other]
    series = read_calls(args.directory, tags + views)
    results = []
    matches, decoys = set(), set()
    for tag in tags:
        results.extend(analyze(args.directory, tag, series[tag], args.details))
        if tag in PARTNERS:
            partners = {t: series[t] for t in PARTNERS[tag]}
            actual, shifted = linked(series[tag], partners, args.details)
            matches.update(actual)
            decoys.update(shifted)
    summarize(results, None if args.transfer else matches, decoys)
    if args.transfer:
        rec = {c.row: c.rec for c in series["103a"]}
        for name in sorted({rec[r.row] for r in results}):
            left = [r for r in results if rec[r.row] != name]
            for label, rows in (("all", left), ("IPI", [r for r in left if r.distinct])):
                if rows:
                    print("omit", name, label, len(rows),
                          f"{np.mean([gain(r.scores) for r in rows]):+.9f}")


if __name__ == "__main__":
    main()
