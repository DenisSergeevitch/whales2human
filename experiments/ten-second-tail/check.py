"""Reconstruct earlier AMAR705 labels using bearings only. See plan.md."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from hashlib import file_digest, sha256
from itertools import product
import math
from pathlib import Path
import sys

import numpy as np
import pyarrow.parquet as pq
from scipy.optimize import linear_sum_assignment

WINDOWS = "7f82bb2a76a9a65d4149f77336d9cbbc710579f9b71e5a42c1069cfdb81e9e6d"
B_FILE = "52991c7b17f5306b5c2b410b2bf3e795e2d6cd0e6f0ef7e3a60a7ad6afec94e8"
DATES = ("20191111", "20191112")
RULES = ("moving3", "fixed3", "fixed9", "sham")
US = 1000000


def require(ok, why):
    if not ok:
        raise ValueError(why)


def windows():
    ledger = Path("experiments/two-track-minutes/audit/windows.csv")
    text = ledger.read_text(encoding="utf-8").strip()
    require(sha256(text.encode()).hexdigest() == WINDOWS, "T-3063 windows hash")
    header, *lines = text.splitlines()
    require(header.startswith("day,A,minute,B,"), "ledger structure")
    pairs = defaultdict(list)
    for line in lines:
        if line.partition(",")[0] not in DATES:
            continue
        d, a, m, b, _ = line.split(",", 4)
        if m not in ("0", "1"):
            continue
        stamp = line.rsplit(",", 6)[-6]
        x, y = [datetime.strptime(f, "%Y%m%dT%H%M%SZ") for f in (a, b)]
        start = x + timedelta(seconds=60*int(m)-51)
        require(stamp == start.strftime("%Y-%m-%dT%H:%M:%SZ"), "unexpected start")
        offset = int((start-y).total_seconds())
        require(a[:8] == b[:8] == start.strftime("%Y%m%d") ==
                (start+timedelta(seconds=59)).strftime("%Y%m%d") == d, "date mismatch")
        require(0 <= offset <= 450, "incomplete coverage")
        pairs[d, a, b].append((int(m), offset))
    require(len({b for d, a, b in pairs}) == len(pairs) == 8, "expected eight B files")
    for (d, _, b), rows in sorted(pairs.items()):
        rows.sort()
        require(rows == [(0, rows[0][1]), (1, rows[0][1]+60)], "incomplete pair")
        yield d, b, rows[0][1]


def detections(path):
    with path.open("rb") as f:
        require(file_digest(f, "sha256").hexdigest() == B_FILE, "BLE2019-705 input")
    roster = list(windows())
    filters = [[("recording", "=", b), ("second", ">=", offset),
                ("second", "<", offset+120), ("echo", "=", False)] for d, b, offset in roster]
    cols = ["recording", "second", "bearing", "whale"]
    t = pq.read_table(path, columns=cols, filters=filters, use_threads=False)
    starts = {b: s for _, b, s in roster}
    slices = defaultdict(dict)
    for b, sec, bearing, label in zip(*(t[c].to_pylist() for c in cols)):
        if not (math.isfinite(sec) and math.isfinite(bearing)):
            continue
        minute, tick = divmod(round(sec*US)-starts[b]*US, 60*US)
        require(minute in (0, 1), "out-of-scope detection")
        slices[b, minute].setdefault(tick, (bearing, label))
    for day, b, _ in roster:
        for minute in (0, 1):
            yield day, b, sorted((t, a, k) for t, (a, k) in slices[b, minute].items())


def wrap(delta):
    return (delta+180) % 360 - 180


def predict(history, time, verify):
    t, a = np.array(history[-8:]).T
    if verify:
        # Alternate unwrapping and a direct least-squares fit.
        y = np.unwrap(a, period=360)
        x = np.column_stack((np.ones(8), (t-time)/US))
        return np.linalg.lstsq(x, y, rcond=None)[0][0]
    y = a[0] + np.cumsum(np.r_[0., wrap(np.diff(a))])
    dt = t-t.mean()
    return y.mean() + (time-t.mean())*(dt@y)/(dt@dt)


def choose(centres, angles, radius, verify):
    # indices refer only to anonymous peaks and their input order
    empty = radius + 1e-6
    if verify:
        options = []
        for a in centres:
            err = [abs(math.remainder(b-a, 360)) for b in angles]
            options.append([(j, v) for j, v in enumerate(err) if v <= radius] + [(-1, empty)])
        answers = []
        for trial in product(*options):
            keys, costs = zip(*trial)
            used = [k for k in keys if k >= 0]
            if len(set(used)) == len(used):
                answers.append((sum(costs), keys))
        best = min(answers)[0]
        optimal = [ks for cost, ks in answers if cost-best <= 1e-10]
        return [ks[0] if len(set(ks)) == 1 else -1 for ks in zip(*optimal)]
    n = len(centres)
    errors = abs(wrap(np.subtract.outer(centres, angles)))
    matrix = np.hstack((np.where(errors <= radius, errors, np.inf), np.full((n, n), empty)))
    row, col = linear_sum_assignment(matrix)
    best = matrix[row, col].sum()
    out = [-1]*n
    for i, j in enumerate(col):
        if j >= len(angles):
            continue
        matrix[i, j] = np.inf
        if matrix[linear_sum_assignment(matrix)].sum()-best > 1e-10:
            out[i] = int(j)
        matrix[i, j] = errors[i, j]
    return out


def follow(seeds, bins, method, verify=False):
    histories = [s.copy() for s in seeds]
    fixed = [predict(s, 50*US, verify) + (30 if method == "sham" else 0) for s in seeds]
    links = [[] for _ in seeds]
    for i, peaks in enumerate(bins):
        centre = 50*US + 500000*i + 250000
        if method == "moving3":
            targets = [predict(h, centre, verify) for h in histories]
        else:
            targets = fixed
        selected = choose(targets, [a for _, a in peaks], 9 if method == "fixed9" else 3, verify)
        for k, j in enumerate(selected):
            if j >= 0:
                histories[k].append(peaks[j])
                links[k].append(peaks[j][0])
    return links


def controls():
    for verify in (False, True):
        def line(a, v):
            return [((42+i)*US, wrap(a+(i-8)*v)) for i in range(8)]

        for a, v in ((1, 0), (1, -1), (-1, 1), (-179, 2)):
            require(abs(wrap(predict(line(a, v), 51*US, verify)-a-v)) < 1e-9, "slope")
        for predictions, peaks, expected in [
            ([0], [0], [0]), ([0], [], [-1]), ([-179], [179], [0]),
            ([1, -1], [-1, 1], [1, 0]), ([0, 0], [0], [-1, -1]),
            ([0], [3], [0]), ([0], [3.001], [-1]),
        ]:
            require(choose(predictions, peaks, 3, verify) == expected, "assignment")
    print("Prediction, assignment, wraparound and tie controls passed")


def reconstruct(history, tail, omit=None):
    # Discard labels before fitting and scoring. Never remove the other seeds.
    bins = [[] for _ in range(20)]
    for t, a, k in tail:
        if k != omit:
            bins[(t-50*US)//500000].append((t, a))
    answers = []
    for rule in RULES:
        selected = follow(history, bins, rule)
        require(selected == follow(history, bins, rule, verify=True), "replay mismatch")
        answers.append(selected)
    return answers


def evaluate(rows, counts):
    past = defaultdict(list)
    tail = []
    for t, a, k in rows:
        if 30*US <= t < 50*US and k >= 0:
            past[k].append((t, a))
        elif t >= 50*US:
            tail.append((t, a, k))
    labels = [k for k, seq in past.items() if len(seq) >= 8 and seq[-1][0] >= 48*US]
    counts["seen"] += len(past)
    counts["seed"] += len(labels)
    counts["queried"] += bool(labels)
    if not labels:
        return []
    histories = [past[k][-8:] for k in labels]
    intact = reconstruct(histories, tail)
    truth = {t: k for t, _, k in tail}
    for i, k in enumerate(labels):
        reference = len({t//500000 for t, label in truth.items() if label == k}) >= 3
        counts["ref"] += reference
        issued = [len(ans[i]) >= 3 for ans in intact]
        deleted = reconstruct(histories, tail, k)
        for j, rule in enumerate(RULES):
            if not reference:
                counts[rule, "uncertain"] += issued[j]
                continue
            hits = sum(truth[t] == k for t in intact[j][i])
            good = hits >= 3 and 2*hits > len(intact[j][i])
            outcome = "correct" if good else ("wrong" if issued[j] else "miss")
            counts[rule, outcome] += 1
            counts[rule, "sub"] += len(deleted[j][i]) >= 3
            if all(issued[:2]):
                counts[rule, "both"] += 1
                counts[rule, "shared"] += good
    return labels


def ratio(n, d):
    return f"{n/d:.4f}" if d else "NA"


def report(day, c):
    keys = "files windows missing queried seen seed tracks ref"
    print(day, keys, *(c[k] for k in keys.split()))
    print("rule correct wrong miss fraction precision substitutions uncertain-calls/n shared-correct/n")
    for r in RULES:
        ok, wrong, miss, sub, uncertain, common, n = [
            c[r, k] for k in "correct wrong miss sub uncertain shared both".split()]
        require(ok+wrong+miss == c["ref"], "count mismatch")
        print(r, ok, wrong, miss, ratio(ok, c["ref"]), ratio(ok, ok+wrong), sub,
              f"{uncertain}/{c['seed']-c['ref']}", f"{common}/{n}" if r in RULES[:2] else "-")
    m, f, _, sham = RULES
    passed = (c[m, "correct"] > max(c[f, "correct"], c[sham, "correct"])
              and c[m, "sub"] <= c[f, "sub"] and c[m, "shared"] > c[f, "shared"])
    print("passes", passed)
    return passed


def main(path):
    controls()
    counts = {d: Counter() for d in DATES}
    files, tracks = defaultdict(set), defaultdict(set)
    for day, b, rows in detections(path):
        c = counts[day]
        files[day].add(b)
        c["windows"] += 1
        c["missing"] += not rows
        tracks[day].update((b, key) for key in evaluate(rows, c))
    passed = []
    for d, c in counts.items():
        c.update(files=len(files[d]), tracks=len(tracks[d]))
        passed.append(report(d, c))
    pooled = report("pooled", sum(counts.values(), Counter()))
    print("Stable improvement", pooled and all(passed))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("python -I -B experiments/ten-second-tail/check.py BLE2019-705.parquet")
    main(Path(sys.argv[1]))
