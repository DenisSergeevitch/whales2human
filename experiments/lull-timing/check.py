"""Rebuild T-931 from raw inputs. Compare to saved --rows transcripts only at the end."""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from math import acos, cos, degrees, sin
from pathlib import Path

import numpy as np
from scipy.io import loadmat

DEV = "106a 114b 119a 061b 078a 085a 090a".split()
TEST = "097a 100b 103a 115b 133a 134a".split()
STOP = {"061b": 26800, "078a": 35570, "085a": 34230, "106a": 30625,
        "114b": 23360, "119a": 33440}
T = 10_000  # all TsTo have <=4 decimal places


def matrix(h, p, r):
    # Multiply yaw, negative pitch and roll matrices explicitly.
    z = [[cos(h), -sin(h), 0], [sin(h), cos(h), 0], [0, 0, 1]]
    y = [[cos(p), 0, -sin(p)], [0, 1, 0], [sin(p), 0, cos(p)]]
    x = [[1, 0, 0], [0, cos(r), -sin(r)], [0, sin(r), cos(r)]]
    return np.array(z) @ y @ x


def turn(a, b):
    return degrees(acos(max(-1, min(1, ((a*b).sum()-1)/2))))


def vote(a, b):
    return 1. if a < b else .5 if a == b else 0.


def orientation(data, tag, step):
    # Compare directional stability under the two pitch conventions (#453).
    end = STOP.get(tag)
    take = slice(0, None if end is None else end*step//2, step)
    hpr = np.column_stack([data[key][take] for key in ("head", "pitch", "roll")])
    lengths = []
    for k in ("Aw", "Mw"):
        v = data[k][take]
        use = (np.isfinite(hpr).all(axis=1) & np.isfinite(v).all(axis=1)
               & (np.linalg.norm(v, axis=1) > 0))
        unit = v[use] / np.linalg.norm(v[use], axis=1)[:, None]
        for multiplier in (1, -1):  # matrix(h,p,r) already uses Ry(-p).
            frames = np.array([matrix(h, multiplier*p, r) for h, p, r in hpr[use]])
            lengths.append(np.linalg.norm(np.einsum("ijk,ik->j", frames, unit)/len(unit)))
    print(tag, "Aw then Mw (planned, reversed)", *np.round(lengths, 6))


def rebuild(catalog, tag, path, offset=None):
    rows = sorted((int(T*Fraction(d["TsTo"])), i, d) for i, d in catalog
                  if d["REC"][2:6] == tag)
    times = [t for t, _, _ in rows]
    own = np.array([int(d["Whale"]) == 1 for _, _, d in rows])
    fields = ["p", "head", "pitch", "roll", "fs", "Aw", "Mw"]
    data = loadmat(path, squeeze_me=True, variable_names=fields)
    hz2 = round(2*data["fs"])
    if offset is None:
        orientation(data, tag, hz2)
    trace = np.stack([data[key] for key in ("head", "pitch", "roll", "p")])
    if tag in STOP:
        trace = trace[:, :STOP[tag]*hz2//2]

    def tick(t):
        return t*hz2 // (2*T)

    def opening(i):
        t, _, d = rows[i]
        if int(d["nClicks"]) < 3:
            return None
        a, b = Fraction(d["ICI1"]), Fraction(d["ICI2"])
        if min(a, b)*100 < 1 or 2*(a+b) > 1:
            return None
        if bisect_right(times, t+500)-bisect_left(times, t-500) != 1:
            return None
        return float(a), float(b)

    def turns(indices):
        m = [matrix(*trace[:3, j]) for j in indices]
        return [turn(a, b) for a, b in zip(m, m[1:])]

    # Walk clock ticks, with no conversion from a coda to an issue time.
    result, aligned = [], {}
    next_time = 0
    for g in range(8, times[-1]//T+4, 2):
        b = g*T + (offset or 0)
        if b < 9*T:
            continue
        a = b-25000
        left, right = bisect_left(times, a), bisect_right(times, b)
        other = np.flatnonzero(~own[left:right])
        if g < next_time or len(other) != 1:
            continue
        i = left + other[0]
        t, line, _ = rows[i]
        gaps = opening(i)
        if not gaps or t >= b-5000 or tick(b) >= trace.shape[1]:
            continue
        if not np.isfinite(trace[:, tick(b-9*T):tick(b)+1]).all():
            continue
        next_time = g+4
        if tick(b+3*T) >= trace.shape[1] or not np.isfinite(trace[:, tick(b):tick(b+3*T)+1]).all():
            continue
        angles = turns([tick(b+j*T) for j in range(-6, 4)])
        if tag == "103a" and offset is None:
            for shift in (-1, 0, 1):
                left_angle, _, right_angle = turns([tick(b+j*T)+shift for j in range(4)])
                print("offset in samples", line, shift, left_angle, right_angle)
        earlier = own[bisect_left(times, a-10*T):left]
        depth = trace[3, tick(b)]
        x = [depth, trace[1, tick(b)], depth-trace[3, tick(b-3*T)],
             depth-trace[3, tick(b-6*T)], *np.log1p(angles[:6]), *gaps,
             earlier.sum(), (~earlier).sum(), own[left:right].sum()]
        result.append((tag, line, b/T, 1 if t < b-15000 else -1, angles[6], angles[8], x))

    if offset is not None:
        return result, {}
    next_time = 5*T
    for i, (t, line, _) in enumerate(rows):
        if own[i] or t < next_time or not opening(i) or tick(t) >= trace.shape[1]:
            continue
        if not np.isfinite(trace[:, tick(t-5*T):tick(t)+1]).all():
            continue
        next_time = t+4*T
        if tick(t+5*T) >= trace.shape[1] or not np.isfinite(trace[:, tick(t):tick(t+5*T)+1]).all():
            continue
        vals = []
        for direction in (1, -1):
            x, y, z, u = turns([tick(t+direction*j*T) for j in range(1, 6)])
            vals.append((vote(y, u)+vote(z, x))/2)
        aligned[line] = vals
    return result, aligned


def calculate(train, test):
    counts = Counter(r[0] for r in train)
    weights = np.array([1/counts[r[0]] for r in train])
    x = np.array([r[-1] for r in train])
    target = np.array([vote(r[4], r[5]) for r in train])
    mu = np.average(x, axis=0, weights=weights)
    std = np.sqrt(np.average((x-mu)**2, axis=0, weights=weights))
    std[std < 1e-12] = np.inf
    design = np.column_stack((np.ones(len(x)), (x-mu)/std))
    scale = np.sqrt(weights/len(counts))
    penalty = np.sqrt(.05)*np.eye(design.shape[1])[1:]
    a = np.vstack([design*scale[:, None], penalty])
    b = np.r_[target*scale, np.zeros(len(penalty))]
    beta = np.linalg.lstsq(a, b, rcond=None)[0]
    rebuilt = {}
    for tag, line, g, sign, first, last, features in test:
        p = np.clip(np.r_[1, (features-mu)/std] @ beta, .1, .9)
        q = p + sign/20
        y = vote(first, last)
        rebuilt[line] = (tag, g, sign, first, last, y, p, q, (p-y)**2 - (q-y)**2)
    return rebuilt


def verify_bound(predicted, catalog):
    """Check the within-REC result using residuals from the independent fits."""
    rec = {i: mark["REC"] for i, mark in catalog}
    sample = [(*row, rec[i]) for i, row in predicted.items()]
    by_day, base, plus = [], [], []
    for tag in dict.fromkeys(r[0] for r in sample):
        day = [r for r in sample if r[0] == tag]
        residual = np.array([r[5]-r[6] for r in day])
        sign = np.array([r[2] for r in day])
        centered = residual.copy()
        for key in {r[-1] for r in day}:
            mask = np.array([r[-1] == key for r in day])
            centered[mask] -= residual[mask].mean()
        by_day.append(.1*np.mean(sign*centered))
        if min(sign) < max(sign):
            base.append(np.mean(residual**2))
            plus.append(np.mean((residual-.05*sign)**2))
    print("independent rotation excess", np.mean(by_day),
          "mixed-date losses", np.mean(base), np.mean(plus))


def verify_weakest(table, catalog, paths):
    """Rebuild the least favorable bound and count better shifts without binning."""
    with table.open(encoding="utf-8", newline="") as stream:
        row = min((r for r in csv.DictReader(stream) if r["panel"] == "later"),
                  key=lambda r: float(r["shift_bound"]))
    offset = Fraction(int(row["start_tick"]), 2)  # table units are half a TsTo tick
    daily = {t: rebuild(catalog, t, paths[t], offset)[0] for t in DEV+TEST}
    predicted = calculate([r for t in DEV for r in daily[t]], [r for t in TEST for r in daily[t]])
    rec = {i: d["REC"] for i, d in catalog}
    freq = Counter(r[0] for r in predicted.values())
    groups = defaultdict(list)
    for line, (tag, _, sign, _, _, y, p, q, _) in predicted.items():
        groups[rec[line]].append((sign/20, y-p, (y-q)**2, freq[tag]))
    blocks = []
    for block in groups.values():
        step, residual, loss, n = np.array(block).T
        if min(step) != max(step):
            blocks.append([np.sum((loss-(residual-np.roll(step, k))**2)/n)/len(freq)
                           for k in range(len(block))])
    # Split excerpts into two sets, enumerate the sums in each and count pairs by rank.
    halves = [np.zeros(1), np.zeros(1)]
    for block in sorted(blocks, key=len, reverse=True):
        j = int(len(halves[0]) > len(halves[1]))
        halves[j] = (halves[j][:, None]+block).ravel()
    left, right = sorted(halves, key=len)
    total = len(left)*len(right)
    misses = np.searchsorted(np.sort(right), 1e-12-np.sort(left)[::-1], side="right")
    better = total-int(misses.sum())
    gain = sum(r[8]/freq[r[0]] for r in predicted.values())/len(freq)
    if len(predicted) != int(row["n"]) or better/total < float(row["shift_bound"]):
        raise ValueError("Shift bound check failed")
    np.testing.assert_allclose(gain, float(row["gain"]), atol=1e-9, rtol=0)
    print("origin", float(offset/T), "calls", len(predicted), "better shifts", better, "/", total)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path)
    ap.add_argument("transcripts", type=Path, nargs="+", help="dev --rows, then optionally later --rows")
    ap.add_argument("--origins", type=Path, help="check the weakest later bound in origins.py --table")
    args = ap.parse_args()
    pins = {}
    for f in ("recipient-pace.sha256", "inputs.sha256"):
        for row in (Path(__file__).resolve().parents[1] / f).read_text().splitlines():
            digest, name = row.split()
            pins[Path(name).name] = digest

    def verified(path):
        if hashlib.sha256(path.read_bytes()).hexdigest() != pins[path.name]:
            raise ValueError(f"Check {path.name}")
        return path

    with verified(args.root / "retag.csv").open(encoding="utf-8-sig", newline="") as stream:
        catalog = list(enumerate(csv.DictReader(stream), 2))
    train, paths = [], {}
    for group, transcript in zip([DEV, TEST][:len(args.transcripts)], args.transcripts, strict=True):
        daily, centered = {}, {}
        for tag in group:
            path, = (args.root / "S06").glob(f"sw??_{tag}prh*.mat")
            paths[tag] = verified(path)
            daily[tag], extra = rebuild(catalog, tag, paths[tag])
            centered.update(extra)
            if group == DEV:
                train += daily[tag]
        predicted = {}
        for tag, rows in daily.items():
            predicted.update(calculate([r for r in train if r[0] != tag], rows))
        verify_bound(predicted, catalog)
        n_aligned = len(centered)
        for line in transcript.read_text(encoding="utf-8-sig").splitlines():
            fields = line.split()
            if fields[0].isdigit():
                tag, *values = predicted.pop(int(fields[0]))
                if fields[1] != tag:
                    raise ValueError(line)
                np.testing.assert_allclose(values, list(map(float, fields[2:10])), atol=1e-8, rtol=0)
            elif fields[0] == "aligned_row":
                np.testing.assert_equal(centered.pop(int(fields[1])), list(map(float, fields[3:5])))
        if predicted or centered:
            raise ValueError("Missing forecasts in transcript")
        print("verified", transcript.name, "primary", sum(map(len, daily.values())),
              "aligned", n_aligned)
    if args.origins:
        if len(args.transcripts) != 2:
            ap.error("--origins needs both transcripts")
        verify_weakest(args.origins, catalog, paths)


if __name__ == "__main__":
    main()
