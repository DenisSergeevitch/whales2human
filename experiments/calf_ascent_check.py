"""Independent T-289 recount from the original PDF graphics commands."""

import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
from pypdf import PdfReader
from scipy.io import loadmat


def graphics(page, begin, end):
    """Read just the translated line paths and dot centres in this edition."""
    stream = page.get_contents().get_data().decode("latin-1")
    x = y = 0
    colour = "other"
    curve = []
    stack = []
    for line in stream[stream.index(begin) : stream.index(end, stream.index(begin))].splitlines():
        *args, op = line.strip().split() or [""]
        if op == "q":
            stack.append((x, y, colour))
        elif op == "Q":
            x, y, colour = stack.pop()
        elif op == "cm":
            if args[:4] != ["1", "0", "0", "1"]:
                raise ValueError("unexpected matrix")
            x += float(args[4])
            y += float(args[5])
        elif op in {"SC", "SCN"}:
            colour = {"0": "black", "1": "red", "0.30196": "blue"}.get(args[0], "other")
        elif op == "m":
            curve = [(x + float(args[0]), y + float(args[1]))]
        elif op == "l":
            curve.append((x + float(args[0]), y + float(args[1])))
        elif op == "c":
            # Use just the right and left extrema of circular markers.
            if y < 324:
                curve.append((x + float(args[-2]), y + float(args[-1])))
            else:
                control = np.vstack([curve[-1], np.reshape(args, (3, 2)).astype(float) + [x, y]])
                t = np.arange(1, 501)[:, None] / 500
                for _ in range(3):
                    control = (1 - t[:, :, None]) * control[..., :-1, :] + t[:, :, None] * control[
                        ..., 1:, :
                    ]
                curve.extend(map(tuple, control[:, 0]))
        elif op == "S":
            yield colour, np.array(curve)
        elif op == "f" and 267 < y < 324 and len(curve) == 5:
            yield "dot", ((curve[0][0] + curve[2][0]) / 2, curve[0][1])


def score(rows):
    # Depth, positive down. Compute the forecasts in depth units.
    a, b, c, d = np.asarray(rows).T
    trend = (c - a) / 2 + (c - b) * 2
    return np.array([np.mean(abs(c + step - d)) for step in (trend, trend - 15, 0)])


def check(root):
    pdf = root / "calf.pdf"
    mat = root / "sw16_115aprh10.mat"
    if (
        sha256(pdf.read_bytes()).hexdigest()
        != "01387e071c0ba05f8888f8b0b9d69d581d850291fb56a184e8ef9ebfa49ea0cf"
        or sha256(mat.read_bytes()).hexdigest()
        != "e4defb825a88139d08d59353bf1c89cfd71f46edb02bfdf8225e3b7d9767514d"
    ):
        raise ValueError("input mismatch")
    p = PdfReader(pdf)
    fig3 = list(graphics(p.pages[5], "121.879 353.133", "121.879 205."))
    fig1 = list(graphics(p.pages[3], "212.799 675.278", "212.799 466."))
    samples = loadmat(mat, variable_names=["p"])["p"].ravel()
    offsets = np.array([-60, -15, 0, 60])
    chart, sensor, counts, frames = [], [], [], []
    top = [line for colour, line in fig3 if colour == "black" and len(line) > 250]
    colours = [line[0][0] for colour, line in fig3 if colour in {"red", "blue"}]
    starts = sorted(
        line[0][0] for colour, line in fig1 if colour in {"blue", "red"} and 535 < line[0][1] < 594
    )
    origins = [a for i, a in enumerate(starts) if not i or a - starts[i - 1] > 10]
    ipi = [point for colour, point in fig3 if colour == "dot"]
    for i, ((left, minute, secs), line) in enumerate(
        zip(
            [
                (121.879, 41.013, 31.559 / 50),
                (220.881, 38.737, 34.480 / 500),
                (319.884, 29.608, 42.685 / 1000),
                (418.887, 37.461, 42.186 / 300),
            ],
            top,
        )
    ):
        dots = [(x, y) for x, y in ipi if left - 0.1 < x < left + 87]
        # First uninterrupted run by paint order. IPI=2 is the third tick.
        streak = []
        for j, (x, y) in enumerate(dots, 1):
            if y <= 291.556 + 0.008:
                streak.clear()
            else:
                streak.append(x)
                if len(streak) >= 5 and x - streak[-5] <= 10 * secs:
                    break
        counts.append((len(dots), j))
        elapsed = (x - left) / secs
        position = min(v for v in colours if left < v < left + 87) + elapsed * minute / 900
        chart.append(-np.interp(position + offsets * minute / 900, *line.T) * 200 / 15.638)
        # Check the reported +12 s origin without optimising a time shift.
        tag = (origins[i] - 217.894) * 3600 / 50.9666 + elapsed + 12
        frames.append(int(10 * tag))
        sensor.append(samples[frames[-1] + offsets * 10])
        print(i + 1, len(dots), j, round(elapsed, 2), round(tag, 2))
    if counts != [(297, 5), (2259, 2038), (4246, 367), (1092, 17)]:
        raise ValueError(counts)
    for name, rows, expected in [
        ("Fig. 3", chart, [33.442, 29.223, 13.805]),
        ("115a", sensor, [37.467, 32.387, 14.912]),
    ]:
        print(name, score(rows), "rises", [round(float(c - d), 2) for a, b, c, d in rows])
        np.testing.assert_allclose(score(rows), expected, atol=0.1)
        if any(c - d >= 30 for a, b, c, d in rows):
            raise ValueError("rise count changed")

    # For each lag, enumerate zero and every positive residual as breakpoints
    # of the absolute-error objective, independently of the median shortcut.
    gaps = []
    for step in range(-150, 151):
        a, b, c, d = samples[np.add.outer(frames, offsets * 10 + step)].T
        residual = c + 2.5 * c - 0.5 * a - 2 * b - d
        best = min(np.mean(abs(residual - x)) for x in [0, *residual] if x >= 0)
        gaps.append(best - np.mean(abs(c - d)))
    print("sensor shifts losing to hold", sum(x > 0 for x in gaps), min(gaps), max(gaps))
    np.testing.assert_allclose([min(gaps), max(gaps)], [0.438, 18.612], atol=0.001)

    # The two closed buzz circles also contain many points after flattening.
    profiles = [v for c, v in fig1 if c == "black" and v[-1, 0] - v[0, 0] > 150]
    if len(profiles) != 3:
        raise ValueError("wrong number of calf profiles")
    for trace, (zero, unit, n) in zip(
        profiles, [(729.072, 26.897, 1), (659.384, 26.897, 3), (590.369, 12.104, 4)]
    ):
        # Labelled dives: mark each >50 m stretch at most once.
        x, y = trace.T
        d = (zero - y) * 200 / unit
        used = {}
        starts = sorted(v[0, 0] for c, v in fig1 if c == "blue" and zero - 54 < v[0, 1] < zero + 2)
        for pos in starts:
            if np.interp(pos, x, d) > 50:
                last = x[(x < pos) & (d <= 50)][-1]
                used.setdefault(last, np.interp(pos + offsets * 50.9666 / 3600, x, d))
        print("Fig. 1", len(used), score(list(used.values())))
        if len(used) != n or any(c - d >= 30 for a, b, c, d in used.values()):
            raise ValueError("label check")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
