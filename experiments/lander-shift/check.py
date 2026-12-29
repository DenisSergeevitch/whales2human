"""A fixed pair of landers and a known displacement with the same viewing angles."""
import csv
import gzip
import math
import os
import runpy
import sys
from datetime import date, datetime, timezone
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"

import numpy as np

BASE = Path("experiments/two-landers")
PARENT = SimpleNamespace(**runpy.run_path(str(BASE / "scale.py")))
TABLE = "c101b6e0cea2dc9645c29068ff99f4c38128a36f69cceda8656d5d32f3f692ee"
KEYS = "22794d44e29e5982da123198563199ff3aa774485624bf9ca370e9b63800f0f1"
STEP = np.array([28.43, 32.54])
MODELS = ("bearings and far", PARENT.HOW)
CUT = 26.65
N = 100


def read(path):
    raw = path.read_text(encoding="utf-8-sig").strip()
    assert sha256(raw.encode()).hexdigest() == KEYS
    keys = {(k[-3:], t) for k, t in csv.reader(raw.splitlines()[1:]) if k.startswith("BLE")}
    days = {date.fromisoformat(t[:8]) for _, t in keys}
    data = (BASE / "table.csv.gz").read_bytes()
    assert sha256(data).hexdigest() == TABLE
    header, *lines = gzip.decompress(data).decode().splitlines()
    assert header.split(",")[1:3] == ["recording_384", "recording_705"]
    keep = ["whale", "time", "bearing_384", "distance_384", "depth_384"]
    indices = [header.split(",").index(k) for k in keep]
    pairs, tracks, all_pairs, rows = {}, {}, set(), []
    for line in lines:
        pair = tuple(line.split(",", 3)[1:3])
        all_pairs.add(pair)
        a, b = (f.split(".")[1] for f in pair)
        if ("384", a) in keys or ("705", b) in keys:
            continue
        fields = line.split(",", max(indices)+1)
        label, stamp, bearing, radius, depth = (fields[i] for i in indices)
        d = date.fromisoformat(a[:8])
        assert d == datetime.fromtimestamp(float(stamp), timezone.utc).date()
        gap = min(abs((f-r).days) for f in [d, date.fromisoformat(b[:8])] for r in days)
        rows.append((pairs.setdefault(pair, len(pairs)), tracks.setdefault((pair, label), len(tracks)),
                     d.toordinal(), gap, float(bearing), float(radius), float(depth)))
    print("original pairs rows", len(all_pairs), len(lines))
    print("excluded pairs rows by key", len(all_pairs)-len(pairs), len(lines)-len(rows))
    pair, track, day, gap, a, r, z = map(np.array, zip(*rows))
    assert np.all(np.isfinite([a, r, z])) and np.all(r > 0)
    late = day >= date(2019, 11, 5).toordinal()
    sector = ((a-87.2*late) % 360 // 60).astype(int)
    cell = 2*sector + (np.degrees(np.arctan2(868-z, r)) >= 15)
    return SimpleNamespace(pair=pair, track=track, day=day, gap=gap, a=a, r=r, z=z,
                           late=late, cell=cell)


def coverage(t, screen):
    accepted = t.gap >= screen
    shared = np.intersect1d(t.cell[accepted & ~t.late], t.cell[accepted & t.late])
    restricted = accepted & np.isin(t.cell, shared)
    print("\nscreen", ["key", "date", "buffer"][screen])
    print("retained pairs rows tracks", len(set(t.pair[accepted])), accepted.sum(),
          len(set(t.track[accepted])))
    print("day rows shared_rows")
    for day in np.unique(t.day[accepted]):
        m = (t.day == day) & accepted
        print(date.fromordinal(day), m.sum(), (m & restricted).sum())
    print("cell_start elevation early_rows late_rows")
    for c in shared:
        m = accepted & (t.cell == c)
        print(60*(c//2), ["<15", ">=15"][c%2], (m & ~t.late).sum(), (m & t.late).sum())
    days = [len(set(t.day[restricted & (t.late == j)])) for j in (0, 1)]
    print("shared dates early late", *days, "cells", len(shared))
    if len(shared) < 2 or min(days) < 2:
        print("insufficient support")
        return None
    return accepted, restricted


def rotate(x, degrees):
    c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
    return np.array([[c, -s], [s, c]]) @ x


def position(p):
    result = rotate(-np.array(p[:2]), -p[3])
    bearing = math.atan2(-p[1], -p[0]) - math.radians(p[3])
    other = math.hypot(*p[:2]) * np.array([math.cos(bearing), math.sin(bearing)])
    assert np.allclose(result, other, rtol=1e-10, atol=1e-8)
    return result


def parameters(length, late, move):
    theta = -87.2 if late else 0
    psi = -38.2-theta
    vector = rotate([length, 0], 205-theta)
    if late and move:
        vector -= rotate(STEP, psi)
    return np.r_[vector, 0., psi, 1., .9, 1.1, .4, .8, 1.2, -1.2, .1, -.8, 1.1, -.4]


def errors(t, seed=166000):
    n, nt, npair = len(t.a), t.track.max()+1, t.pair.max()+1
    out = []
    for i in range(N):
        normal = np.random.default_rng(seed+i).standard_normal
        a = 1.5*(normal(nt)[t.track]+normal(n))
        factor = np.exp(.08*(normal(nt)[t.track]+normal(n)))
        dt = .003*normal(n)+.3*normal(npair)[t.pair]
        out.append((a, factor, dt))
    return np.array(out)


def subset(t, use, balance):
    track = t.track[use]
    weights = 1/np.bincount(track)[track]
    cells = t.cell[use]
    if balance:
        mass = np.bincount(cells, weights)
        weights *= weights.sum() / (np.count_nonzero(mass)*mass[cells])
        assert np.ptp(np.bincount(cells, weights)[mass > 0]) < 1e-9
    assert abs(weights.sum()-len(set(track))) < 1e-8
    return SimpleNamespace(a1=t.a[use], r1=t.r[use], z1=t.z[use], w=weights,
                           pair=t.pair[use], late=np.zeros(len(track), dtype=bool))


def estimate(model, x0, subset):
    try:
        fit = PARENT.fit(subset, subset.w, model, x0)
    except (FloatingPointError, ValueError, np.linalg.LinAlgError):
        return np.full(2, np.nan)
    if not fit.success or not np.isfinite(fit.x).all() or fit.x[4] <= 0:
        return np.full(2, np.nan)
    return position(fit.x)


def experiment(t, noise, mask, balance, length, model, noise384=None):
    estimates = []
    for late, step in [(False, False), (True, False), (True, True)]:
        take = mask & (t.late == late)
        panel = subset(t, take, balance)
        p = parameters(length, late, step)
        a, r, dt = PARENT.model(p, panel)
        x0 = parameters(length, late, False)[:15 if model == PARENT.HOW else 9]
        x0[5:] = 0
        points = []
        for i, (da, factor, offset) in enumerate(noise[:, :, take]):
            if noise384 is not None:
                panel.a1 = t.a[take] + noise384[i, 0, take]
                panel.r1 = t.r[take] * noise384[i, 1, take]
            panel.a2, panel.r2, panel.dt = a+da, r*factor, dt+offset
            points.append(estimate(model, x0, panel))
        estimates.append(np.array(points))
    return np.array(estimates[1:])-estimates[0]


def describe(change):
    norms = np.linalg.norm(change, axis=-1)
    along = change[1] @ (STEP / np.linalg.norm(STEP))
    false = ~np.isfinite(norms[0]) | (norms[0] >= CUT)
    hits = np.isfinite(along) & (along >= CUT)
    # Recheck the threshold without normalizing the planted direction.
    assert np.array_equal(hits, np.isfinite(along) & (change[1] @ STEP >= CUT*math.hypot(*STEP)))
    values = []
    for series in [norms[0], norms[1], along]:
        good = series[np.isfinite(series)]
        values.extend(np.percentile(good, [50, 95]) if len(good) else [np.nan, np.nan])
    print("false hits failed_fixed failed_step", false.sum(), hits.sum(),
          *np.count_nonzero(~np.isfinite(norms), axis=1))
    print("median p95 metres for fixed_norm step_norm step_projection",
          *(f"{x:.2f}" for x in values))
    return false, hits


def main(path):
    t = read(path)
    noise = errors(t)
    for length in (250, 280):
        for step in (False, True):
            planted = position(parameters(length, True, step))-position(parameters(length, False, False))
            assert np.allclose(planted, STEP*step, atol=1e-10, rtol=0)
    for screen in range(3):
        masks = coverage(t, screen)
        if masks is None:
            continue
        passed = True
        for length in (250, 280):
            for method, model in zip(("single", "both"), MODELS):
                stats = []
                for balanced, mask in enumerate(masks):
                    print(length, method, ("all", "shared")[balanced])
                    stats.append(describe(experiment(t, noise, mask, balanced, length, model)))
                for label, x, y in zip(("false", "hits"), stats[0], stats[1]):
                    print(label, "lost gained", (x & ~y).sum(), (~x & y).sum())
                false, hits = stats[1]
                passed &= false.sum() <= 5 and hits.sum() >= 80
        print("screen result", "passes" if passed else "unresolved")


def review(path):
    """Post hoc. Separate weighting from support and perturb the measured side."""
    t = read(path)
    draws = errors(t)
    extra = errors(t, 266000)
    full, shared = coverage(t, 0)
    print("late tracks, effective tracks, largest row share")
    for balance in (False, True):
        mask = shared & t.late
        w = subset(t, mask, balance).w
        w /= w.sum()
        shares = np.bincount(t.track[mask], weights=w)
        print(balance, np.count_nonzero(shares), round(1 / (shares @ shares), 2), w.max())
    for length in (250, 280):
        for name, model in zip(("single", "both"), MODELS):
            for label, mask, balance, noise384 in [
                ("shared-equal-tracks", shared, False, None),
                ("all-equal-cells", full, True, None),
                ("both-noisy-equal-tracks", full, False, extra),
            ]:
                print(length, name, label)
                describe(experiment(t, draws, mask, balance, length, model, noise384))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    if sys.argv[2:] == ["--review"]:
        review(Path(sys.argv[1]))
    else:
        main(Path(sys.argv[1]))
