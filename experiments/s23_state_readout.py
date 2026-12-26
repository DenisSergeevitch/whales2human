"""Partial held-tag reconstruction of the S23 published categorical state label.

Run with Python 3.11+: python -I experiments/s23_state_readout.py CSV
"""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

SHA256 = "a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797"
CODES = tuple(range(1, 7))
DTOL = 1.0


def load(path):
    raw = Path(path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != SHA256:
        raise SystemExit(f"input SHA-256 mismatch: {digest}")
    by_tag = defaultdict(list)
    for line, row in enumerate(csv.DictReader(raw.decode("utf-8-sig").splitlines()), 2):
        try:
            if row["experiment"].strip().casefold().startswith("post"):
                continue
            t = float(row["sfromtot"])
            d = float(row["depth"])
            state = int(row["state"])
            buzz = int(row["buzz"])
            if not math.isfinite(t) or not math.isfinite(d):
                continue
            if state not in CODES or buzz not in (0, 1):
                continue
            by_tag[row["tagid"]].append((t, d, state, buzz, line))
        except (ValueError, TypeError, KeyError):
            continue
    for rows in by_tag.values():
        rows.sort(key=lambda x: (x[0], x[4]))
    return by_tag


def eligible(rows):
    out = []
    for prev, cur in zip(rows, rows[1:]):
        if abs((cur[0] - prev[0]) - 60.0) > DTOL:
            continue
        # y is current state; persistence predicts previous state.
        x = (cur[1], cur[1] - prev[1], cur[3])
        out.append((prev[2], cur[2], x, cur[4]))
    return out


def mean_sd(vals):
    mu = sum(vals) / len(vals)
    sd = math.sqrt(sum((x - mu) ** 2 for x in vals) / len(vals))
    return mu, (sd if sd else 1.0)


def train_centroids(training):
    mu0, sd0 = mean_sd([r[2][0] for r in training])
    mu1, sd1 = mean_sd([r[2][1] for r in training])
    sums = defaultdict(lambda: [0.0, 0.0, 0.0])
    counts = Counter()
    for _, y, x, _ in training:
        z = ((x[0] - mu0) / sd0, (x[1] - mu1) / sd1, x[2])
        counts[y] += 1
        for j in range(3):
            sums[y][j] += z[j]
    centroids = {y: tuple(v / counts[y] for v in sums[y]) for y in counts}
    return centroids, (mu0, sd0, mu1, sd1)


def predict(centroids, scaler, x):
    mu0, sd0, mu1, sd1 = scaler
    z = ((x[0] - mu0) / sd0, (x[1] - mu1) / sd1, x[2])
    return min(centroids, key=lambda y: (sum((z[j] - centroids[y][j]) ** 2 for j in range(3)), y))


def main(path):
    series = {tag: eligible(rows) for tag, rows in load(path).items()}
    series = {tag: rows for tag, rows in series.items() if rows}
    tags = sorted(series)
    conf = Counter()
    summary = []
    total_n = total_model = total_persist = 0
    for held in tags:
        test = series[held]
        train = [r for tag in tags if tag != held for r in series[tag]]
        centroids, scaler = train_centroids(train)
        model_ok = persist_ok = 0
        for prev_y, y, x, _ in test:
            yhat = predict(centroids, scaler, x)
            conf[(y, yhat)] += 1
            model_ok += yhat == y
            persist_ok += prev_y == y
        n = len(test)
        total_n += n
        total_model += model_ok
        total_persist += persist_ok
        summary.append((held, n, model_ok / n, persist_ok / n, (model_ok - persist_ok) / n))
    if len(tags) < 10:
        verdict = "INSUFFICIENT_COVERAGE"
    else:
        gain = sum(r[4] for r in summary) / len(summary)
        wins = sum(r[4] > 0 for r in summary)
        verdict = "PASSES_PARTIAL_PROXY_THRESHOLD" if gain >= 0.10 and wins >= 8 else "FAILS_PARTIAL_PROXY_THRESHOLD"
    print(f"input_sha256={SHA256}")
    print(f"eligible_tags={len(tags)} rows={total_n} continuity_tolerance_seconds={DTOL:g}")
    print(f"state_codes={','.join(map(str, CODES))}")
    print("tag,n,centroid_accuracy,persistence_accuracy,difference")
    for tag, n, a, p, diff in summary:
        print(f"{tag},{n},{a:.6f},{p:.6f},{diff:+.6f}")
    macro_model = sum(r[2] for r in summary) / len(summary) if summary else float("nan")
    macro_persist = sum(r[3] for r in summary) / len(summary) if summary else float("nan")
    macro_gain = macro_model - macro_persist
    print(f"macro_accuracy_centroid={macro_model:.6f}")
    print(f"macro_accuracy_persistence={macro_persist:.6f}")
    print(f"macro_gain={macro_gain:+.6f}; positive_tags={sum(r[4] > 0 for r in summary)}/{len(summary)}")
    print(f"micro_accuracy_centroid={total_model/total_n:.6f}; persistence={total_persist/total_n:.6f}")
    print("confusion_actual_predicted," + ",".join(map(str, CODES)))
    for actual in CODES:
        print(str(actual) + "," + ",".join(str(conf[(actual, predicted)]) for predicted in CODES))
    print("verdict=" + verdict)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python -I experiments/s23_state_readout.py CSV")
    main(sys.argv[1])
