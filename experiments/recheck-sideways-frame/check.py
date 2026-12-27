"""Independent sample, geometry, boundary and neighbor check for the frame audit."""

import argparse
from bisect import bisect_left, bisect_right
from dataclasses import replace
from functools import lru_cache
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import CLOCKS, Paired, S, analyze, corrected, original, read_inputs, reconstruct, fit  # noqa: E402

import numpy as np

TICK = S // 10
JUMP = 1123 * S // 100


def first(tag, begin, end):
    if tag.name == "091a":
        if begin <= 6432 * S + JUMP and end >= 6432 * S:
            return None
        if begin > 6432 * S + JUMP:
            begin -= JUMP
            end -= JUMP
    if tag.on <= begin and tag.off >= end:
        return (begin + TICK - 1) // TICK
    return None


def cross(a, b):
    ax, ay, az = a
    bx, by, bz = b
    return (ay*bz-az*by, az*bx-ax*bz, ax*by-ay*bx)


def direction(v):
    length = math.hypot(*v)
    return tuple(x / length for x in v) if length > 1e-9 else None


def motion(samples):
    if samples.shape != (200, 7) or not np.isfinite(samples).all():
        return None
    headings, pitches, depths = [], [], []
    for start in (0, 50, 100, 150):
        z = np.sum(samples[start:start + 50], axis=0) / 50
        up = direction(z[1:4])
        if up is None:
            return None
        b = z[4:7]
        projection = math.fsum(x*y for x, y in zip(up, b))
        forward = direction(tuple(x-projection*y for x, y in zip(b, up)))
        if forward is None:
            return None
        headings.append(math.atan2(cross(forward, up)[0], forward[0]))
        pitches.append(math.asin(max(-1, min(1, up[0]))))
        depths.append(z[0])
    total = math.fsum(abs(math.remainder(a-b, math.tau))*math.cos((c+d)/2)
                      for a, b, c, d in zip(headings[1:], headings, pitches[1:], pitches))
    return math.log(.1 + math.degrees(total)/15), math.fsum(depths)/4, math.degrees(math.fsum(pitches)/4)


def apply(old, raw, acceleration, magnetism, stays):
    samples = raw.samples.copy()
    for lo, hi, matrix in stays:
        for output, matrix_row in enumerate(matrix):
            for vectors, column in ((acceleration, 1), (magnetism, 4)):
                x, y, z = vectors[lo:hi].T
                a, b, c = matrix_row
                samples[lo:hi, column + output] = a*x + b*y + c*z
    return old.Tag(raw.name, raw.marks, samples, raw.on, raw.off)


def segment(tag, start, stop, bounds):
    data = tag.marks[bisect_left(tag.marks, start):bisect_left(tag.marks, stop)]
    if len(data) < 12 or data[-1] - data[0] < 15*S:
        return None
    gaps = sorted(int(b-a) for a, b in zip(data, data[1:]))
    if gaps[0] < bounds[0] or gaps[-1] > bounds[1]:
        return None
    middle = len(gaps)//2
    median = gaps[middle] if len(gaps) % 2 else (gaps[middle-1] + gaps[middle])/2
    return math.log(median/S)


def cue_history(tag, stop):
    before = segment(tag, stop-40*S, stop-20*S, (S//4, 3*S//2))
    after = segment(tag, stop-20*S, stop, (S//4, 3*S//2))
    if before is not None and after is not None:
        return before, after
    return None


def copy_veto(a, b, u, t):
    donor = a.marks[bisect_left(a.marks, u-40*S):bisect_left(a.marks, u)]
    other = b.marks[bisect_left(b.marks, t-58*S):bisect_left(b.marks, t)]
    differences = []
    for value in donor:
        value = int(value) - u - 10*S + t
        matching = other[bisect_left(other, value-8*S):bisect_right(other, value+8*S)]
        differences.extend(value-int(x) for x in matching)
    differences.sort()
    required = max(4, (min(len(donor), len(other)) + 4)//5)
    return any(right-left <= 4_000_000 for left, right in zip(differences, differences[required-1:]))


def separate(old, data, whole, offset):
    frames = {}
    for name, (tag, _, _, stays) in data.items():
        ids = np.zeros(len(tag.samples), dtype=int)
        for region, (lo, hi, _) in enumerate(stays, 1):
            ids[lo:hi] = region
        frames[name] = ids

    @lru_cache(maxsize=None)
    def band(name, start, version):
        tag = whole[name] if version else data[name][0]
        i = first(tag, start, start+20*S)
        if i is None:
            return None
        return motion(tag.samples[i:i+200])

    def histories(name, stop, version):
        before = band(name, stop-40*S, version)
        after = band(name, stop-20*S, version)
        if before is not None and after is not None and min(before[1], after[1]) >= 200:
            return before[0], after[0], after[1]/100, (after[1]-before[1])/20, after[2]/30
        return None

    raw, paired, missing = [], [], []
    for left, right, second, _ in old.PAIRS:
        for receiver, sender, delta in ((left, right, -second), (right, left, second)):
            a, b = data[sender][0], data[receiver][0]
            end = b.off+30*S+(JUMP if receiver == "091a" else 0)
            for t in range(60*S, end+1, 60*S):
                u = t+delta*(S//100)-(10+offset)*S
                x, other = histories(receiver, t, 0), histories(sender, u, 0)
                if x is None or other is None:
                    continue
                own = cue_history(b, t)
                if own is None:
                    continue
                y = band(receiver, t, 0)
                if y is None:
                    continue
                donor = cue_history(a, u)
                cue = None
                if donor is not None and first(b, t-58*S, t) is not None and not copy_veto(a, b, u, t):
                    cue = donor[0]-donor[1]
                scaled = tuple(v/.2 for v in own)
                row = old.Row(receiver, t//S, x+scaled+other, cue, y[0])
                raw.append(row)
                fx, fa, fy = histories(receiver, t, 1), histories(sender, u, 1), band(receiver, t, 1)
                if fx is None or fa is None or fy is None:
                    missing.append((receiver, t//S))
                    continue
                regions, applies = [], False
                for tag, stop, n in ((a, u, 2), (b, t, 3)):
                    blocks = []
                    for j in range(n):
                        left_edge = stop+(j-2)*20*S
                        i = first(tag, left_edge, left_edge+20*S)
                        blocks.append(frames[tag.name][i:i+200])
                    regions.extend(bool(np.any(block[1:] != block[:-1])) for block in blocks)
                    regions.extend(bool(last[-1] != current[0]) for last, current in zip(blocks, blocks[1:]))
                    applies |= any(block.any() for block in blocks)
                paired.append(Paired(row, old.Row(receiver, t//S, fx+scaled+fa, cue, fy[0]),
                                     tuple(regions), applies))
    return raw, paired, missing


def nearest(old, records, history, target):
    feats = [getattr(r, history).x for r in records]
    outcomes = [getattr(r, target).y for r in records]
    rotated = [0.0] * len(records)
    for tag in {r.raw.b for r in records}:
        indices = [j for j, r in enumerate(records) if r.raw.b == tag and r.raw.cue is not None]
        n = len(indices)
        for p, j in enumerate(indices):
            rotated[j] = records[indices[(p - n//2) % n]].raw.cue
    output = []
    for i, (record, x) in enumerate(zip(records, feats)):
        distances = []
        for j, (item, z) in enumerate(zip(records, feats)):
            if item.group == record.group:
                continue
            squares = [(a - b)**2 for a, b in zip(x, z)]
            distances.append((sum(squares[:7]), sum(squares), j))
        own = sorted((d, j) for d, _, j in distances)[:40]
        both = sorted((d, j) for _, d, j in distances)[:40]
        before = math.fsum(outcomes[j] for _, j in own)/len(own)
        context = math.fsum(outcomes[j] for _, j in both)/len(both)
        cue = record.raw.cue or 0
        output.append((before, context, context+.2*cue, context+.2*rotated[i], context-.2*cue))
    predictions = np.array(output)
    return predictions, (predictions-np.asarray(outcomes)[:, None])**2


def synthetic(old):
    def zturn(a):
        c, s = math.cos(a), math.sin(a)
        return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])

    def blocks(angles, turns):
        result = []
        for a, turn in zip(angles, turns):
            axes = turn @ zturn(a)
            result.extend([[300, *axes[:, 2], *axes[:, 0]]] * 50)
        return np.array(result)

    def expected(values, speed):
        tag = old.Tag("sample", np.array([]), values, 0, 20*S)
        y = math.log(.1 + speed)
        np.testing.assert_allclose([old.motion(tag, 0)[0], motion(values)[0]], [y, y], atol=1e-12, rtol=0)

    delta = math.pi/6
    angles = [delta*i for i in range(4)]
    eye = np.eye(3)
    q = np.array([[.5, 0, math.sqrt(.75)], [0, 1, 0], [-math.sqrt(.75), 0, .5]])
    forward = np.array([[1, 0, 0], [0, .5, -math.sqrt(.75)], [0, math.sqrt(.75), .5]])
    expected(blocks(angles, [eye]*4), 6)
    expected(blocks(angles, [q]*4), 3)
    expected(blocks(angles, [forward]*4), 6)
    expected(blocks([a+.3 for a in angles], [eye]*4), 6)
    expected(blocks([0]*4, [eye, eye, zturn(delta), zturn(delta)]), 2)
    for rotation in (eye, q, forward):
        attitudes = [rotation @ zturn(a) for a in angles]
        cosines = [(np.trace(a @ b.T)-1)/2 for a, b in zip(attitudes, attitudes[1:])]
        np.testing.assert_allclose(cosines, [math.cos(delta)]*3, atol=1e-12, rtol=0)


def cutoff(old, data, rows):
    d = {name: (other, delta) for a, b, diff, _ in old.PAIRS
         for name, other, delta in ((a, b, -diff), (b, a, diff))}
    tested = set()
    for r in rows:
        if r.raw.b in tested or r.raw.cue is None:
            continue
        other, delta = d[r.raw.b]
        t = r.raw.t*S
        u = t+delta*(S//100)-10*S
        a, b = (data[other][0], data[r.raw.b][0])
        mutated = []
        for tag, when in ((a, u), (b, t)):
            i = first(tag, when, when)
            after = tag.samples.copy()
            after[i:] = 0
            marks = np.concatenate([tag.marks[tag.marks < when], [when, when+TICK]])
            mutated.append(replace(tag, marks=marks, samples=after))
        original_x, original_cue = old.inputs(a, b, u, t)
        new_x, new_cue = old.inputs(mutated[0], mutated[1], u, t)
        assert original_cue == new_cue, (r.key, original_cue, new_cue)
        np.testing.assert_allclose(original_x, new_x, atol=1e-12, rtol=0,
                                   err_msg=f"Cutoff change: {r.key}")
        tested.add(r.raw.b)
    return len(tested)


def verify(old, data):
    synthetic(old)
    whole = {name: corrected(old, *entry) for name, entry in data.items()}
    second = {name: apply(old, *entry) for name, entry in data.items()}
    for key in whole:
        np.testing.assert_allclose(whole[key].samples, second[key].samples, atol=1e-12, rtol=0)
    cutoff_count = cutoff(old, data, reconstruct(old, data, whole, 0)[1])
    report_1, cases_1, coverage_1 = analyze(old, data, whole, reconstruct, fit)
    report_2, cases_2, coverage_2 = analyze(old, data, second, separate, nearest)
    per_clock = {}
    for clock in CLOCKS:
        raw1, _, _ = reconstruct(old, data, whole, clock)
        raw2, _, _ = separate(old, data, second, clock)
        assert [(r.b, r.t) for r in raw1] == [(r.b, r.t) for r in raw2]
        per_clock[clock] = len(raw1)
        for k in ("original", "shared", "missing"):
            assert coverage_1[clock][k] == coverage_2[clock][k]
        assert coverage_1[clock]["days"].keys() == coverage_2[clock]["days"].keys()
        for day, info in coverage_1[clock]["days"].items():
            for k, v in info.items():
                other = coverage_2[clock]["days"][day][k]
                if isinstance(v, float):
                    np.testing.assert_allclose(v, other, atol=1e-8, rtol=0)
                else:
                    assert v == other
    assert cases_1.keys() == cases_2.keys() and report_1.keys() == report_2.keys()
    for mode, rows in cases_1.items():
        match = cases_2[mode]
        assert rows.keys() == match.keys()
        for key, (p, errors, raw_y, whole_y, cue, regions) in rows.items():
            q, other_errors, other_raw, other_whole, other_cue, other_regions = match[key]
            assert regions == other_regions and (cue is None) == (other_cue is None)
            np.testing.assert_allclose(p + errors + [raw_y, whole_y, cue or 0],
                                       q + other_errors + [other_raw, other_whole, other_cue or 0],
                                       atol=1e-8, rtol=0, err_msg=f"{mode} {key}")
    for label, stats in report_1.items():
        assert stats.keys() == report_2[label].keys()
        for subset, (count, losses) in stats.items():
            other_count, other_losses = report_2[label][subset]
            assert count == other_count
            np.testing.assert_allclose(losses, other_losses, atol=1e-8, rtol=0, err_msg=f"{label} {subset}")
    print("Synthetic checks: lateral 6 and 3 deg/s, attitude 30 deg/step, boundary 2 deg/s")
    print("Cutoff checks:", cutoff_count, "recipient tags")
    print("Independent agreement:", per_clock, "complete keys by clock,",
          sum(len(v) for v in cases_1.values()), "case-mode comparisons and",
          len(report_1), "comparison rows, tolerance 1e-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clicks", type=Path)
    parser.add_argument("s06", type=Path)
    args = parser.parse_args()
    old = original()
    verify(old, read_inputs(old, args.clicks, args.s06))


if __name__ == "__main__":
    main()
