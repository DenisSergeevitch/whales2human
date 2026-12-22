"""T01 / PR 96. Forecast the share of pitch power at 0.2–0.4 Hz."""
import argparse
import csv
import hashlib
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, product
from math import ceil, isfinite, log1p
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat

# One deployment per date. W02 flags in seconds, or file end if unflagged.
DEV = {"14_106a": 30655, "14_114b": 23390, "14_119b": 31620,
       "15_061b": 26830, "15_078a": 35600, "15_085a": 34260, "15_090b": 32485}
TEST = {"16_103a": None}
CSV_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TEST_SHA = "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d"
TOL = .002 + 1e-10  # inclusive, allow for timestamp subtraction


def verify(path, expected):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected:
            raise ValueError(f"Unexpected checksum for {path.name}")


@dataclass
class Mark:
    row: int
    focal: bool
    clicks: list
    gaps: list
    ipi: float | None
    count: int

    @property
    def start(self):
        return self.clicks[0]


def read_marks(path, tags):
    verify(path, CSV_SHA)
    marks = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row, r in enumerate(csv.DictReader(stream), 2):
            if r["Tag"] not in tags:
                continue
            focal = float(r["Focal"])
            if not ((focal == 0 and int(r["Whale"]) > 1) or
                    (focal == 1 and int(r["Whale"]) == 1)):
                raise ValueError(f"Check role on row {row}")
            count = int(r["nClicks"])
            gaps = []
            for k in range(1, min(count, 41)):
                gap = float(r[f"ICI{k}"] or "nan")
                if not isfinite(gap) or gap <= 0:
                    break  # subsequent arrivals cannot be located
                gaps.append(gap)
            clicks = list(accumulate(gaps, initial=float(r["TsTo"])))
            ipis = [float(r[f"IPI{k}"] or "nan") for k in range(1, 6)]
            valid = [v for v in ipis if 0 < v < 10]
            ipi = median(valid) if len(clicks) >= 5 and len(valid) >= 3 else None
            marks[r["Tag"]].append(Mark(row, bool(focal), clicks, gaps, ipi, count))
    return marks


def rhythm(pitch):
    """Remove a line within one window. Keep the Nyquist bin once."""
    t = np.arange(100) - 49.5
    residual = pitch - pitch.mean() - t * ((t @ pitch) / (t @ t))
    rms = np.sqrt(np.mean(residual**2))
    power = abs(np.fft.rfft(residual))**2
    share = 0. if rms < 1e-8 else power[2:5].sum() / power[1:].sum()
    return share, rms


@dataclass
class Case:
    tag: str
    row: int
    tick: int
    x: list
    y: float
    fast: bool
    distinct: bool
    rising: bool


def select(tag, marks, depth, pitch):
    arrivals = sorted((t, m.row) for m in marks for t in m.clicks)
    times = [t for t, _ in arrivals]
    focal = sorted((m.clicks[4], m.ipi) for m in marks if m.focal and m.ipi is not None)
    incoming = [m for m in marks if not m.focal]
    excluded = Counter()
    queue = []
    for m in incoming:
        if len(m.clicks) < 5:
            excluded["short" if m.count < 5 else "bad_prefix"] += 1
            continue
        i = ceil(10 * (m.clicks[4] + .020) - 1e-9)
        queue.append((i, m.row, m))

    cases = []
    for i, row, m in sorted(queue):
        # Only use marked arrivals through the issue tick.
        if any(other != row for t in m.clicks[:5]
               for _, other in arrivals[bisect_left(times, t-TOL):bisect_right(times, min(i/10, t+TOL))]):
            excluded["collision"] += 1
            continue
        if any(m.start-1 <= a.start < m.start and len(a.clicks) >= 5 and a.clicks[4] <= i/10
               and all(abs(x-y) <= TOL for x, y in zip(m.gaps[:4], a.gaps[:4]))
               for a in marks):
            excluded["echo"] += 1
            continue
        if i < 300 or not all(np.isfinite(v[i-300:i]).all() for v in (pitch, depth)):
            excluded["history"] += 1
            continue
        if i+110 > len(pitch) or not all(np.isfinite(v[i:i+110]).all() for v in (pitch, depth)):
            excluded["followup"] += 1
            continue
        prior = [rhythm(pitch[j:j+100]) for j in (i-300, i-200, i-100)]
        if prior[-1][1] < .5:
            excluded["low_motion"] += 1
            continue
        if cases and i - cases[-1].tick < 110:
            excluded["spacing"] += 1
            continue

        activity = Counter(a.focal for a in marks if m.start-30 <= a.start < m.start)
        x = [v for share, rms in prior for v in (share, log1p(rms))]
        x.extend([pitch[i-100:i].mean(), depth[i-1], depth[i-1]-depth[i-100],
                  activity[True], activity[False]])
        refs = [v for end, v in focal if end < m.start][-5:]
        distinct = (m.ipi is not None and len(refs) == 5
                    and abs(m.ipi - median(refs)) > .10 + 1e-10)
        y, _ = rhythm(pitch[i+10:i+110])
        cases.append(Case(tag, row, i, x, y, sum(m.gaps[:4]) < .5,
                          distinct, prior[-1][0] > prior[-2][0]))
    assert len(cases) + excluded.total() == len(incoming)
    broken = sum(len(m.clicks) < m.count for m in marks)
    print(tag, "marks", len(marks), "truncated", broken, "incoming", len(incoming),
          "excluded", dict(excluded), "kept", len(cases))
    return cases


def sample(args, files):
    manifest = Path(__file__).with_name("inputs.sha256").read_text(encoding="utf-8")
    hashes = {name: sha for sha, name in map(str.split, manifest.splitlines())}
    hashes["S06/sw16_103aprh10.mat"] = TEST_SHA
    marks = read_marks(args.calls, {"sw" + key[3:] for key in files})
    out = []
    for key, flag in files.items():
        tag = "sw" + key[3:]
        path = args.tags / f"sw{key}prh10.mat"
        verify(path, hashes["S06/" + path.name])
        data = loadmat(path, squeeze_me=True, variable_names=["fs", "p", "pitch"])
        if data["fs"] != 10 or data["p"].shape != data["pitch"].shape:
            raise ValueError(f"Check sampling for {tag}")
        stop = None if flag is None else 10 * (flag-30)
        out.extend(select(tag, marks[tag], data["p"][:stop], np.degrees(data["pitch"][:stop])))
    return out


def ridge(train, y, test):
    center, scale = train.mean(axis=0), train.std(axis=0)
    scale[scale == 0] = 1
    z = (train-center) / scale
    coef = np.linalg.solve(z.T @ z + 10*np.eye(z.shape[1]), z.T @ (y-y.mean()))
    return y.mean() + ((test-center) / scale) @ coef, coef[-1] / scale[-1]


def folds(cases):
    tags = np.array([c.tag for c in cases])
    return {tag: np.flatnonzero(tags == tag) for tag in dict.fromkeys(tags)}


def arrays(cases):
    return np.array([c.x + [c.fast] for c in cases]), np.array([c.y for c in cases])


def predict(x, y, groups):
    predictions = np.empty(len(y))
    for idx in groups.values():
        train = np.ones(len(y), dtype=bool)
        train[idx] = False
        predictions[idx], _ = ridge(x[train], y[train], x[idx])
    return predictions


def report(label, cases, base, cue, details=False):
    if not cases:
        print(label, "no cases")
        return
    _, y = arrays(cases)
    errors = np.column_stack(((base-y)**2, (cue-y)**2))
    worse = errors[:, 1] > errors[:, 0]
    fast = np.array([c.fast for c in cases])

    def show(name, idx, loss):
        a, b = loss
        print(f"{name}: n={len(idx)} fast={fast[idx].sum()} worse={worse[idx].sum()} "
              f"MSE={a:.8f} vs {b:.8f} gain={1-b/a:+.3%}")

    groups = folds(cases)
    losses = []
    for tag, idx in groups.items():
        losses.append(errors[idx].mean(axis=0))
        show(tag, idx, losses[-1])
    show(label, np.arange(len(cases)), np.mean(losses, axis=0))
    for name, mask in (("distinct", [c.distinct for c in cases]),
                       ("not rising", [not c.rising for c in cases])):
        keep = np.flatnonzero(mask)
        idxs = [idx[np.array(mask)[idx]] for idx in groups.values()]
        subset = [errors[idx].mean(axis=0) for idx in idxs if len(idx)]
        if subset:
            show(f"{name} ({len(subset)} dates)", keep, np.mean(subset, axis=0))
        else:
            print(name, "no cases")
    if details:
        print("tag,row,tick,fast,distinct,rising,observed,base,cue,worse")
        for j, c in enumerate(cases):
            print(f"{c.tag},{c.row},{c.tick},{int(c.fast)},{int(c.distinct)},{int(c.rising)},"
                  f"{c.y:.12f},{base[j]:.12f},{cue[j]:.12f},{int(worse[j])}")
    return np.array(losses)


def development(cases, details):
    x, y = arrays(cases)
    groups = folds(cases)
    base = predict(x[:, :-1], y, groups)
    cue = predict(x, y, groups)
    loss = report("development", cases, base, cue, details)
    delta = loss[:, 0] - loss[:, 1]
    signs = np.array(list(product((-1, 1), repeat=len(groups))))
    print("whole-date flips >= observed", np.sum(signs @ delta >= delta.sum()-1e-12),
          "of", len(signs))
    largest = max(groups, key=lambda tag: len(groups[tag]))
    reduced = [c for c in cases if c.tag != largest]
    rx, ry = arrays(reduced)
    rg = folds(reduced)
    report("refit without " + largest, reduced, predict(rx[:, :-1], ry, rg), predict(rx, ry, rg))

    print(f"development fast slope={ridge(x, y, x)[1]:+.8f}")
    rotation("shifted", x, y, groups, groups.values(), loss[:, 1].mean())

    # Post-score diagnostics, development only. Do not change the forecast.
    both = [np.ptp(x[idx, -1]) > 0 for idx in groups.values()]
    a, b = loss[both].mean(axis=0)
    print(f"both tempos ({sum(both)} dates) MSE={a:.8f} vs {b:.8f} gain={1-b/a:+.3%}")
    blocks = defaultdict(list)
    for j, c in enumerate(cases):
        blocks[c.tag, c.tick // 1200].append(j)
    mixed = [idx for idx in blocks.values() if np.ptp(x[idx, -1]) > 0]
    print("two-minute blocks", len(blocks), "mixed", len(mixed), "rows", sum(map(len, mixed)))
    rotation("local", x, y, groups, mixed, loss[:, 1].mean())


def rotation(label, x, y, groups, blocks, observed):
    rng = np.random.default_rng(0)
    shifted = x.copy()
    null = []
    for _ in range(999):
        for idx in blocks:
            shifted[idx, -1] = np.roll(x[idx, -1], rng.integers(len(idx)))
        error = (predict(shifted, y, groups) - y)**2
        null.append(np.mean([error[idx].mean() for idx in groups.values()]))
    print(f"{label} mean MSE={np.mean(null):.8f}, as good or better",
          np.sum(np.array(null) <= observed+1e-12), "of", len(null))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("calls", type=Path)
    parser.add_argument("tags", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--transfer", action="store_true")
    args = parser.parse_args()
    dev = sample(args, DEV)
    development(dev, args.details)
    if args.transfer:
        test = sample(args, TEST)
        if test:
            x, y = arrays(dev)
            z, _ = arrays(test)
            report("transfer", test, ridge(x[:, :-1], y, z[:, :-1])[0],
                   ridge(x, y, z)[0], args.details)
        else:
            print("transfer: no eligible cases")
