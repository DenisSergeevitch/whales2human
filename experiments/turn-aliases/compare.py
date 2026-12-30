"""Compare shared rotation trajectories, with two independent orientation calculations."""

from math import cos, fsum, log1p, pi

import numpy as np
from scipy.spatial.transform import Rotation

from motion import FIELD, twist, check_root, pulse
from panels import OFFSETS

EPS = 1e-10
POLICIES = ("high", "reverse", "positive", "negative")


def locations(record):
    at = np.concatenate([e.at for e in record.events])
    grid = at[:, None] + OFFSETS
    idx = np.searchsorted(record.ticks, grid)
    assert np.array_equal(record.ticks[idx], grid)
    return idx


def ranks(record, angles):
    """Five previous 1 s angles, then the post-cue 2 s angle in degrees."""
    delta = np.log1p(angles[:, 5] / 2) - np.log1p(angles[:, :5]).mean(1)
    pos, scores = 0, []
    for event in record.events:
        differences = delta[pos] - delta[pos + 1:pos + len(event.at)]
        scores.append(np.mean((differences > EPS) + 0.5 * (abs(differences) <= EPS)))
        pos += len(event.at)
    return np.array(scores)


def scalar_ranks(record, angles):
    """Second calculation using individual differences and integer half-points."""
    def change(row):
        return log1p(row[5] / 2) - fsum(log1p(a) for a in row[:5]) / 5
    entries = iter(angles)
    out = []
    for event in record.events:
        observed = change(next(entries))
        count = len(event.at) - 1
        points = 0
        for _ in range(count):
            diff = observed - change(next(entries))
            points += 1 if abs(diff) <= EPS else 2 * int(diff > 0)
        out.append(points / (2 * count))
    assert next(entries, None) is None
    return out


def quaternion(record, amplitude):
    """scipy Rotation, evaluating twists only at indices used by at least one score."""
    pitch, roll, head = record.angles.T
    base = Rotation.from_euler("ZYX", np.column_stack([head, -pitch, roll]))
    starts = np.array([e.at[0] for e in record.events])
    first = base[np.searchsorted(record.ticks, starts + 20)]
    last = base[np.searchsorted(record.ticks, starts + 40)]
    peak = Rotation.from_rotvec(twist(amplitude) * FIELD)
    pos = np.degrees(((peak * first).inv() * (peak.inv() * last)).magnitude())
    neg = np.degrees(((peak.inv() * first).inv() * (peak * last)).magnitude())
    signs = np.where(neg > pos + EPS, -1, 1)
    # Associate each sample with its latest possible pulse. Values outside
    # the pulse are zero, also where two support endpoints touch.
    near = np.searchsorted(starts, record.ticks - 10, side="right") - 1
    elapsed = (record.ticks - starts[near]) / 10
    phase = twist(amplitude * pulse(elapsed))
    idx = locations(record)
    a, b = idx[:, [0, 1, 2, 3, 4, 6]], idx[:, [1, 2, 3, 4, 5, 7]]
    chosen = signs[near]
    out = []
    for use in (chosen, -chosen, 1, -1):
        q = Rotation.from_rotvec((phase * use)[:, None] * FIELD) * base
        distance = (q[a.ravel()].inv() * q[b.ravel()]).magnitude()
        out.append(np.degrees(distance).reshape(a.shape))
    return signs, out


def rotate(axis, angle):
    """Rodrigues matrices."""
    x, y, z = axis
    skew = np.array([[0., -z, y], [z, 0., -x], [-y, x, 0.]])
    a = np.asarray(angle)[..., None, None]
    return np.eye(3) + np.sin(a)*skew + (1 - np.cos(a))*(skew @ skew)


def distance(a, b):
    change = np.swapaxes(a, -2, -1) @ b
    skew = change - np.swapaxes(change, -2, -1)
    sine = np.linalg.norm(skew, axis=(-2, -1)) / np.sqrt(8)
    cosine = (np.trace(change, axis1=-2, axis2=-1) - 1) / 2
    return np.degrees(np.arctan2(sine, cosine))


def matrices(record, amplitude):
    """Independent matrices and discrete pulse table, no nearest-event lookup."""
    p, r, h = record.angles.T
    base = rotate([0, 0, 1], h) @ rotate([0, 1, 0], -p) @ rotate([1, 0, 0], r)
    by_tick = dict(zip(record.ticks, range(len(base))))
    # Lobe centers and half-widths in ticks.
    samples = np.zeros(51)
    for center, half, height in ((13, 3, -40/51), (20, 4, 1), (40, 4, -1), (47, 3, 40/51)):
        for k in range(-half + 1, half):
            samples[center + k] = height * cos(pi * k / (2 * half))**2
    angles = check_root(amplitude * samples)
    plus, minus = rotate(FIELD, angles[20]), rotate(FIELD, angles[40])
    pulse_grid = np.zeros((len(base), 4))
    signs = []
    for event in record.events:
        k = event.at[0]
        a, b = base[by_tick[k + 20]], base[by_tick[k + 40]]
        pos = distance(plus @ a, minus @ b)
        neg = distance(minus @ a, plus @ b)
        sign = -1 if neg > pos + EPS else 1
        signs.append(sign)
        for j in np.flatnonzero(samples):
            if k + j in by_tick:
                pulse_grid[by_tick[k + j]] += angles[j] * np.array([sign, -sign, 1, -1])
    indices = np.array([[by_tick[k + d] for d in (-50, -40, -30, -20, -10, 0, 20, 40)]
                        for e in record.events for k in e.at])
    out = []
    for shift in pulse_grid.T:
        trajectory = rotate(FIELD, shift) @ base
        poses = trajectory[indices]
        history = distance(poses[:, :5], poses[:, 1:6])
        post = distance(poses[:, 6], poses[:, 7])
        out.append(np.column_stack((history, post)))
    return np.array(signs), out


def compare(record, amplitude):
    signs, q = quaternion(record, amplitude)
    check, m = matrices(record, amplitude)
    assert np.array_equal(signs, check)
    assert np.max(np.abs(np.array(q) - np.array(m))) <= 1e-7
    scores = np.array([ranks(record, angles) for angles in q]).T
    assert np.array_equal(scores, np.array([scalar_ranks(record, angles) for angles in m]).T)
    if amplitude == 0:
        observed = np.array([e.published for e in record.events])
        assert np.array_equal(scores[:, 0], observed)
    return signs, scores
