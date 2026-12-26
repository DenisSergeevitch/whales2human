"""Independent primary recount using T-642's second parser and quaternion paths."""

import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy.io import loadmat

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(BASE / "compass-repair"))
import expected_turn_check as audit
from repair import repair


def rebuild(root):
    tags = audit.DEV + audit.LATER
    retag, files = audit.verify(root, tags)
    calls = audit.annotations(retag, tags)
    for tag in tags:
        marks, clicks = calls[tag]
        by_line = {c.line: c for c in marks}
        sensor = loadmat(files[tag], squeeze_me=True)
        if tag == "114b":
            repair(sensor)
        signal = np.column_stack([sensor[k] for k in ("p", "pitch", "roll", "head")])
        last, chain = {}, Counter()
        for case in audit.build(tag, files[tag], marks, clicks):
            _, u, v, r = case["key"]
            if not r:
                continue
            call = by_line[r]
            gap = by_line[v].ts - by_line[u].ts
            t = by_line[v].ts + gap
            d = call.ts - t
            if not d:
                continue
            if call.rec not in last or t - last[call.rec] > 12:
                chain[call.rec] += 1
            last[call.rec] = t
            k = int(10 * t)
            j = k + 6
            turns = audit.angles(signal[j - 100 : j + 1])
            future = audit.angles(signal[k + 20 : k + 41])
            y = sum(future[:10]) - sum(future[10:])
            depth = signal[j, 0]
            prev = signal[j - 100 : j, 1]
            wave = np.fft.rfft(prev - prev.mean())[2]
            x = [
                *np.log1p(turns.reshape(5, 20).mean(axis=1) * 10),
                depth,
                signal[j, 1],
                (depth - signal[j - 20, 0]) / 2,
                (depth - signal[j - 100, 0]) / 10,
                float(gap),
                *audit.histories(marks, t - Decimal(".6")),
                *np.log1p(turns[-40:].reshape(8, 5).mean(axis=1) * 10),
                signal[j, 2],
                -wave.imag,
                wave.real,
                abs(float(d)),
                1 if d > 0 else -1,
            ]
            yield (tag, call.rec, chain[call.rec]), x, y


def recount(rows):
    keys, values, truth = zip(*rows)
    days = np.array([k[0] for k in keys])
    repeats = Counter(keys)
    per_date = Counter(k[0] for k in repeats)
    weights = np.array([1 / (per_date[k[0]] * repeats[k]) for k in keys])
    y = np.array(truth)
    pred = np.zeros((len(y), 2))
    dev = np.isin(days, audit.DEV)
    for a in audit.DEV + ["later"]:
        if a == "085a":
            continue
        test = ~dev if a == "later" else np.isin(days, [a, "085a"] if a == "078a" else [a])
        train = dev & ~test
        w = weights[train] / sum(weights[train])
        for column, end in enumerate((-1, None)):
            raw = np.array(values)[:, :end]
            center = np.average(raw[train], weights=w, axis=0)
            scale = np.sqrt(np.average((raw[train] - center) ** 2, weights=w, axis=0))
            scale[scale < 1e-12] = 1
            z = np.column_stack((np.ones(len(y)), (raw - center) / scale))
            penalty = np.eye(z.shape[1])[1:] * np.sqrt(0.05)
            design = np.vstack((z[train] * np.sqrt(w[:, None]), penalty))
            target = np.r_[np.sqrt(w) * y[train], np.zeros(len(penalty))]
            beta = np.linalg.lstsq(design, target, rcond=None)[0]
            pred[test, column] = z[test] @ beta
    for use in (dev, ~dev):
        loss = np.average((pred[use] - y[use, None]) ** 2, weights=weights[use], axis=0)
        print(
            "n",
            use.sum(),
            "chains",
            len({k for k, ok in zip(keys, use) if ok}),
            "MSE",
            *loss,
            "gain",
            1 - loss[1] / loss[0],
        )
        yield (int(use.sum()), *loss)


if __name__ == "__main__":
    list(recount(list(rebuild(Path(sys.argv[1])))))
