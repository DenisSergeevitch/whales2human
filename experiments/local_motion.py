"""T-620. Compare recipient and relative changes at reciprocal coda endings."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vowel_move as vm


def motion(sensor, t):
    z, pitch, fs = sensor
    k = vm.index(fs, t)
    h = round(10*fs)
    if k < 2*h or k+h >= len(z) or k+h >= len(pitch):
        return None
    if not all(np.isfinite(v[k-2*h:k+h+1]).all() for v in (z, pitch)):
        return None
    old, last, new = np.diff(z[[k-2*h, k-h, k, k+h]])
    return [z[k], last, pitch[k], abs(pitch[k]-pitch[k-round(5*fs)])], new-last, last-old, k


def select(root):
    cases = vm.build(root)
    marks, dates = vm.load(root)
    flags = vm.flags(marks, dates)
    lookup = {r.row: r for group in marks.values() for r in group}
    clocks, sensors, counts = {}, {}, Counter()
    for c in cases:
        a, b = c["pair"]
        if (a, b) not in clocks:
            lo, hi = sorted((a, b))
            lag, _ = vm.clock(marks[lo], marks[hi])
            clocks[a, b] = lag if a == lo else -lag
        x = lookup[c["row"]]
        tb = x.end+clocks[a, b]

        def match(u, v):
            return abs(v.start-u.start-clocks[a, b]) <= 1.5 and vm.same(u, v)

        hits = [v for v in marks[b] if match(x, v)]
        if len(hits) != 1:
            counts["none" if not hits else "multiple"] += 1
            continue
        y = hits[0]
        if sum(match(u, y) for u in marks[a]) != 1:
            counts["reverse ambiguity"] += 1
            continue
        if y.focal_field != "0.0" or not y.whale.isdigit() or int(y.whale) <= 1:
            counts["role"] += 1
            continue
        valid = sorted((r for r in marks[b] if r.valid), key=lambda r: r.start)
        hist = [r for r in marks[b] if r.claimed and y.end-30 <= r.end <= y.end]
        if not valid[0].start <= y.end <= valid[-1].end:
            counts["span"] += 1
            continue
        if any((b, r.row) in flags for r in hist):
            counts["disputed"] += 1
            continue
        for tag in (a, b):
            if tag not in sensors:
                sensors[tag] = vm.sensors(root, tag, dates[tag])
        A, B, F = motion(sensors[a], x.end), motion(sensors[b], y.end), motion(sensors[b], tb)
        if not (A and B and F):
            counts["sensor"] += 1
            continue
        full = c["x"] + A[0][2:]
        local = B[0] + full[4:]
        local[9] = sum(r.valid for r in hist)
        counts["retained"] += 1
        yield dict(c, common=x.end if a < b else tb, x=local, full=full, other=y.row, samples=(B[3], F[3]),
                   post=[B[1], B[1]-A[1], A[1]], pre=[B[2], B[2]-A[2], A[2]],
                   mapped=[F[1], F[1]-A[1], A[1]])
    print("selection", counts)


def influence(cases, savings, overall):
    order = sorted((c["common"], i) for i, c in enumerate(cases)
                   if c["date"] == "2015-03-31")
    times, idx = map(np.array, zip(*order))
    groups = np.split(idx, np.flatnonzero(np.diff(times) >= 30)+1)
    for g in groups:
        keep = np.setdiff1d(idx, g)
        if len(keep):
            left = savings[keep].mean()
            print("omit exchange", cases[g[0]]["row"], len(g), left,
                  overall+(left-savings[idx].mean())/4)
    for i in (idx[savings[idx].argmin()], idx[savings[idx].argmax()]):
        print("extreme", cases[i]["row"], savings[i])


def run(cases, rows):
    dates = np.array([c["date"] for c in cases])
    days = sorted(set(dates))
    folds = [dates == day for day in days]
    cue = np.array([c["cue"] for c in cases])
    blocks = defaultdict(list)
    for i, c in enumerate(cases):
        blocks[c["pair"], c["ctype"]].append(i)
    print("dates", days, "n/i", [(int(t.sum()), int(cue[t].sum())) for t in folds],
          "changed samples", sum(c["samples"][0] != c["samples"][1] for c in cases))
    print("blocks, movable cases", len(blocks),
          sum(len(idx) for idx in blocks.values() if np.ptp(cue[idx])))
    for mode in ("post", "pre", "mapped"):
        x = np.array([c["full" if mode == "mapped" else "x"] for c in cases])
        y = np.array([c[mode] for c in cases])

        def losses(design):
            errors, slopes = np.empty_like(y), []
            for test in folds:
                pred, beta = vm.ridge(design, y, ~test)
                errors[test] = (pred[test]-y[test])**2
                slopes.append(beta[-1])
            return errors, np.array(slopes)

        base, _ = losses(x)
        plus, slopes = losses(np.c_[x, cue])
        def means(v):
            return np.array([v[t].mean(0) for t in folds])
        gain = means(base-plus)
        print(mode, "baseline, augmented, gain", means(base).mean(0),
              means(plus).mean(0), gain.mean(0))
        print("by date", gain, "slopes", slopes, "omit score",
              (gain.sum(0)-gain)/(len(days)-1))
        if rows:
            for c, truth, u, v in zip(cases, y, base, plus):
                print("case", mode, c["row"], c["other"], *c["samples"],
                      c["cue"], *truth, *u, *v)
        if mode == "post":
            influence(cases, (base-plus)[:, 1], gain[:, 1].mean())
            rng = np.random.default_rng(616)
            null = []
            for _ in range(499):
                rotated = cue.copy()
                for idx in blocks.values():
                    if len(idx) > 1:
                        rotated[idx] = np.roll(cue[idx], rng.integers(1, len(idx)))
                null.append(means(base-losses(np.c_[x, rotated])[0]).mean(0))
            print("null p95, >= observed", np.quantile(null, .95, axis=0),
                  (null >= gain.mean(0)).sum(0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    run(list(select(args.root)), args.rows)
