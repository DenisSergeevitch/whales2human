"""Mirrored direction candidates at a rotating two-channel receiver."""

from itertools import product
import math
import numpy as np
from scipy.spatial.transform import Rotation

YAW = [0, 24, -24, 12, -12]
TILT = [0, 12, -12, -18, 18]
STEP = 1e6 / 96000
SCALE = 1e6 / 1500
DIRECTIONS = list(product(range(-60, 61, 5), [-30, -20, -10, 10, 20, 30]))


def scalar(az, el, roll, widths, bias):
    contrast = 0.0
    for y, r in zip(YAW, roll):
        lateral = (
            math.sin(math.radians(az - y))
            * math.cos(math.radians(el))
            * math.cos(math.radians(r))
        )
        vertical = math.sin(math.radians(abs(el))) * math.sin(math.radians(r))
        for w, b in zip(widths, bias):
            x = w * SCALE * lateral
            v = w * SCALE * vertical
            obs = STEP * round((x + math.copysign(1, el) * v + b) / STEP)
            contrast += 4 * v * (obs - x)
    return 0 if abs(contrast) <= 1e-8 else int(math.copysign(1, contrast))


def run(posture, offset):
    tilt = [0] * 5 if posture == "yaw" else TILT
    rot = Rotation.from_euler(
        "xz" if posture == "roll" else "yz", np.column_stack([tilt, YAW]), degrees=True
    )
    low = np.array([[0, 0.45, 0], [0, -0.45, 0]])
    high = np.array([[0.72, 0.32, -0.17], [0.72, -0.32, -0.17]]) if offset else low
    sites = np.stack([low, high])
    axis = np.einsum("kij,bj->kbi", rot.as_matrix(), sites[:, 0] - sites[:, 1])
    rank = np.linalg.matrix_rank(axis.reshape(-1, 3), tol=1e-10)
    az, el = np.deg2rad(DIRECTIONS).T
    unit = np.column_stack(
        [np.cos(az) * np.cos(el), np.sin(az) * np.cos(el), np.sin(el)]
    )
    ideal = SCALE * (unit @ axis.reshape(-1, 3).T).reshape(-1, 5, 2)
    mirror = ideal.reshape(25, 6, 5, 2)[:, ::-1].reshape(ideal.shape)
    cells = []
    for bias in product([-10, 0, 10], repeat=2):
        data = STEP * np.rint((ideal + bias) / STEP)
        margin = np.sum((data - mirror) ** 2 - (data - ideal) ** 2, axis=(1, 2))
        predicted = np.where(abs(margin) <= 1e-8, 0, np.sign(margin) * np.sign(el))
        other = [
            scalar(
                a,
                e,
                tilt if posture == "roll" else [0] * 5,
                [0.9, 0.64 if offset else 0.9],
                bias,
            )
            for a, e in DIRECTIONS
        ]
        np.testing.assert_array_equal(predicted, other)
        cells.append((int(sum(margin > 1e-8)), int(sum(predicted == 0))))
    print(
        posture,
        offset,
        "rank",
        rank,
        "correct, ties",
        np.sum(cells, axis=0),
        "worst correct",
        min(cells)[0],
        "pass",
        all(c >= 143 if posture == "roll" else t == 150 for c, t in cells),
    )


if __name__ == "__main__":
    for posture, offset in product(["yaw", "pitch", "roll"], [False, True]):
        run(posture, offset)
