"""Diagnostic classification after pulse extraction. No behavior, no speaker labels."""

import csv
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import arrival_paths as ap


def extract(path, method):
    d = {}
    with path.open() as f:
        for r in csv.DictReader(f):
            if method == "rms":
                if r["lo"] != "30":
                    continue
                tag, n = r["tag"][0], int(r["series"])
                v = [float(r[k]) for k in ("direct", "return_sample", "direct_rms", "peak_rms")]
            else:
                tag, n = r["tag"], {"five": 5, "seven": 7}[r["series"]]
                v = [
                    float(r[k]) for k in ("main_sample", "return_sample", "main_env", "return_env")
                ]
            d[tag, n, int(r["click"])] = v
    return d


def signals(d):
    train = np.array([i <= 3 for _, i in order])
    labels = np.array([n for n, _ in order])
    for tag in ("a", "b"):
        direct, late, level, echo = np.array([d[tag, n, i] for n, i in order]).T
        time = direct / 60000
        assert min(time[~train]) > max(time[train])
        delay = (late - direct) / 60
        # Least-squares slope with fixed intercept per opening train.
        xy = []
        for n in (5, 7):
            ii = train & (labels == n)
            z = np.stack([time[ii], delay[ii]])
            xy.append(z - z.mean(axis=1, keepdims=True))
        x, y = np.concatenate(xy, axis=1)
        slope = x @ y / (x @ x)
        yield tag, "primary", 20 * np.log10(level)
        yield tag, "late", 20 * np.log10(echo)
        yield tag, "ratio", 20 * np.log10(echo / level)
        yield tag, "delay", delay
        yield tag, "detrended", delay - slope * (time - time.min())
    for k, name in enumerate(("inter_tag_primary", "inter_tag_return")):
        yield "ab", name, np.array([(d["b", n, i][k] - d["a", n, i][k]) / 60 for n, i in order])


def evaluate(d, method):
    results = []
    for tag, key, v in signals(d):
        med = [np.median([x for (p, i), x in zip(order, v) if p == n and i <= 3]) for n in (5, 7)]
        count = [0, 0]
        for (n, i), x in zip(order, v):
            if i <= 3:
                continue
            pred = (5, 7)[np.argmin(abs(np.array(med) - x))]
            count[n == 7] += int(pred == n)
            results.append(
                dict(
                    method=method,
                    tag=tag,
                    cue=key,
                    series=n,
                    click=i,
                    value=x,
                    prototype5=med[0],
                    prototype7=med[1],
                    prediction=pred,
                    correct=int(pred == n),
                )
            )
        smaller = sum(r["correct"] for r in results[-6:] if r["click"] != 5)
        print(
            method,
            tag,
            key,
            count,
            "out of 6",
            sum(count),
            "balanced",
            round((count[0] / 2 + count[1] / 4) / 2, 3),
            "without fifths /4",
            smaller,
        )
    return results


order = [(n, i) for n in (5, 7) for i in range(1, n + 1)]
if __name__ == "__main__":
    out = Path(sys.argv[1])
    results = evaluate(extract(out / "scene.csv", "rms"), "rms")
    if len(sys.argv) > 2:
        results += evaluate(extract(Path(sys.argv[2]), "envelope"), "envelope")
    ap.save(out, "cues.csv", results)
