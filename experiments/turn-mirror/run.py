"""Rebuild #1474, truncate both trains, then test conditional turn signs."""

import csv
import hashlib
import sys
import wave
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.signal import resample

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP / "contact-direction"))
import signal_side as audio


def verify(root):
    mat = "S06/sw15_061bprh10.mat"
    pins = (EXP / "stereo-caller-label.sha256").read_text().splitlines()
    pins.append("3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861  " + mat)
    for pin in pins:
        digest, name = pin.split()
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    return root / mat


def lag(raw, center):
    w = raw[center - 256 : center + 256]
    if len(w) != 512 or abs(w[16:496]).max() >= 32760:
        return None
    freq = np.fft.rfftfreq(512, 1 / audio.FS)
    f = np.fft.rfft(w, axis=0)
    f[(freq < 2000) | (freq > 45000)] = 0
    z = np.fft.irfft(f, axis=0)
    start = abs(z[64:448]).sum(axis=1).argmax()
    x, y = (z[start : start + 128] * np.hanning(128)[:, None]).T
    denom = np.linalg.norm(x) * np.linalg.norm(y)
    if not denom:
        return None
    # Circular correlation of zero-padded signals, then Fourier interpolation.
    c = np.fft.irfft(np.fft.rfft(y, 256) * np.fft.rfft(x, 256).conj())
    ticks = np.arange(-77, 78)
    r = resample(c, 4096)[ticks] / denom
    return ticks[r.argmax()] / 1.92 if r.max() >= 0.7 else None


def measure(row, path, group, stop=np.inf, truncate=True):
    with wave.open(str(path)) as f:
        frames = (
            min(f.getnframes(), (0.5 + stop - row.time) * audio.FS) if truncate else f.getnframes()
        )
        raw = np.frombuffer(f.readframes(int(frames)), "<i2").reshape(-1, 2).astype(float)
    others = [s for b in group if b != row for s in b.times if s <= stop]
    values = []
    for t in row.times:
        if t <= stop and all(abs(t - s) > 0.003 for s in others):
            value = lag(raw, round((0.5 + t - row.time) * audio.FS))
            if value is not None:
                values.append(value)
    return len(values), float(np.median(values)) if len(values) >= 3 else None


def mean_angle(heading, tick, count):
    w = heading[tick - count + 1 : tick + 1]
    z = np.mean(np.exp(1j * w))
    return np.angle(z, deg=True) if len(w) == count and abs(z) >= 0.9 else np.nan


def replay(root, rows, data):
    paths = audio.join(root, rows)
    groups = defaultdict(list)
    for a in rows:
        groups[a.rec].append(a)
    x, delays, pairs = {}, {}, defaultdict(list)
    focal = [a for a in rows if a.wearer]
    other = [a for a in rows if not a.wearer]
    for r in rows:
        x[r] = audio.orientation(data, r.tick)[0][0]
        if r.wearer:
            delays[r] = measure(r, paths[r.line], groups[r.rec])[1]
        followers = [b for b in (other if r.wearer else focal) if 0.01 <= b.time - r.time <= 1]
        if followers:
            b = min(followers, key=lambda a: (a.time, a.line))
            if not r.wearer:
                pairs[r].append(b)
            elif not any(v.time < b.time for v in pairs[b]):
                pairs[b].append(r)

    def design(end):
        return [
            (rec, np.median([x[b] for b in g]), np.median([delays[b] for b in g]))
            for rec, block in groups.items()
            if len(g := [b for b in block if b.time < end and delays.get(b) is not None]) >= 5
        ]

    recs, xs, ys = zip(*design(np.inf))
    slope, offset = np.polyfit(xs, ys, 1)
    print(f"parent {len(recs)} blocks, b={slope:.4f} offset={offset:.4f}")
    with (EXP / "nose-axis/stays.csv").open() as f:
        stay = next(r for r in csv.DictReader(f) if r["tag"] == "sw15_061b" and r["from_s"] == "0")
    fixed = design(float(stay["to_s"]))
    matrix = np.tile([1.0, float(stay["forward_y"])], (len(fixed), 1))
    print(
        "fixed rank", np.linalg.matrix_rank(matrix), "span", round(np.ptp([r[2] for r in fixed]), 4)
    )
    print("fixed medians", [(r, round(float(y), 3)) for r, _, y in fixed])
    panel, failed, outside = [], [], []
    head = data["head"]
    for a in other:
        if a not in pairs:
            continue
        t = a.time + 1
        j = int(10 * t)
        if not (abs(data["pitch"][[a.tick, j]]) < np.pi / 3).all() or not np.isfinite(data["p"][j]):
            continue
        if not all(
            np.isfinite(mean_angle(head, int(10 * s), 10)) for s in (a.time - 5, a.time, t, t + 5)
        ):
            continue
        # The parent allows the last window to extend beyond issue.
        _, d = measure(a, paths[a.line], groups[a.rec], t, truncate=False)
        if d is None:
            continue
        if abs(d - offset) <= abs(slope * x[a]) or not any(
            delays[b] is not None and abs(d - delays[b]) > 4 for b in pairs[a]
        ):
            continue
        panel.append(a.line)
        if abs(d - offset) > abs(slope) + 1.5:
            outside.append(a.line)
        _, da = measure(a, paths[a.line], groups[a.rec], t)
        bs = [(b.line, *measure(b, paths[b.line], groups[b.rec], t)) for b in pairs[a]]
        if da is None or not any(db is not None and abs(da - db) > 4 for _, _, db in bs):
            failed.append((a.line, bs))
    print("parent", len(panel), sorted(panel))
    print("failed at issue", len(failed), failed)
    print("outside", len(outside), outside)


def unit(x):
    return x / np.linalg.norm(x, axis=-1, keepdims=True)


def axis(data):
    p = data["p"][5000:33000].reshape(-1, 50).mean(axis=1)
    g = data["A"][5000:33000].reshape(-1, 50, 3).mean(axis=1)
    y = (p[:-2] - p[2:]) / 10
    X = np.c_[unit(g[1:-1]), np.ones(len(y))]
    keep = np.ones(len(y), bool)
    for _ in range(20):
        coef = np.linalg.lstsq(X[keep], y[keep], rcond=None)[0]
        err = abs(X @ coef - y)
        use = err <= 3 * max(0.05, 1.4826 * np.median(err[keep]))
        if np.array_equal(use, keep):
            break
        keep = use
    r2 = 1 - np.mean(err**2) / np.var(y)
    if not r2 >= 0.8:
        raise ValueError("axis unsupported")
    n = unit(coef[:3])
    print("nose", np.round(n, 6), "R2", round(r2, 5))
    return n


def turn(h, start, end):
    return (mean_angle(h, end, 5) - mean_angle(h, start, 5) + 180) % 360 - 180


def ramp_check():
    ticks = np.arange(-60, 41)
    for rate in [0, 2, 5, 10]:
        delays = []
        for start in range(-20, 21):
            for sign in (-1, 1):
                h = np.radians(sign * rate * np.maximum(ticks - start, 0) / 10)
                hit = next((t for t in range(-30, 41) if abs(turn(h, t + 50, t + 60)) >= 1), None)
                if hit is not None:
                    delays.append(hit - start)
        assert (len(delays) == 82 and min(delays) >= 0) if rate else not delays
        print("ramp", rate, "delay ticks", dict(Counter(delays)))


def score(rows, data, lags, n, base, shift=0, tag=False, quiet=False):
    a = unit(data["A"])
    m = data["M"]
    north = unit(m - (a * m).sum(axis=1, keepdims=True) * a)
    direction = np.array([1.0, 0.0, 0.0]) if tag else n
    h = np.arctan2(np.cross(a, north) @ direction, north @ direction)
    counts, cases = Counter(), []
    past = sorted(
        (b.tick + 10, b.line, lags[b][1]) for b in rows if b.wearer and lags[b][1] is not None
    )
    for r in rows:
        if r.wearer:
            continue
        i, j = r.tick - 1 + shift, r.tick + 10 + shift
        status, d, _ = lags[r]
        previous = [v for tick, _, v in past if tick / 10 < r.time]
        if r.line in (52, 129) or not 3310 < r.time < 26730:
            counts["range/marks"] += 1
            continue
        if d is None or len(previous) < 5:
            counts[status if d is None else "anchors"] += 1
            continue
        delta = d - np.median(previous[-5:])
        q = delta + base * n[1]
        k = unit(np.cross(a[i], n))[1]
        if (
            abs(delta) <= 4
            or abs(q) > abs(base) + 1.5
            or not abs(q) > abs(base) * np.sqrt(max(0, 1 - k * k)) + 1.5
            or not k
        ):
            counts["geometry"] += 1
            continue
        side = int(np.sign(q * k / base))
        prior, recent = turn(h, i - 10, i), turn(h, j - 10, j)
        if (
            not np.isfinite([prior, recent]).all()
            or not (abs(a[[i, j]] @ direction) < np.sin(np.pi / 3)).all()
        ):
            counts["orientation"] += 1
            continue
        if abs(prior) < 1:
            counts["not turning"] += 1
            continue
        counts["issued"] += 1
        cases.append((r.line, r.rec, side, prior, recent, turn(h, j, j + 50), turn(h, j, j + 100)))
    if quiet:
        return [(c[0], *c[2:5]) for c in cases]
    assert sum(counts.values()) == 110
    print("scenario", base, shift, "tag" if tag else "nose", dict(counts))
    for horizon, target in [(5, 5), (10, 6)]:
        for omit in [None] + sorted({c[1] for c in cases}):
            sample = [c for c in cases if c[1] != omit and np.isfinite(c[target])]
            hits = np.zeros(5)
            for c in sample:
                s, p, u, f, g = c[2:]
                y = f if horizon == 5 else g
                hits += (1 + np.sign([s * y, -s * y, p * y, u * y, s * p])) / 2
            print(horizon, "omit", omit, len(sample), hits)
    if abs(base) == 20 and not shift and not tag:
        for line, rec, s, *v in cases:
            print(line, rec, s, *(round(float(x), 2) for x in v))
    return {c[0]: c[2] for c in cases}


def check_cutoffs(rows, data, lags, n):
    # Change every motion sample and remove every acoustic estimate after
    # issue. The outcome beginning just after issue must not alter a call.
    for base in (20, -20):
        decisions = score(rows, data, lags, n, base, quiet=True)
        for expected in decisions:
            r = next(r for r in rows if r.line == expected[0])
            past = [v for v in rows if v.tick <= r.tick]
            end = r.tick + 11
            changed = {k: data[k][: end + 101].copy() for k in ("A", "M")}
            for v in changed.values():
                v[end:] = [1.0, 2.0, 3.0] if v is changed["A"] else [-1.0, 1.0, 0.0]
            actual = score(past, changed, lags, n, base, quiet=True)
            assert expected in actual
        print("unchanged prefix decisions", base, len(decisions))


def main(root):
    mat = verify(root)
    data = {
        k: v.squeeze().astype(float)
        for k, v in loadmat(
            mat, variable_names=["A", "M", "Aw", "Mw", "p", "pitch", "head", "fs"]
        ).items()
        if not k.startswith("_")
    }
    assert data["fs"] == 10
    rows = audio.marks(root, {"sw061b"})["sw061b"]
    replay(root, rows, data)
    ramp_check()
    n = axis(data)
    read = audio.prefix_reader(root, rows)
    lags = {r: read(r, r.tick + 10) for r in rows}
    for wearer in (False, True):
        print("wearer", wearer, Counter(v[0] for r, v in lags.items() if r.wearer == wearer))
    check_cutoffs(rows, data, lags, n)
    for base in (20, 17, 25):
        pos = score(rows, data, lags, n, base)
        neg = score(rows, data, lags, n, -base)
        shared = sorted(pos.keys() & neg.keys())
        print("shared", shared, "opposite", [i for i in shared if pos[i] != neg[i]])
    for shift in (-5, 5):
        score(rows, data, lags, n, 20, shift)
    score(rows, data, lags, n, 20, tag=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
