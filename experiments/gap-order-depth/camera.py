"""T-4599. Transport the fitted curve to three camera-checked pressure pairs."""

import csv
import hashlib
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score
import shape
import transfer

sys.path.insert(0, str(score.ROOT.parent / "tools"))
import s06

OFFSETS = {"sw14_106": 12898, "sw14_114": 4286, "sw15_100": 2751}
WEIGHTS = np.array([0.5, 0.25, 0.25])


def depth_check(tag, times, z, p, on, off):
    """Predict the listed depth in the opposite half of wear. Never change clocks."""
    shifts = np.array(sorted(range(-50, 51), key=lambda k: (abs(k), k)))
    i, rem = np.divmod(times, score.STEP)
    use = (times >= on * score.S) & (times < off * score.S) & np.isfinite(z)
    use &= (i >= 50) & (i + 51 < len(p))
    ix = i[use, None] + shifts
    d = z[use, None] - (p[ix] + (p[ix + 1] - p[ix]) * rem[use, None] / score.STEP)
    valid = np.isfinite(d).all(1)
    first = 2 * times[use][valid] < (on + off) * score.S
    d = d[valid]
    errors = []
    for train in (first, ~first):
        bias = np.median(d[train], axis=0)
        time = np.argmin(np.median(abs(d[train]), axis=0))
        both = np.argmin(np.median(abs(d[train] - bias), axis=0))
        test = d[~train]
        err = abs(test[:, [0, 0, time, both]] - [0, bias[0], 0, bias[both]])
        errors.append(err)
        print(
            tag,
            "fit bias, time, both",
            bias[0],
            shifts[time] / 10,
            (shifts[both] / 10, bias[both]),
            "held n, errors",
            len(err),
            np.median(err, axis=0),
        )
    print(
        tag, "pooled depth median absolute errors", np.median(np.vstack(errors), axis=0)
    )


def inputs(path, folder):
    # score.read and score.records already checked the click and wear table hashes.
    marks = {name + c: [] for name in OFFSETS for c in "ab"}
    with open(path) as f:
        next(f)
        for row in f:
            i, t, tag, z = row.split()
            tag = tag.strip('"')
            if tag in marks:
                marks[tag].append(
                    (
                        round(Decimal(t) * score.S),
                        float(z.replace("NA", "nan")),
                        int(i.strip('"')),
                    )
                )
    data = {k: tuple(map(np.array, zip(*sorted(v)))) for k, v in marks.items()}
    here = score.ROOT / "behaviour-labels"
    pins = dict(
        line.split()[::-1] for line in (here / "inputs.sha256").read_text().splitlines()
    )
    sensors = {}
    with (here / "deployments.csv").open() as f:
        for r in csv.DictReader(f):
            tag = r["tag"]
            if tag not in marks:
                continue
            file = Path(folder) / (tag + "prh10.mat")
            with file.open("rb") as src:
                assert hashlib.file_digest(src, "sha256").hexdigest() == pins[file.name]
            mat = s06.loadmat(
                file, repair=("end",), variable_names=["p", "fs"], squeeze_me=True
            )
            on, off = int(r["on_whale_s"]), int(r["off_whale_s"])
            assert mat["fs"] == 10 and off <= s06.END[tag]
            sensors[tag] = on + 30, off - 30, mat["p"]
    score.mask_faults(sensors)
    for tag, (t, z, _) in data.items():
        on, off, p = sensors[tag]
        use = (t >= (on - 30) * score.S) & (t < (off + 30) * score.S) & np.isfinite(z)
        i, rem = np.divmod(t[use], score.STEP)
        interp = p[i] + (p[i + 1] - p[i]) * rem / score.STEP
        err = abs(z[use] - interp)
        med, high = np.nanpercentile(err, [50, 95])
        print(tag, "finite, median, p95", np.isfinite(err).sum(), med, high)
        depth_check(tag, t, z, p, on - 30, off + 30)
        if not med <= 1:
            print("INCONCLUSIVE depth agreement", tag)
    return data, sensors


def train(path, folder):
    data, tags = score.read(Path(path)), score.records(folder)
    rows = tuple(map(np.array, zip(*score.cases(data, tags, verbose=False))))
    assert len(rows[0]) == 714
    predict = transfer.fit_context(rows)
    q, w, r, *_ = shape.sample(data, tags, 0)
    levels, _, _, fits = shape.curves(q, w, r)
    knots = {float(np.log(float(a))): b for a, b in zip(levels, fits[0])}
    knots[0.0] = 0.0
    grid, values = map(np.array, zip(*sorted(knots.items())))
    assert np.all(np.diff(values) >= 0)
    return predict, lambda t: np.interp(t, grid, values)


def run(data, tags, name, shift, predict, curve, details):
    # x[39] is the absolute log ratio. Keep a clock-independent key on A.
    offset = OFFSETS[name] + shift
    out = {}
    for j in (0, 1):
        origin = 0 if j else offset
        issued = {}
        pairs = [(name, "ab", offset * 100)]
        rows = score.cases(
            data,
            tags,
            pairs=pairs,
            verbose=False,
            issued=issued,
            phase=origin % 40 if shift else 0,
            stride=40 if shift else 1,
        )
        for _, b, t, x, h, sign, y in rows:
            if j != b:
                continue
            key = j, t - origin
            f = predict(x)
            g = curve(sign * x[39])
            loss = (
                y - np.array([h, f, f + g, f - g, f + 0.5 * sign, f - 0.5 * sign])
            ) ** 2
            out[key] = (sign, g, loss)
            if details and not shift and key[1] % 40 == 0 and loss[2] > loss[1]:
                print("miss", name, *key, sign, g, y, f, f + g)
        if not shift:
            sent = {
                (j, t - origin): s
                for (b, t), s in issued.items()
                if b == j and (t - origin) % 40 == 0
            }
            print(
                name,
                j,
                "sent, lost",
                Counter(sent.values()),
                Counter(s for k, s in sent.items() if k not in out),
            )
    return out


def errors(rows, keys):
    return np.mean(
        [np.mean([rows[k][2] for k in keys if k[0] == j], axis=0) for j in (0, 1)],
        axis=0,
    )


def main(path, folder, details=False):
    model = train(path, folder)
    data, tags = inputs(path, folder)
    print("MSE order: continue history curve opposite step reverse")
    nominal, ranges, pooled = [], [], []
    for name in OFFSETS:
        trials = [
            run(data, tags, name, shift, *model, details) for shift in range(-5, 6)
        ]
        rows = trials[5]
        start = {k for k in rows if k[1] % 40 == 0}
        common = start.intersection(*trials)
        assert all(rows[k][:2] == trial[k][:2] for trial in trials for k in common)
        for label, keys in [
            ("primary", start),
            ("common", common),
            ("every second", rows),
        ]:
            counts = [sum(k[0] == j for k in keys) for j in (0, 1)]
            if min(counts) == 0 or sum(counts) < 40:
                print("INCONCLUSIVE support", name, label, counts)
            if not min(counts):
                return
            change = Counter(int(np.sign(rows[k][2][2] - rows[k][2][1])) for k in keys)
            print(
                name,
                label,
                counts,
                "loss change",
                change,
                errors(rows, keys),
                flush=True,
            )
        # For each direction, mean g*(y-f) is a quarter of the reversal loss gap.
        for j in (0, 1):
            loss = np.mean([rows[k][2] for k in start if k[0] == j], axis=0)
            print(name, j, "cross", (loss[3] - loss[2]) / 4)
        nominal.append(errors(rows, start))
        pooled.append(errors(rows, rows))
        loss = np.array([errors(trial, common) for trial in trials])
        delta = loss[:, [2, 4]] - loss[:, [1]]
        ranges.append([delta.min(0), delta.max(0)])
        print(name, "common curve and step minus history", ranges[-1])
    print("primary", WEIGHTS @ nominal, "every second", WEIGHTS @ pooled)
    print("common min/max differences", np.tensordot(WEIGHTS, ranges, axes=1))


if __name__ == "__main__":
    main(*sys.argv[1:3], details="--misses" in sys.argv)
