"""Second implementation. Synthetic checks work without any external data."""
from __future__ import annotations

import argparse
import ast
import hashlib
import math
import os
from pathlib import Path
import subprocess
import sys
from collections import Counter

import numpy as np


def metadata():
    """Use the published calibration table as a second source of pair order."""
    root = Path(__file__).resolve().parents[2]

    def read(rel, identifier):
        path = root / "experiments" / rel
        if path.exists():
            return path.read_text(encoding="utf-8")
        return subprocess.check_output(
            ["git", "-C", str(root), "cat-file", "blob", identifier],
            env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0"}
        ).decode("utf-8")

    original = read("next_click.py", "e1c07219328e1926f7ad82efb3c449ef522a312e")
    subset = ast.literal_eval(next(line.split("=", 1)[1].strip()
                                   for line in original.splitlines() if line.startswith("NEW =")))
    text = read("next-click-mask-audit/plan.md", "d2289893360c8e5f88a9b225bf8b4764bff4d03d")
    table = text.split("| Deployment prefix", 1)[1].split("\n\n")[0].splitlines()[2:]
    rows = []
    for line in table:
        _, day, values, _ = line.split("|")
        for entry in values.split(","):
            sides, delta = entry.strip().rsplit(" ", 1)
            rows.append((day.strip(), sides.strip(), float(delta)))
    by_day = Counter(day for day, _, _ in rows)
    out = []
    for j, (day, labels, off) in enumerate(rows):
        if by_day[day] == 1:
            left, right = labels
            out.append((day, j, day + left, day + right, off))
    assert len(rows) == 11 and len(out) == 7
    return sorted(out), subset


def read_source(path, needed):
    with path.open('rb') as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == (
            "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2")
    records = {key: set() for key in needed}
    with path.open(encoding="utf-8") as stream:
        next(stream)
        for row in stream:
            fields = row.split()
            tag = fields[2].strip('"')
            if tag in records:
                x = float(fields[1])
                if math.isfinite(x):
                    records[tag].add(x)
    out = {}
    for tag, values in records.items():
        t = np.array(sorted(values))
        keep = np.diff(np.r_[-np.inf, t, np.inf]) > .2
        out[tag] = t[np.logical_and(keep[:-1], keep[1:])]
    return out


def runs(t, a):
    """Mark five-click windows, via the matrix of all four gap differences."""
    gt = np.lib.stride_tricks.sliding_window_view(np.diff(t), 4)
    ga = np.lib.stride_tricks.sliding_window_view(np.diff(a), 4)
    centers = a.searchsorted(t[:-4])
    result = np.zeros(len(gt), bool)
    for shift in range(-9, 10):
        j = centers + shift
        i = np.where((j >= 0) & (j < len(ga)))[0]
        i = i[np.abs(t[i] - a[j[i]]) < 2.5]
        good = np.max(np.abs(gt[i] - ga[j[i]]), axis=1) < .002
        result[i[good]] = True
    return t[np.convolve(result.astype(int), np.ones(5, int)) > 0]


def outside(t, flags):
    # Number of flagged marks in (t-30,t+30), with both endpoints open.
    flags = np.sort(flags)
    return (flags.searchsorted(t + 30) ==
            flags.searchsorted(t - 30, "right"))


def eligible(t, keep):
    gaps = np.diff(t, prepend=t[0] - 9.)
    allow = (gaps > .25) & (gaps < 1.5) & keep
    allow[1:] &= np.abs(gaps[1:] / gaps[:-1] - 1.) < .3
    return gaps, allow


def intervene(base, source, allowed, off, turn, phase, grouped=True):
    """Propagate the recipient and advance a pointer only when a new mark arrives."""
    h, accept = eligible(source, allowed)
    x = float(base[0])
    new = [x]
    k = -1
    for g in np.diff(base).tolist():
        wave = .65 * math.sin(phase + x / 380)
        u = x - off - (.85 + wave) if grouped else x - off - .85 - wave
        while k + 1 < len(source) and source[k + 1] <= u:
            k += 1
        if .25 < g < 1.5 and k >= 1 and accept[k] and u - source[k] < 1.5:
            g += .003 * math.sin(math.tau * (u - source[k]) / h[k] + turn)
        x += g
        new.append(x)
    return np.array(new)


def independent_score(anchor, other, keep, allowed, offset):
    """Sorted minute reductions on complex numbers, without per-bin histograms."""
    gaps = np.diff(anchor)
    past = np.sort(np.array([gaps[k:k + len(gaps) - 3] for k in range(3)]), axis=0)
    active = keep[3:-1] & (past[1] > .25) & (past[1] < 1.5)
    active &= (past[0] / past[1] > .7) & (past[2] / past[1] < 1.3)
    active &= gaps[3:] < 1.5 * past[1]
    times = anchor[3:-1][active]
    delta = np.diff(gaps)[2:][active].clip(-.05, .05)
    h, mask = eligible(other, allowed)
    scores = []
    for lag in range(-2, 5):
        x = times - offset - lag
        last = np.searchsorted(other, x, "right") - 1
        yes = (last >= 1) & mask[last] & (x - other[last] < 1.5)
        if yes.sum() <= 50:
            return np.nan
        key = np.floor(times[yes] / 60)
        start = np.r_[0, np.flatnonzero(np.diff(key)) + 1]
        sizes = np.diff(np.r_[start, len(key)])
        d = delta[yes]
        e = d - np.repeat(np.add.reduceat(d, start) / sizes, sizes)
        j = last[yes]
        z = np.exp(1j * math.tau * (x[yes] - other[j]) / h[j])
        energy = np.add.reduceat(e * e, start)
        if not energy.any():
            return np.nan
        total = np.add.reduceat(e * z, start)
        scores.append((sum(abs(total) ** 2) - sum(energy)) / math.hypot(*energy))
    return math.fsum(scores) / len(scores)


def raw_pairs(path, primary, seed, grouped=True):
    rows, subset = metadata()
    t = read_source(path, [key for row in rows for key in row[2:4]])
    rng = np.random.default_rng([100, seed, 3])
    params = []
    for _ in range(22):
        s = (-1 if rng.integers(2) == 0 else 1) * rng.uniform(130, 1100)
        params.append((s, *rng.uniform(0, 6.28, 2)))
    for k, (day, idx, left, right, offset) in enumerate(rows):
        assert (day in subset) == primary["new"][primary["groups"][idx]]
        a, b = t[left], t[right]
        fwd = runs(a, b + offset)
        back = runs(b, a - offset)
        ka = outside(a, np.r_[fwd, back + offset])
        kb = outside(b, np.r_[back, fwd - offset])
        assert (np.array([(~ka).sum(), (~kb).sum()]) == primary['counts'][idx, :, 1]).all()
        pair_offset = offset + params[idx][0]
        for side in range(2):
            x, y = a, b
            if side == 0:
                x = intervene(a, b, kb, pair_offset, *params[idx][1:], grouped=grouped)
            else:
                y = intervene(b, a, ka, -pair_offset, *params[idx + 11][1:], grouped=grouped)
            yield k, side, x, y, ka, kb, pair_offset, a, b


def raw_check(path, primary):
    expected = primary["one"][:, 0]
    differences = []
    for k, side, x, y, ka, kb, pair_offset, _, _ in raw_pairs(path, primary, 0):
        got = [independent_score(x, y, ka, kb, pair_offset),
               independent_score(y, x, kb, ka, -pair_offset)]
        differences.extend(abs(expected[k, side] - got))
    assert np.isfinite(differences).all()
    print("independent seed-zero scores", len(differences), "max absolute error",
          f"{max(differences):.3g}")
    assert max(differences) <= 1e-7

def ranks_by_sort(x, wrong, designated):
    """First argument has dates by draws. Sum along each retained list of dates."""
    rows = list(range(len(x)))
    slices = [rows, *[rows[:i] + rows[i + 1:] for i in rows],
              [i for i in rows if designated[i]]]
    result = []
    for subset in slices:
        values = sum(x[j] for j in subset)
        refs = sum(wrong[j] for j in subset)
        if refs.ndim == 1:
            rank = 217 - np.searchsorted(np.sort(refs), values)
        else:
            rank = [217 - np.searchsorted(np.sort(r), t)
                    if np.isfinite(r).all() and np.isfinite(t) else 218
                    for r, t in zip(refs, values)]
        result.append(rank)
    return np.array(result).T


def compare_rows(primary, saved, rebuilt):
    groups, subset = primary['groups'], primary['new']
    ref, historical = primary['reference'], primary['replay']
    center = ref.sum(axis=-1) / 216.
    sigma = np.sqrt(np.mean(ref ** 2, axis=-1) - center ** 2)
    ref = (ref - center[:, :, None]) / sigma[:, :, None]
    historical = (historical - center[:, :, None, None]) / sigma[:, :, None, None]
    compared = 0

    def check(key, x, wrong, designated, choice=None):
        nonlocal compared
        got = ranks_by_sort(x, wrong, designated)
        target = saved[key] if choice is None else saved[key][choice]
        assert got.shape == target.shape
        assert np.array_equal(got, target), key
        compared += int(got.size)

    bins = [np.where(groups == i)[0] for i in range(len(subset))]
    pair = [row.item() for row in bins if len(row) == 1]
    sub = subset[groups[pair]]
    repeated = np.stack([ref[row].mean(axis=(0, 1)) for row in bins])
    for arm, name in enumerate(("published", "masked")):
        x = np.stack([historical[row, :, arm].mean(axis=(0, 1)) for row in bins])
        check(name, x, repeated, subset)
    check("seven", historical[pair, :, 1].mean(axis=1), ref[pair].mean(axis=1), sub)
    positive = ref[pair, 0]
    negative = ref[pair, 1].reshape(7, 108, 2)[:, :, ::-1].reshape(7, 216)
    z = ((primary['one'] - center[pair, None, None, :]) /
         sigma[pair, None, None, :])
    zero = (primary['null'] - center[pair, None, :]) / sigma[pair, None, :]
    total = positive + negative
    peak = np.maximum(positive, negative)
    check("two", z[:, :, 0, 0] + z[:, :, 1, 1], total, sub)
    check("null_mean", zero.sum(axis=2), total, sub)
    check("null_max", zero.max(axis=2), peak, sub)
    for index in range(128):
        flags = list(map(int, f"{index:07b}"))
        y = np.array([z[i, :, bit] for i, bit in enumerate(flags)])
        active = np.array([z[i, :, bit, bit] for i, bit in enumerate(flags)])
        plain = np.array([zero[i, :, bit] for i, bit in enumerate(flags)])
        exact = np.array([(negative if bit else positive)[i] for i, bit in enumerate(flags)])
        check("mean", y.sum(axis=2), total, sub, index)
        check("max", y.max(axis=2), peak, sub, index)
        check("known", active, exact, sub, index)
        check("null_known", plain, exact, sub, index)
        null = np.array([rebuilt[i, :, bit] for i, bit in enumerate(flags)])
        raw = np.array([primary['one'][i, :8, bit] for i, bit in enumerate(flags)])
        mean, sd = null.mean(axis=-1), null.std(axis=-1)
        with np.errstate(divide='ignore', invalid='ignore'):
            v = (raw - mean) / sd
            h = (null - mean[..., None]) / sd[..., None]
        check('re_mean', v.sum(axis=2), h.sum(axis=2), sub, index)
        check('re_known', np.array([v[i, :, b] for i, b in enumerate(flags)]),
              np.array([h[i, :, b] for i, b in enumerate(flags)]), sub, index)
    return compared


def toy():
    """Boundary cases, a full pair of artificial trains and an exact dilution example."""
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).parent.resolve()))
    import scores
    import report

    near = np.array([0., .001, 30., 59.999, 60.])
    flag = np.array([30.])
    assert np.array_equal(~scores.veto(near, flag), [True, False, False, False, True])
    assert np.array_equal(outside(near, flag), ~scores.veto(near, flag))
    grid = np.arange(5) * .5
    assert np.array_equal(scores.repeats(grid, grid), grid)
    assert len(scores.repeats(grid, grid + 2.5)) == 0
    assert len(scores.repeats(grid, grid * 1.01)) == 0
    # A click arriving exactly now is available. If vetoed it cannot be replaced by an older one.
    a = np.arange(20) * .5
    b = np.array([2.5, 3.])
    allow = np.full(a.size, True)
    sent = scores.sequence(a, ~allow)[1]
    assert np.isclose(scores.plant(b, sent, -.85, math.pi / 2, -2.5 / 380)[1],
                      3.003, rtol=0, atol=1e-12)
    allow[5] = False
    sent = scores.sequence(a, ~allow)[1]
    assert scores.plant(b, sent, -.85, math.pi / 2, -2.5 / 380)[1] == 3.
    a = np.cumsum(.51 + .015 * np.sin(.23 * np.arange(1200)))
    b = np.cumsum(.56 + .022 * np.cos(.13 * np.arange(1100)))
    ka = outside(a, np.array([123.]))
    kb = outside(b, np.array([241.]))
    ma = scores.sequence(a, ~ka)[1]
    x = scores.plant(b, ma, 4., 1., 2.)
    y = intervene(b, a, ka, 4., 1., 2.)
    assert np.max(abs(x - y)) < 1e-7
    for p, q, i, j, s in [(x, a, kb, ka, 4.), (a, x, ka, kb, -4.)]:
        v = scores.score(scores.sequence(p, ~i)[0], scores.sequence(q, ~j)[1], s)
        assert abs(v - independent_score(p, q, i, j, s)) < 1e-7

    # Seven dates, balanced +/-1 references with each sign combination 54 times.
    ctrl = np.tile([[1., -1., 1., -1.], [1., 1., -1., -1.]], (7, 1, 54))
    z = np.broadcast_to(np.eye(2) * 1.5, (7, 1, 2, 2))
    sub = report.split_masks(np.arange(7) < 4)
    rows = report.outcomes(sub, ctrl, z, np.zeros((7, 1, 2)))
    for key, rank in (("two", 1), ("mean", 55), ("known", 1), ("max", 1)):
        assert np.all(rows[key] == rank)
    print("synthetic checks passed. Toy ranks: two 1, one pooled 55, known 1, maximum 1")


if __name__ == "__main__":
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("clicks", type=Path, nargs="?")
    arg.add_argument("private", type=Path, nargs="?")
    args = arg.parse_args()
    toy()
    if args.clicks is not None:
        if args.private is None:
            arg.error("provide both the source path and the private directory of scores")
        data = np.load(args.private / "primary.npz")
        raw_check(args.clicks, data)
        ranks = np.load(args.private / "ranks.npz")
        ref = np.load(args.private / "rebuilt.npz")["rebuilt"]
        number = compare_rows(data, ranks, ref)
        print("ranks checked", number, "disagreements 0")
