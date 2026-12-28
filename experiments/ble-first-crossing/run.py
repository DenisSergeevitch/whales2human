"""Compare arrival rules on injected signals and unlabelled ADEON backgrounds."""
from collections import defaultdict
from hashlib import sha256
from math import sqrt
from pathlib import Path
import sys

import numpy as np
from scipy.signal import butter, sosfiltfilt
import soundfile as sf

RATE = 16000
BAND = butter(4, (2000, 7400), btype="bandpass", fs=RATE, output="sos")
CONDS = ("direct", "same", "different", "recorded")
RULES = ("first", "peak", "wave", "zero", "zero3", "exact", "exact3")
ZERO = ((-1.5, 1.5),)


def files(folder):
    lines = Path(__file__).with_name("plan.md").read_text(encoding="utf8").splitlines()
    pins = [line.split() for line in lines if line.startswith("AMAR")]
    assert len(pins) == len(set(k for k, _ in pins)) == 16
    for name, digest in pins:
        path = folder / name
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("wrong recording version")
        yield path


def blocks(path):
    with sf.SoundFile(path) as f:
        assert f.samplerate == RATE and f.channels == 4
        for second in range(210, 306, 5):
            f.seek(second * RATE)
            y = f.read(RATE, dtype="float64")
            assert y.shape == (RATE, 4)
            x = sosfiltfilt(BAND, y.T)
            scale = np.median(abs(x - np.median(x, axis=1, keepdims=True)), axis=1) / .67449
            assert np.isfinite(x).all() and (scale > 0).all()
            yield x / scale[:, None]


def draw(rng):
    z = rng.standard_normal(4)
    z[1:] -= z[1:].mean()
    return z / np.linalg.norm(z) * [5, 4, 4, 4]


def pulse(delay):
    t = np.arange(RATE) - 8000 - delay[:, None]
    return np.exp(-t*t/32) * np.cos(2*np.pi * 4300 * t / RATE)


def windows(times, h):
    if np.ptp(times) > 8:
        return ()
    x = np.insert(times - times[0], h, 0.)

    def cost(v):
        x[h] = v
        m = x[1:].mean()
        return ((x[0]-m)/5)**2 + np.sum(((x[1:]-m)/4)**2) - 1

    c, pos, neg = cost(0.), cost(1.), cost(-1.)
    a, b = (pos+neg)/2-c, (pos-neg)/2
    d = b*b - 4*a*c
    if d < -1e-12:
        return ()
    half = sqrt(max(d, 0.)) / (2*a)
    lo, hi = -b/(2*a)-half, -b/(2*a)+half
    if hi-lo <= 3:
        return ((lo-1.5, hi+1.5),)
    return ((lo-1.5, lo+1.5), (hi-1.5, hi+1.5))


def forecast(visible, h, injected):
    """Only the three visible channels participate, ordered by original index."""
    ref = visible[0]
    p = 128 + np.argmax(abs(ref[128:15872]))
    if abs(ref[p]) < 10 or (injected and abs(p-8000) > 48):
        return None, [()] * 5, False
    patch = visible[:, p-48:p+49]
    mask = abs(patch) >= 5
    if not mask.any(axis=1).all():
        return p, [(), (), (), ZERO, ()], False
    first = windows(mask.argmax(axis=1).astype(float), h)
    peak = windows(abs(patch).argmax(axis=1).astype(float), h)
    # Row i covers [p - 48 + i - 8, p + 48 + i - 8].
    frames = np.lib.stride_tricks.sliding_window_view(visible[1:, p-56:p+57], 97, axis=-1)
    denom = np.linalg.norm(frames, axis=-1)*np.linalg.norm(patch[0])
    scores = np.divide(frames @ patch[0], denom, where=denom > 0, out=np.zeros_like(denom))
    shift = np.r_[0., scores.argmax(axis=1)-8]
    wave = windows(shift, h) if min(scores.max(axis=1)) >= .50 else ()
    return p, [first, peak, wave, ZERO, ZERO], True


def center(channel, p):
    arr = channel[p-48:p+49]
    weights = np.where(abs(arr) >= 5, arr**2, 0.)
    if weights.sum() > 0:
        return weights @ np.arange(-48, 49) / weights.sum()


def score(intervals, target):
    if not intervals:
        return (0, 1, 0, 1.25)
    hit, shifted = [int(any(a <= t <= b for a, b in intervals)) for t in (target, target+12)]
    length = sum(b-a for a, b in intervals)
    return hit, 0, shifted, 1-hit+(length+len(intervals)-1)/16


def trials(recorded, d, s):
    direct = recorded + 18*pulse(d)
    for cond, x in enumerate((direct, direct-27*pulse(24+d), direct-27*pulse(24+s), recorded)):
        for h in range(4):
            keep = np.arange(4) != h
            p, forecasts, accepted = forecast(x[keep], h, cond < 3)
            if cond < 3:
                truth = windows(d[keep], h)
                forecasts += [truth, truth if accepted else ()]
                target = d[h]-d[keep][0]
                state = 0 if p is None else (1 if not accepted else 2)
            elif p is None:
                yield cond, h, 0, None
                continue
            else:
                hidden = center(x[h], p)
                if hidden is None:
                    yield cond, h, 1, None
                    continue
                target = hidden-center(x[keep][0], p)
                state = 2 if accepted else 3
            yield cond, h, state, [score(f, target) for f in forecasts]


def report(total, valid, status):
    # File, scene, omission, rule, metric.
    assert np.all(status.sum(axis=-1) == 20)
    assert np.all(valid[:, :3] == 20)
    print("A file has 20 blocks. Each date and device has 4 files.")
    print("method fields: hits/abstentions/shifted hits/loss, - if no targets")
    print("scene day recorder hidden n ref_miss secondary_miss visible_miss", *RULES)
    days = np.tile(np.repeat([11, 12], 4), 2)
    recorders = np.repeat([384, 705], 8)
    tests = defaultdict(list)

    def means(idx, c):
        return total[idx, c].sum(axis=0)[:, :, -1] / valid[idx, c].sum(axis=0)[:, None]

    for c, name in enumerate(CONDS):
        nr = 5 if c == 3 else 7
        for day in (11, 12):
            same_day = days == day
            for dev in (384, 705):
                idx = same_day & (recorders == dev)
                for h in range(4):
                    n = valid[idx, c, h].sum()
                    misses = status[idx, c, h].sum(axis=0)
                    data = total[idx, c, h].sum(axis=0)[:nr]
                    print(name, day, dev, h+1, n, *misses[[0, 1, 3]],
                          *(f"{int(a)}/{int(b)}/{int(d)}/{e/n:.6f}" if n else "-"
                            for a, b, d, e in data))
                    if c == 3:
                        tests["recorded_count"].append(n)
                        if n:
                            tests["recorded_gain"].extend((data[1:4, -1]-data[0, -1])/n)
                if c == 2:
                    m = means(idx, c).mean(axis=0)
                    tests["device_gain"].extend(m[1:4]-m[0])
            if c == 0:
                tests["wave_direct"].append(total[same_day, c, :, 2, 0].sum()/valid[same_day, c].sum())
            if c < 3:
                m = means(same_day, c)
                k = 4 if c == 2 else 3
                tests[name+"_gain"].extend((m[:, 1:k]-m[:, :1]).ravel())

    for c, name in enumerate(CONDS):
        n = valid[:, c].sum()
        print("pooled", name, n)
        for rule, (hit, abstain, shift, loss) in zip(RULES, total[:, c].sum(axis=(0, 1))):
            if c != 3 or rule not in ("exact", "exact3"):
                print(rule, int(hit), int(abstain), int(shift), f"{loss/n:.6f}" if n else "-")
    for day in (11, 12):
        for c in range(3):
            print("day loss", day, CONDS[c], *(f"{x:.6f}" for x in means(days == day, c).mean(axis=0)))
    for j, rule in enumerate(RULES[1:4], 1):
        values = []
        for skip in range(16):
            m = means(np.arange(16) != skip, 2).mean(axis=0)
            values.append(m[j]-m[0])
        print("leave one different vs", rule, f"{min(values):.6f}", f"{max(values):.6f}")
    for key, x in tests.items():
        print(key, "min max", f"{min(x):.6f}", f"{max(x):.6f}")
    oracle = total[:, :3, :, 5].sum(axis=(0, 1, 2))
    calibration = (oracle[0] == valid[:, :3].sum() and oracle[2] == 0 and min(tests["wave_direct"]) >= .75)
    wins = (min(tests["different_gain"]) >= .05 and min(tests["device_gain"]) > 0 and
            min(tests["direct_gain"] + tests["same_gain"]) >= -.05)
    field = min(tests["recorded_count"]) >= 10 and min(tests["recorded_gain"]) > 0
    print("calibration injection field recommend", calibration, wins, field, calibration and wins and field)


def main(audio):
    rng = np.random.default_rng(112000)
    total = np.zeros((16, 4, 4, len(RULES), 4))
    valid = np.zeros(total.shape[:3], int)
    status = np.zeros((*valid.shape, 4), int)
    for i, path in enumerate(files(audio)):
        assert path.name.startswith(("AMAR384", "AMAR705")[i//8]+".201911"+str(11+i//4 % 2))
        for y in blocks(path):
            for c, h, state, scores in trials(y, draw(rng), draw(rng)):
                status[i, c, h, state] += 1
                if scores is not None:
                    valid[i, c, h] += 1
                    total[i, c, h, :len(scores)] += scores
    report(total, valid, status)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("input verification requires assertions")
    main(Path(sys.argv[1]))
