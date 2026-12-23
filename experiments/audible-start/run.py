"""Run from the repository root with Python -I. See README for inputs."""

import csv
import sys
from pathlib import Path

import numpy as np
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audio import decode, detector, features, logistic, rank_check, waveform_check
from replay import DISPUTED, EXTRA, conflicts, read, replay


def prepare(root, sheets):
    data = {}
    counts = {}
    for f, rows in sheets.items():
        a = decode(root / (f + ".flac"))
        use = f not in EXTRA | DISPUTED and rows[0].role is not None
        for role, win in waveform_check(a, rows):
            key = ("forecast" if use else "screen" if f in EXTRA else "excluded", str(role))
            counts.setdefault(key, []).append(win)
        if use:
            x, levels = features(a)
            labels = np.zeros(len(x))
            for r in rows:
                if r.role == 0:
                    labels[int(100 * r.a)] = 1
            data[f] = x, levels, labels
    for key, v in sorted(counts.items()):
        print("waveform", *key, sum(v), "/", len(v))
    assert len(data) == 17
    return data


def clocks(rows, levels, score):
    # Frame indices are in hundredths of a second. Left closed, right open.
    starts = sorted(r.a * 100 for r in rows if r.role == 1)
    clicks = sorted(t * 100 for r in rows if r.role == 1 for t in r.clicks)
    other = [r.a * 100 for r in rows if r.role == 0]
    for i in range(300, len(levels) - 19, 20):
        past = [s for s in starts if s < i]
        if not past or not 100 <= i - past[-1] <= 800:
            continue
        age = float(i - past[-1]) / 100
        pace = float(past[-1] - past[-2]) / 100 if len(past) > 1 else 0
        recent = sum(i - 20 <= v < i for v in clicks)
        base = [
            age,
            np.log(age),
            min(pace, 10),
            int(len(past) > 1),
            min(abs(age - pace), 10),
            sum(i - 800 <= s < i for s in past),
            recent,
            sum(i - 100 <= v < i for v in clicks),
        ]
        for band in [levels[i - 80 : i - 20], levels[i - 100 : i]]:
            peak, noise, low = band.T
            base.extend([peak.max(), np.median(noise), np.mean(low), sum(peak > noise + 12)])
        cue = max(score[i - 80 : i - 20])
        older = max(score[i - 180 : i - 120])
        marked = int(any(i - 80 <= t < i - 20 for t in other))
        # Mirror around the target bin. Only for a retrospective ordering check.
        future = int(any(i + 40 <= t < i + 100 for t in other))
        y = int(any(i <= s < i + 20 for s in starts))
        yield i, base, cue, older, marked, future, y, recent, i + 100 <= len(levels)


def forecast(dataset, train, test):
    def arrays(names):
        rows = [r for f in names for r in dataset[f]]
        return (
            np.array([r[1] for r in rows]),
            np.array([r[2:6] for r in rows]),
            np.array([r[6] for r in rows]),
        )

    x, c, y = arrays(train)
    u, d, v = arrays(test)
    logits = [logistic(x, y, 10)(u)]
    for j in range(4):
        model = logistic(np.column_stack([x, c[:, j]]), y, 10)
        logits.append(model(np.column_stack([u, d[:, j]])))
    z = np.column_stack(logits)
    losses = np.logaddexp(0, z) - v[:, None] * z
    return v, expit(z), losses


def evaluate(data, sheets, names, details=None):
    avg = []
    for day in ["140", "143"]:
        test = [f for f in names if f[2:5] == day]
        train = [f for f in names if f not in test]
        print("held out", day, len(test), "files")
        scores = detector(data, train, test)
        auc = rank_check(data, scores, test)
        dataset = {f: list(clocks(sheets[f], data[f][1], scores[f])) for f in names}
        v, p, loss = forecast(dataset, train, test)
        ids = np.array([f for f in test for r in dataset[f]])
        rows = [r for f in test for r in dataset[f]]
        gain = 1000 * (loss[:, 0, None] - loss[:, 1:])
        avg.append(gain[:, 0].mean())
        print(
            "clocks",
            len(v),
            "starts",
            sum(v),
            "baseline %.5f" % (1000 * loss[:, 0].mean()),
            "gain audio/older/marked/future",
            gain.mean(0).round(5),
        )
        print("minimum support", sum(v) >= 30 and auc > 0.5)
        for label, mask in [
            ("no recent wearer click", [r[7] == 0 for r in rows]),
            ("full mirror coverage", [r[8] for r in rows]),
        ]:
            print(label, sum(mask), sum(v[mask]), gain[mask].mean(0).round(5))
        print("delete test file (fixed models)")
        for f in test:
            keep = ids != f
            print(f, len(v[~keep]), sum(v[~keep]), "%.5f" % gain[keep, 0].mean())
        alarm = p[:, 1] >= 0.1
        print("p>=.1 hits false alarms misses", sum(v[alarm]), sum(1 - v[alarm]), sum(v[~alarm]))
        for j in [gain[:, 0].argmin(), gain[:, 0].argmax()]:
            print("example", ids[j], rows[j][0] / 100, v[j], p[j, :2].round(6))
        if details:
            for f, r, probs in zip(ids, rows, p):
                details.writerow([f, r[0], r[6], r[2], *probs])
    print("equal date gain %.6f" % np.mean(avg))


def main(root, output=None):
    sheets = read(root)
    replay(sheets)
    data = prepare(root, sheets)
    if output:
        with Path(output).open("x", newline="") as dst:
            writer = csv.writer(dst)
            writer.writerow("file tick start cue base audio older marked future".split())
            evaluate(data, sheets, list(data), writer)
    else:
        evaluate(data, sheets, list(data))
    blocked = {r.file for r in conflicts(sheets) if r.file in data}
    print("remove disputed files", sorted(blocked))
    evaluate(data, sheets, [f for f in data if f not in blocked])
    print("remove sw140b")
    evaluate(data, sheets, [f for f in data if not f.startswith("sw140b")])


if __name__ == "__main__":
    main(Path(sys.argv[1]) / "S04", *sys.argv[2:])
