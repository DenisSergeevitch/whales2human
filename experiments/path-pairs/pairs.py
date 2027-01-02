"""Paired bottom reflection and delayed second emitter. Positive depth, metres."""

import math
import numpy as np

FS = 96000
ANGLES = (0, 0.05, 0.2, 1)
origin = np.array([0.0, 0.0, 65.0])
mics = origin + np.vstack([np.zeros(3), np.diag([0.6, 0.6, -0.6])])


def arrivals(i):
    x = 10 + 0.12 * np.arange(8)
    y = np.full(8, (i % 8 - 3.5) / 2)
    a = np.stack([x, y, np.full(8, 65.0)], axis=1)
    image = a + [0, 0, 130]
    theta = np.radians(ANGLES[i % 4])
    b = origin + 0.4 * np.stack(
        [
            x * np.cos(theta) - 130 * np.sin(theta),
            y,
            x * np.sin(theta) + 130 * np.cos(theta),
        ],
        axis=1,
    )
    if not ((b[:, 2] > 0) & (b[:, 2] < 130)).all():
        raise ValueError("outside water")
    dist = np.linalg.norm(np.stack([a, image, b])[:, :, None, :] - mics, axis=-1)
    dist[2] += dist[1, :, :1] * 0.6
    return np.rint(dist * FS / 1500).astype(int)


def snippets(i, delays):
    if len(delays) != 8 or any(int(d) != d or not 1 <= d <= 16 for d in delays):
        raise ValueError("eight integer delays from 1 to 16 required")
    rng = np.random.default_rng(81000 + i)
    j = np.arange(-96, 96)
    phase = rng.uniform(-np.pi, np.pi, (2, 8))
    f = np.linspace(18000, 30000, 8)
    clean = np.cos(2 * np.pi * f[:, None] * j / FS + phase[:, :, None]) * np.exp(
        -0.5 * (j / 9) ** 2
    )
    late = clean.copy()
    for k, d in enumerate(map(int, delays)):
        late[:, k, d:] += 0.8 * clean[:, k, :-d]
    noise = rng.standard_normal((2, 8, 192)) * 0.035
    return clean[0] + noise[0], -0.68 * late + noise[1]


def verify(i, t):
    # Reconstruct B in the original coordinates and mirror the receiver depths.
    theta = math.radians(ANGLES[i % 4])
    for j in range(8):
        x, y = 10 + 0.12 * j, (i % 8 - 3.5) / 2
        radius = math.hypot(x, y, 130) * 0.6
        b = (
            (x * math.cos(theta) - 130 * math.sin(theta)) * 0.4,
            y * 0.4,
            65 - (x * math.sin(theta) + 130 * math.cos(theta)) * 0.4,
        )
        for k, r in enumerate([(0, 0, 65), (0.6, 0, 65), (0, 0.6, 65), (0, 0, 65.6)]):
            paths = [
                math.dist(r, (x, y, 65)),
                math.dist(r, (x, y, -65)),
                radius + math.dist(r, b),
            ]
            if [round(v * 64) for v in paths] != t[:, j, k].tolist():
                raise ArithmeticError((i, j, k))


if __name__ == "__main__":
    for group, angle in enumerate(ANGLES):
        gaps = []
        gates = [0, 0]
        for i in range(group, 96, 4):
            t = arrivals(i)
            verify(i, t)
            assert np.array_equal(t[1, :, 0], t[2, :, 0])
            for k, lag in enumerate(t[1:, :, 0] - t[0, :, 0]):
                gates[k] += int(((lag >= 7200) & (lag <= 8160)).all())
            gaps.append(abs(t[1] - t[2]).max())
        print(angle, gates, min(gaps), max(gaps), sum(g > 1 for g in gaps))
