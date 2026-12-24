"""T02 #2596. Arrival forecasts from short-range Mauritius array lags."""
import argparse
from collections import Counter
import hashlib
from pathlib import Path
import struct

import numpy as np
from scipy.signal import butter, sosfilt

FS = 600_000
N = 43_745_280
WIDTH = 15
SOS = butter(3, [6000, 45000], btype="bandpass", fs=FS, output="sos")


def lag(x, y, t, limit, floor):
    """Return signed delay of y relative to x, or None for an ambiguous peak."""
    a = x[t - 180:t + 180]
    b = y[t - 180 - limit:t + 180 + limit]
    energy = np.r_[0., np.cumsum(b * b)]
    r = abs(np.correlate(b, a, "valid"))
    r /= np.sqrt(np.maximum(1e-6, (a @ a) * (energy[360:] - energy[:-360])))
    k = int(r.argmax())
    if r[k] >= floor and r[abs(np.arange(len(r)) - k) > 30].max() < .95 * r[k]:
        return k - limit


def peaks(x):
    a = abs(x)
    for i in range(FS, len(x) - 5999, 6000):
        t = i + int(a[i:i + 6000].argmax())
        if t + 6000 < len(x) and a[t] >= a[t - 6000:t + 6001].max():
            if a[t] >= 10 * max(1, np.median(a[i - FS:i:20])):
                yield t


def clipped(raw):
    return raw.min() <= -32767 or raw.max() >= 32767


def read(path, digest):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"Unexpected hash for {path.name}")
        f.seek(0)
        if struct.unpack("<4sI4s4sIHHIIHH4sI", f.read(44)) != (
            b"RIFF", N * 8 + 36, b"WAVE", b"fmt ", 16, 1, 4, FS, FS * 8,
            8, 16, b"data", N * 8
        ):
            raise ValueError("Unexpected PCM header")
    raw = np.memmap(path, dtype="<i2", mode="r", offset=44, shape=(N, 4))
    if (raw[:, 1] != 32767).any() or any(raw[:, i].max() == raw[:, i].min() for i in (0, 2, 3)):
        raise ValueError(f"Changed channels in {path.name}")
    return raw


def paired_seconds(hits):
    bins = {}
    for t, x, _ in hits:
        bins.setdefault(t // FS, []).append(x)
    count = 0
    for lags in bins.values():
        repeated = [d for d in lags if sum(abs(d - u) <= WIDTH for u in lags) >= 2]
        if repeated and max(repeated) - min(repeated) >= 70:
            count += 1
    return count


def detect(raw):
    left, right, third = (sosfilt(SOS, np.asarray(raw[:, i], float)) for i in (0, 2, 3))
    count, hits = Counter(), []
    for t in peaks(left):
        count["peaks"] += 1
        if clipped(raw[t - 800:t + 800, :3:2]):
            count["clipped"] += 1
            continue
        x = lag(left, right, t, 275, .60)
        if x is None:
            count["weak_or_rival"] += 1
            continue

        def witness(delta):
            if clipped(raw[t + delta - 800:t + delta + 800, 3]):
                return False
            # Retain both templates. Offset only the search windows on channel 4.
            sub = third[t + delta - 800:t + delta + 800]
            y = lag(left[t - 800:t + 800], sub, 800, 235, .50)
            z = lag(right[t - 800:t + 800], sub, 800 + x, 235, .50)
            return y is not None and z is not None and abs(x + z - y) <= 4

        ok = witness(0)
        hits.append((t, x, ok))
        count["witness"] += ok
        if 72800 <= t <= len(raw) - 72800:
            count["comparable"] += 1
            count["aligned"] += ok
            count["early"] += witness(-72000)
            count["late"] += witness(72000)
    count["hits"] = len(hits)
    count["paired_bins"] = paired_seconds(hits)
    count["paired_witnessed"] = paired_seconds(m for m in hits if m[2])
    return hits, dict(count)

def regular(gap):
    return 24000 <= gap <= FS


def history(past, x):
    return (m for m in reversed(past) if abs(m[1] - x) <= WIDTH)


def approaching(past, t, x, g, shift):
    for i in range(len(past) - 1, -1, -1):
        a, d, ok = past[i]
        a += shift
        if t - a > FS:
            break
        if a >= t or abs(d - x) < 70:
            continue
        if any(abs(m[1] - d) <= WIDTH for m in past[i + 1:]):
            continue
        old = next(history(past[:i], d), None)
        if old is None:
            continue
        h = a - shift - old[0]
        if not regular(h) or a + h <= t + 15000:
            continue
        if abs(g - h) <= 600 and t - a <= 18000:
            continue
        return a, h, ok and old[2]


def adjust(m, aim):
    return 3000 if aim > m else -3000 if aim < m else 0


def forecast(past, anchor, shift=0):
    t, x, ok = anchor
    linked = history(past, x)
    last = next(linked, None)
    if not last or not regular(g := t - last[0]):
        return "history"
    other = approaching(past, t, x, g, shift)
    if not other:
        return "no_A"
    a, h, a_ok = other
    older = next(linked, None)
    b_ok = ok and last[2]
    m = g
    if older and regular(p := last[0] - older[0]):
        m = (p + g) / 2
        b_ok = b_ok and older[2]
    aim = a + h - t
    if abs(aim - m) > 60000:
        return "far"
    step = adjust(m, aim)
    half = aim - h / 2
    while half <= 15000 or half + h / 2 < m:
        half += h
    guesses = (m + step, m, g, (m + h) / 2, m - step, m + 3000, m - 3000, m + adjust(m, half))
    return a, h, aim - m, a_ok, b_ok, guesses


def score(hits, name, shift, details):
    rows, stats = [], Counter()
    for i, anchor in enumerate(hits):
        t, x, _ = anchor
        if t + 906000 >= N:
            stats["edge"] += 1
            continue
        pred = forecast(hits[:i], anchor, shift)
        if isinstance(pred, str):
            stats[pred] += 1
            continue
        a, h, offset, a_ok, b_ok, guesses = pred
        verified = a_ok and b_ok
        found = next((m for m in hits[i + 1:] if abs(m[1] - x) <= WIDTH), None)
        gap = found[0] - t if found and found[0] - t <= 900000 else None
        status = "missing" if gap is None else "underway" if gap <= 15000 else "measured"
        stats[status] += 1
        witnessed = bool(verified and gap and found[2])
        if details:
            print("row", name, shift, t, x, a, h, offset, int(verified), int(witnessed),
                  status, gap, *guesses, int(a_ok), int(b_ok), int(bool(gap and found[2])))
        if status == "measured":
            rows.append((name, offset, witnessed, abs(np.asarray(guesses) - gap) / 600))
    assert sum(stats.values()) == len(hits)
    print(name, shift, dict(stats))
    return rows


def report(label, rows):
    signs = [sum(np.sign(r[1]) == n for r in rows) for n in (-1, 1)]
    mae = np.mean([r[3] for r in rows], axis=0) if rows else None
    print(label, len(rows), *signs, "NA" if mae is None else " ".join(f"{x:.5f}" for x in mae))
    return mae


def day(paths, details):
    rows = {s: [] for s in (0, -6000, 6000)}
    for path, digest in paths:
        name = path.name[20:26]
        hits, counts = detect(read(path, digest))
        print(name, counts, flush=True)
        for s in rows:
            rows[s].extend(score(hits, name, s, details))
    main = rows[0]
    errors = report("main", main)
    witnesses = [r for r in main if r[2]]
    report("witnessed", witnesses)
    report("outside_10ms", [r for r in main if abs(r[1]) > 6000])
    guards = [report(f"shift_{s}", rows[s]) for s in (-6000, 6000)]
    names = sorted({p.name[20:26] for p, _ in paths})
    for name in names:
        guards.append(report("without_" + name, [r for r in main if r[0] != name]))
    both = all(sum(np.sign(r[1]) == k for r in main) >= 5 for k in (-1, 1))
    enough = len(main) >= 20 and len({r[0] for r in main}) >= 2 and both
    stable = all(e is not None and e[0] < e[1] for e in guards)
    return errors, enough, stable


def verdict(dev, test):
    first, (mae, enough, stable) = dev[0], test
    if not enough or first is None:
        return "inconclusive"
    if stable and first[0] < first[1] and mae[0] + 1 <= min(mae[1:]):
        return "timing candidate only"
    return "failed"

def check():
    x = np.zeros(2000)
    x[990:1010] = np.arange(20)
    assert lag(x, -np.roll(x, 105), 1000, 275, .60) == 105
    assert lag(x, x + np.roll(x, 105), 1000, 275, .60) is None
    assert lag(x, np.zeros_like(x), 1000, 275, .60) is None
    hits = [(690000, 90, True), (720000, 5, True), (787000, 87, True), (800000, 0, True)]
    expected = forecast(hits[:-1], hits[-1])
    assert expected[-1] == (83000, 80000, 80000, 88500, 77000, 83000, 77000, 77000)
    assert forecast(hits[:-1], hits[-1], -6000)[-1][0] == 77000
    assert forecast([(u, 0, v) for u, _, v in hits[:-1]], hits[-1]) == "history"
    raw = np.zeros(960000)
    raw[800000] = 20
    assert list(peaks(raw)) == [800000]
    raw[815000:] = 42
    assert next(peaks(raw)) == 800000
    assert paired_seconds(hits) == 1
    assert paired_seconds(hits[1:]) == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    check()
    pins = Path(__file__).with_name("mauritius-pull.sha256").read_text("ascii").splitlines()
    paths = [(args.directory / Path(f).name, h) for h, f in map(str.split, pins)]
    if len(paths) != 6 or [p.name[17:19] for p, _ in paths] != ["10"] * 3 + ["14"] * 3:
        raise ValueError("Expected the six files in manifest order")
    dev = day(paths[:3], args.details)
    test = day(paths[3:], args.details)
    print(verdict(dev, test))


if __name__ == "__main__":
    main()
