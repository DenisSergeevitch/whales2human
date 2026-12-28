"""One-responder calibration. See plan.md. Write only to an external analysis directory."""
from __future__ import annotations

import argparse
import ast
import bisect
import hashlib
import math
import os
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import subprocess
import time

for key in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[key] = "1"

import numpy as np


DIGEST = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
TABLE_BLOB = "e1c07219328e1926f7ad82efb3c449ef522a312e"
LAGS = range(-2, 5)
WRONG = np.column_stack((np.arange(120, 1200, 10), -np.arange(120, 1200, 10))).ravel()
ROOT = Path(__file__).resolve().parents[2]


def clock_table():
    """Only parse public literal assignments. Never import or execute the older program."""
    file = ROOT / "experiments" / "next_click.py"
    if file.exists():
        content = file.read_bytes().replace(b"\r\n", b"\n")
    else:
        content = subprocess.check_output(
            ["git", "-C", str(ROOT), "cat-file", "blob", TABLE_BLOB],
            env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0"})
    if hashlib.sha1(b"blob %d\0" % len(content) + content).hexdigest() != TABLE_BLOB:
        raise ValueError("Restore the pinned public clock table from plan.md")
    values = {}
    for line in ast.parse(content).body:
        if isinstance(line, ast.Assign) and isinstance(line.targets[0], ast.Name):
            key = line.targets[0].id
            if key in {"EXACT", "SKIP", "NEW"}:
                values[key] = ast.literal_eval(line.value)
    return values["EXACT"], values["SKIP"], values["NEW"]


def input_groups(path):
    exact, split, subset = clock_table()
    tags = {t for pair in exact for t in pair}
    raw = {t.encode(): [] for t in tags}
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        sha.update(next(stream))
        for row in stream:
            sha.update(row)
            _, seconds, name, _ = row.split()
            dest = raw.get(name.strip(b'"'))
            if dest is not None:
                dest.append(float(seconds))
    if sha.hexdigest() != DIGEST:
        raise ValueError("S429C version mismatch")
    retained = {}
    for t in tags:
        x = np.unique(raw[t.encode()])
        x = x[np.isfinite(x)]
        wide = np.diff(x) > .2
        retained[t] = x[np.r_[True, wide] & np.r_[wide, True]]
    days = sorted({t[:8] for t in tags})
    special, = [d for d in days if sum(t[:8] == d for t in tags) > 2]
    _, _, third, fourth = sorted(t for t in tags if t[:8] == special)
    early = retained[third] <= split
    late_key = third + "_tail"
    retained[late_key] = retained[third][~early]
    retained[third] = retained[third][early]
    pairs = [(b, a, off) for (b, a), off in exact.items() if fourth not in (b, a)]
    pairs.append((late_key, fourth, exact[third, fourth]))
    assert len(days) == 8 and len(pairs) == 11 and len(set(subset)) == 4
    assert all(b[:8] == a[:8] for b, a, _ in pairs)
    flags = {t: [] for t in retained}
    for b, a, off in pairs:
        for i, j, s in ((b, a, off), (a, b, -off)):
            matched = repeats(retained[i], retained[j] + s)
            flags[i].append(matched)
            flags[j].append(matched - s)
    streams = {t: (x, veto(x, np.unique(np.concatenate(flags[t]))))
               for t, x in retained.items()}
    plain = [(streams[b], streams[a], off) for b, a, off in pairs]
    groups = np.array([days.index(b[:8]) for b, _, _ in pairs])
    is_new = np.array([day in subset for day in days])
    return plain, groups, is_new


def repeats(x, y):
    """Match complete runs near the nominal clock in one scan direction."""
    gx, gy = np.diff(x), np.diff(y)
    offset = np.searchsorted(y, x[:-4])
    hit = np.zeros(len(x), bool)
    for step in range(-9, 10):
        target = offset + step
        a = np.flatnonzero((target >= 0) & (target + 4 < len(y)))
        b = target[a]
        keep = np.abs(x[a] - y[b]) < 2.5
        for j in range(4):
            keep &= np.abs(gx[a + j] - gy[b + j]) < .002
        for j in range(5):
            hit[a[keep] + j] = True
    return x[hit]


def veto(times, flagged):
    if not len(flagged):
        return np.zeros(len(times), bool)
    k = np.searchsorted(flagged, times)
    both = np.r_[-np.inf, flagged, np.inf]
    return np.minimum(times - both[k], both[k + 1] - times) < 30.


def sequence(t, bad):
    """Anchor and cue eligibility. The original-index veto travels with the click."""
    gaps = np.diff(t)
    past = np.lib.stride_tricks.sliding_window_view(gaps, 4)
    mid = np.median(past[:, :3], axis=1)
    anchor = (mid > .25) & (mid < 1.5) & (past[:, 3] < 1.5 * mid)
    anchor &= (np.abs(past[:, :3] / mid[:, None] - 1.) < .3).all(axis=1)
    idx = np.flatnonzero(anchor) + 3
    changes = np.clip(gaps[idx] - gaps[idx - 1], -.05, .05)
    keep = ~bad[idx]
    prior = np.r_[9., gaps]
    valid = (prior > .25) & (prior < 1.5) & ~bad
    valid[1:] &= np.abs(prior[1:] / prior[:-1] - 1.) < .3
    return (t[idx][keep], changes[keep]), (t, prior, valid), (t[idx], changes)


def score(anchors, marks, offset):
    """Compute seven within-minute first-harmonic scores at the given alignment."""
    times, changes = anchors
    cue, gaps, ok = marks
    values = []
    bins = (times // 60).astype(np.intp)
    for lag in LAGS:
        target = times - offset - lag
        k = cue.searchsorted(target, side="right") - 1
        elapsed = target - cue[k]
        yes = (k > 0) & ok[k] & (elapsed < 1.5)
        if yes.sum() <= 50:
            return np.nan
        minute, delta = bins[yes], changes[yes]
        sums = np.bincount(minute, delta)
        e = delta - sums[minute] / np.bincount(minute)[minute]
        angle = 2 * math.pi * elapsed[yes] / gaps[k[yes]]
        x = np.bincount(minute, e * np.cos(angle))
        y = np.bincount(minute, e * np.sin(angle))
        own = np.bincount(minute, e ** 2)
        denom = np.sqrt(np.sum(own ** 2))
        if not denom > 0:
            return np.nan
        values.append(np.sum(x ** 2 + y ** 2 - own) / denom)
    return np.mean(values)


def plant(times, marks, offset, turn, phase):
    source, gaps, ok = [arr.tolist() for arr in marks]
    x = float(times[0])
    out = [x]
    for g in np.diff(times).tolist():
        u = x - offset - .85 - .65 * math.sin(phase + x / 380.)
        k = bisect.bisect_right(source, u) - 1
        if k > 0 and ok[k] and u - source[k] < 1.5 and .25 < g < 1.5:
            g += .003 * math.sin(2 * math.pi * (u - source[k]) / gaps[k] + turn)
        x += g
        out.append(x)
    return np.asarray(out)


def random_inputs():
    draws = np.empty((256, 22, 3))
    for seed, row in enumerate(draws):
        rng = np.random.default_rng([100, seed, 3])
        for z in row:
            z[:] = (rng.choice([-1, 1]) * rng.uniform(130, 1100),
                    rng.uniform(0, 6.28), rng.uniform(0, 6.28))
    return draws

def per_pair(index, pair, has_single, draws):
    data = pair[:2]
    off = pair[2]
    observed = [sequence(*x) for x in data]
    reference = np.empty((2, len(WRONG)))
    replay = np.empty((2, 2, 40))
    one = np.empty((40, 2, 2))
    null = np.empty((256, 2))
    counts = np.asarray([[len(x), np.count_nonzero(bad), len(obs[0][0])]
                         for (x, bad), obs in zip(data, observed)])
    for d, (heard, _, _) in enumerate(observed):
        sign = 1 - 2 * d
        marks = observed[1 - d][1]
        reference[d] = [score(heard, marks, sign * off + h) for h in WRONG]
        for seed, row in enumerate(draws):
            actual = sign * (off + row[0, 0])
            if has_single:
                null[seed, d] = score(heard, marks, actual)
            if seed >= 40:
                continue
            s, turn, phase = row[d]
            old = sign * off + s
            times, bad = data[d]
            x = plant(times, marks, old, turn, phase)
            masked, shifted, full = sequence(x, bad)
            replay[d, 0, seed] = score(full, marks, old)
            replay[d, 1, seed] = score(masked, marks, old)
            if not has_single:
                continue
            if d == 1:
                x = plant(times, marks, actual, turn, phase)
                masked, shifted, _ = sequence(x, bad)
            one[seed, d, d] = score(masked, marks, actual)
            one[seed, d, 1 - d] = score(observed[1 - d][0], shifted, -actual)
    parts = dict(reference=reference, replay=replay, counts=counts)
    if has_single:
        parts.update(one=one, null=null)
    return index, parts


def recenter(index, pair, draws_for_seed):
    """Rebuild the directional reference on each of the two one-sided recordings."""
    data = pair[:2]
    center = pair[2] + draws_for_seed[0, 0]
    observed = [sequence(*x) for x in data]
    refs = np.empty((2, 2, len(WRONG)))
    for d in range(2):
        side = 1 - 2 * d
        marks = observed[1 - d][1]
        x = plant(data[d][0], marks, side * center, *draws_for_seed[d, 1:])
        masked, changed, _ = sequence(x, data[d][1])
        for j, offset in enumerate(center + WRONG):
            refs[d, d, j] = score(masked, marks, side * offset)
            refs[d, 1 - d, j] = score(observed[1 - d][0], changed, -side * offset)
    return index, refs


def order(groups):
    counts = np.bincount(groups)
    return [int(np.flatnonzero(groups == g)[0]) for g in np.flatnonzero(counts == 1)]


def collect(path, output, jobs, stage):
    start = time.perf_counter()
    if output.resolve().is_relative_to(ROOT):
        raise ValueError("Choose a private scratch directory outside the repository")
    output.mkdir(parents=True, exist_ok=True)
    data, groups, new = input_groups(path)
    single = order(groups)
    assert len(single) == 7 and new[groups[single]].sum() == 4
    draws = random_inputs()
    print("read and masked", len(data), "pairs on", len(new), "dates in",
          round(time.perf_counter() - start), "s", flush=True)
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        if stage in ("primary", "all"):
            tasks = [pool.submit(per_pair, j, pair, j in single, draws[:, [j, j + 11]])
                     for j, pair in enumerate(data)]
            parts = {}
            for task in as_completed(tasks):
                j, parts[j] = task.result()
                print("pairs scored", len(parts), "/", len(data),
                      "elapsed", round(time.perf_counter() - start), "s", flush=True)
            shapes = {k: np.stack([parts[i][k] for i in
                      (single if k in {"one", "null"} else range(len(parts)))])
                      for k in ("reference", "replay", "counts", "one", "null")}
            assert all(np.isfinite(arr).all() for arr in shapes.values())
            assert np.all(shapes["reference"].std(-1) > 0)
            np.savez(output / "primary.npz", groups=groups, new=new, **shapes)
            print("primary scores saved", flush=True)
        if stage in ("rebuild", "all"):
            out = np.empty((7, 8, 2, 2, len(WRONG)))
            tasks = [pool.submit(recenter, (idx, seed), data[j],
                                 draws[seed, [j, j + 11]])
                     for idx, j in enumerate(single) for seed in range(8)]
            for done, task in enumerate(as_completed(tasks), 1):
                key, values = task.result()
                out[key] = values
                if done % 4 == 0:
                    print("rebuilt", done, "/", len(tasks), "elapsed",
                          round(time.perf_counter() - start), "s", flush=True)
            np.savez(output / "rebuilt.npz", rebuilt=out)
    print("elapsed", round(time.perf_counter() - start), "s")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clicks", type=Path)
    parser.add_argument("private", type=Path)
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--stage", choices=("primary", "rebuild", "all"), default="all")
    args = parser.parse_args()
    collect(args.clicks, args.private, args.jobs, args.stage)
