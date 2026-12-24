"""T02 #2604. Test two apparent returns while preserving sensor agreement."""
import argparse
from collections import Counter
import hashlib
from itertools import groupby
from pathlib import Path
from statistics import median
import struct

import numpy as np
from scipy.signal import butter, sosfilt

FS, N = 128000, 23016960
BAND = butter(4, [2500, 18000], btype="bandpass", fs=FS, output="sos")


def lag(left, right, t, sign):
    a, b = left[t-64:t+64], right[t-192:t+192]
    energy = np.r_[0., (b * b).cumsum()]
    r = np.correlate(b, a, "valid")
    r /= np.sqrt(np.maximum(1e-18, (a @ a) * (energy[128:] - energy[:-128])))
    k = int(abs(r).argmax())
    if sign * r[k] >= .60 and abs(r[k]) >= abs(r)[abs(np.arange(257) - k) > 8].max() + .05:
        return k - 128


def clipped(w):
    return w.min() <= -32767 or w.max() >= 32767


def read(p, digest):
    with p.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(p.name)
        f.seek(0)
        if struct.unpack("<4sI4s4sIHHIIHH4sI", f.read(44)) != (
            b"RIFF", 10*N + 36, b"WAVE", b"fmt ", 16, 1, 5, FS, 10*FS, 10, 16, b"data", 10*N
        ):
            raise ValueError("unexpected PCM")
    raw = np.memmap(p, mode="r", offset=44, dtype="<i2", shape=(N, 5))
    a, b, c, d, e = (sosfilt(BAND, x.astype(float)) for x in raw.T)
    h = abs(a)
    hits = []
    counts = Counter()
    for i in range(FS, N-2560, 1280):
        t = i + int(h[i:i+1280].argmax())
        if h[t] < h[t-1280:t+1281].max() or h[t] < 10 * max(.1, np.median(h[i-FS:i:16])):
            continue
        counts["peaks"] += 1
        segment = raw[t-384:t+384]
        if clipped(segment[:, :3]):
            counts["clipped"] += 1
            continue
        x, y = lag(a, b, t, -1), lag(a, c, t, 1)
        if x is None or y is None:
            counts["rejected"] += 1
            continue
        center = t - 128 + int(abs(d[t-128:t+129]).argmax())
        w = None if clipped(segment[:, 3:]) else lag(d, e, center, 1)
        counts["witness"] += w is not None
        hits.append((t, x, y, w))
    print(p.name[:15], dict(counts), "hits", len(hits), flush=True)
    return hits


def permute(hits, seed, width=10):
    def key(row):
        return hashlib.sha256(f"{seed}:{row[0]}".encode("ascii")).digest()

    for _, group in groupby(hits, key=lambda r: r[0] // (width * FS)):
        rows = list(group)
        for slot, donor in zip(rows, sorted(rows, key=key)):
            yield (slot[0], *donor[1:])


def distance(a, b):
    return max(abs(a[1] - b[1]), abs(a[2] - b[2]))


def previous(rows, i, target):
    for k in range(i - 1, -1, -1):
        gap = rows[i][0] - rows[k][0]
        if gap > 166400:
            break
        if distance(rows[k], target) <= 6:
            return (k, gap) if gap >= 25600 else (None, None)
    return None, None


def decision(rows, i, last):
    b = rows[i]
    t = b[0]
    if t + 194560 >= N:
        return "edge"
    old_b, g = last[i]
    if g is None:
        return "no_B"
    for j in range(i - 1, -1, -1):
        age = t - rows[j][0]
        if age > FS:
            return "no_A"
        if distance(b, rows[j]) >= 24:
            break
    else:
        return "no_A"
    old_a, h = last[j]
    if h is None:
        return "no_A_gap"
    if age <= 6400 and abs(g - h) <= 256:
        return "copy"
    return old_a, j, old_b, g, h


def first_return(rows, i, target):
    for k in range(i + 1, len(rows)):
        delay = rows[k][0] - rows[i][0]
        if delay > 192000:
            break
        if distance(rows[k], target) <= 6:
            return delay, rows[k][3]
    return None, None


def close(x, y):
    return None not in (x, y) and abs(x - y) <= 6


def run(rows, details=False, audit=None):
    totals, errors = Counter(), []
    last = [previous(rows, i, r) for i, r in enumerate(rows)]
    for i, (t, _, _, b) in enumerate(rows):
        chosen = decision(rows, i, last)
        if isinstance(chosen, str):
            totals[chosen] += 1
            continue
        u, j, v, g, h = chosen
        totals["issued"] += 1
        a = rows[j][3]
        ready = close(a, rows[u][3]) and close(b, rows[v][3]) and abs(a - b) >= 16
        totals["ready"] += ready
        da, wa = first_return(rows, i, rows[j])
        db, wb = first_return(rows, i, rows[i])
        for role, delay in (("A", da), ("B", db)):
            if delay is None:
                totals["missing_" + role] += 1
            elif delay <= 2560:
                totals["early_" + role] += 1
        both = (da or 0) > 2560 and (db or 0) > 2560
        checked = ready and both and None not in (wa, wb)
        ok = checked and close(wa, a) and close(wb, b)
        swapped = checked and close(wa, b) and close(wb, a)
        totals["both"] += both
        totals["checked"] += checked
        totals["success"] += ok
        totals["swap"] += swapped
        p = previous(rows, v, rows[i])[1] or g
        context = []
        for k in range(i, -1, -1):
            if t - rows[k][0] > FS:
                break
            if last[k][1] is not None:
                context.append(last[k][1])
        guesses = ((3*g+h)/4, g, (5*g-h)/4, (3*g+p)/4, (3*g+median(context))/4)
        if (db or 0) > 2560:
            errors.append((ok, abs(np.array(guesses) - db) / 128))
            if audit is not None:
                audit.append((ready, errors[-1][1], (t + da, t + db) if ok else None))
        if details:
            print("row", t, rows[j][0], a, b, int(ready), da, db, wa, wb, int(ok),
                  int(swapped), *guesses)
    return totals, errors


def check():
    x = np.zeros(1024)
    x[500:510] = np.arange(10)
    assert lag(x, -np.roll(x, 32), 512, -1) == 32
    assert lag(x, np.roll(x, 32), 512, -1) is None
    rows = [(140000, 40, 0, 15), (155000, 0, 0, -15),
            (190000, 40, 0, 14), (215000, 0, 0, -12)]
    assert run(rows)[0]["success"] == 0
    assert sorted(r[1:] for r in permute(rows, 2)) == sorted(r[1:] for r in rows)
    full = rows + [(240000, 40, 0, 13), (275000, 0, 0, -12)]
    assert run(full)[0]["success"] == 1
    audit = []
    run(full, audit=audit)
    assert audit[0][0] and audit[0][2] == (240000, 275000)
    changed = rows + [(217560, 0, 0, -15)] + full[4:]
    assert run(changed)[0]["success"] == 0
    for data in (rows, full, changed):
        assert decision(data, 3, [previous(data, k, r) for k, r in enumerate(data)]) == (
            0, 2, 1, 60000, 50000)


def summarize(label, parts):
    totals = np.sum([x[0] for x in parts], axis=0)
    errors = sum((x[1] for x in parts), [])
    n, good, swap = totals[0].tolist()
    print(label, n, good, swap)
    if totals[:, 0].min():
        rates = sorted((totals[1:, 1] / totals[1:, 0]).tolist())
        print("real swap shuffle_min median 38th max",
              *(f"{r:.6f}" for r in (good/n, swap/n, rates[0], rates[19], rates[37], rates[-1])))
        gains = good/n - max(swap/n, rates[37]), good/n - rates[19]
    else:
        gains = None, None
    scores = []
    for flag in (False, True):
        sample = [err for ok, err in errors if ok or not flag]
        score = np.mean(sample, axis=0) if sample else None
        print("verified" if flag else "timing", len(sample),
              *([] if score is None else [f"{v:.5f}" for v in score]))
        scores.append(score)
    return n, good, gains, len(errors), *scores


def diagnostic(orders):
    for label, col in (("success/ready", 1), ("success/checked", 2),
                       ("repeat gain", 3), ("shared gain", 4)):
        values = []
        for files in orders:
            good, ready, checked, repeat, shared, n = np.sum(files, axis=0)
            numerator = (good, good, repeat, shared)[col-1]
            denominator = (ready, checked, n, n)[col-1]
            values.append(numerator / denominator if denominator else None)
        valid = [x for x in values[1:] if x is not None]
        if valid and values[0] is not None:
            print(label, f"{values[0]:.7f}", f"{median(valid):.7f}",
                  sum(x >= values[0] for x in valid), "of", len(valid))
        else:
            print(label, "NA")


def challenge(args):
    tables, marked, all_errors, history_errors = [], [], [], []
    pins = Path(__file__).with_name("rayol-order-more.sha256").read_text("ascii")
    for line in pins.splitlines():
        digest, name = line.split()
        hits = read(args.folder / name, digest)
        audit = []
        real, errors = run(hits, args.details, audit)
        print(name, dict(real))
        all_errors.extend(e for _, e in errors)
        history_errors.extend(err for ready, err, _ in audit if ready)
        marked.extend([(name, pair[0]), (name, pair[1])] for _, _, pair in audit if pair)
        tab = [[real["ready"], real["success"]]]
        for width in (10, 2):
            for seed in range(1, 40):
                permuted = list(permute(hits, seed, width))
                totals, _ = run(permuted)
                tab.append([totals["ready"], totals["success"]])
                if args.details:
                    print("control", name[:15], width, seed, *tab[-1])
        tables.append(tab)
    for name, errors in (("timing", all_errors), ("at_issue", history_errors)):
        if errors:
            print(name, len(errors), *(f"{e:.5f}" for e in np.mean(errors, axis=0)))
    used = Counter(r for pair in marked for r in pair)
    print("return frames", len(used), "decisions sharing one",
          sum(any(used[r] > 1 for r in pair) for pair in marked))
    totals = np.sum(tables, axis=0)
    covered = totals[0, 0] >= 60 and all(f[0][0] for f in tables)
    passed = True
    for i, check_tab in enumerate([totals] + [totals - f for f in tables]):
        if not check_tab[:, 0].min():
            covered = False
            continue
        rate = check_tab[:, 1] / check_tab[:, 0]
        for width, subset in ((10, rate[1:40]), (2, rate[40:])):
            med, upper = sorted(subset)[19], sorted(subset)[37]
            print("omit", i, "bin", width, "ready success", *check_tab[0],
                  "observed median 38th", *(f"{r:.6f}" for r in (rate[0], med, upper)))
            if i:
                passed &= rate[0] > med
            else:
                passed &= rate[0] > upper and rate[0] - med >= .05
    print("conditional", "inconclusive" if not covered else "candidate" if passed else "failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--more", action="store_true", help="test the four additional files")
    args = parser.parse_args()
    check()
    if args.more:
        return challenge(args)
    parts = {}
    orders = [[] for _ in range(40)]
    pins = Path(__file__).with_name("rayol-order.sha256").read_text("ascii")
    for line in pins.splitlines():
        digest, name = line.split()
        rows = read(args.folder / name, digest)
        attempts = []
        for seed in range(40):
            counts, sample = run(list(permute(rows, seed)) if seed else rows,
                                 args.details and seed == 0)
            if not seed:
                print(name, dict(counts))
                errors = sample
            attempts.append(counts)
            repeat, shared = (sum(e[k]-e[0] for _, e in sample) for k in (1, 4))
            orders[seed].append((counts["success"], counts["ready"], counts["checked"],
                                 repeat, shared, len(sample)))
        table = np.array([[a["issued"], a["success"], a["swap"]] for a in attempts])
        if args.details:
            for seed, trial in enumerate(table):
                print("order", name[:15], seed, *trial)
        parts[name[:15]] = table, errors
        summarize(name[:15], [parts[name[:15]]])
    omit = [summarize("drop_" + f, [v for k, v in parts.items() if k != f]) for f in parts]
    n, good, (margin, _), m, mae, strict = summarize("all", list(parts.values()))
    if (n < 40 or any(v[0][0, 0] == 0 for v in parts.values())
            or margin is None or any(o[2][1] is None for o in omit)):
        print("order inconclusive")
    elif margin >= .10 and all(o[2][1] > 0 for o in omit):
        print("order candidate")
    else:
        print("order failed")
    if m < 30:
        print("timing inconclusive")
    elif (mae[0]+1 <= min(mae[1:]) and good >= 10 and strict[0] < strict[1]
          and all(o[4] is not None and o[4][0] < o[4][1] for o in omit)):
        print("timing thresholds met, descriptive without order evidence")
    else:
        print("timing failed")
    diagnostic(orders)


if __name__ == "__main__":
    main()
