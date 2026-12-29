"""Are there two gaps in the summer of 2018? Written by a second agent. It made these checks before it saw the first
program's answers, and put them together in this file afterwards, so that others can repeat them.
    python3 second_two_gaps.py pulses PIECES SAVED.npz            # 4 processes, some minutes
    python3 second_two_gaps.py tell PIECES.csv SAVED.npz FLOOR
"""
import csv, glob, os, sys
from multiprocessing import Pool
import numpy as np
from scipy.signal import butter, hilbert, sosfiltfilt
import second_forecast as plan

BANDS = ((1200, 3700), (1200, 2400), (2400, 3700))
METHODS = "envelope of the autocorrelation", "autocorrelation of the envelope"
STARTS = [(slope, apart) for slope in (0.0, -3.0, -4.7, -8.0, 3.0) for apart in (3.0, 6.0, 10.0)]

def autocorrelation(x):
    return np.fft.irfft(np.abs(np.fft.rfft(x, 1024)) ** 2, 1024 * 8)[:, :1000]

def highest(curve):
    """Place in ms of the highest point from 2.8 to 6.6 ms, nan at the ends."""
    at = 180 + np.argmax(curve[:, 180:423], axis=1)
    return np.where((at == 180) | (at == 422), np.nan, at / 64)

def collect(path):
    """Of a recording with a row: time and gap of each double pulse, and its gap by the envelope alone in each band."""
    import soundfile
    sound = soundfile.read(path)[0]
    x, top, _ = plan.pulses(sound)
    gap = plan.gaps(x, top)
    top, gap = top[np.isfinite(gap)], gap[np.isfinite(gap)]
    if plan.longest_row(top / plan.RATE) < 12:
        return None
    shape = np.concatenate([np.hanning(16)[:8], np.ones(196), np.hanning(32)[16:]])
    cut, columns = top[:, None] + np.arange(-80, 140), [top / plan.RATE, gap]
    for band in BANDS:
        y = sosfiltfilt(butter(4, band, "band", fs=plan.RATE, output="sos"), sound)
        columns.append(highest(np.abs(hilbert(autocorrelation(y[cut] * shape), axis=1))))
        env = np.abs(hilbert(y))[cut] * shape
        columns.append(highest(autocorrelation(env - env.mean(1, keepdims=True))))
    return os.path.basename(path).split(".")[1], np.stack(columns, 1)

def two_lines(temp, y, starts):
    """Mixture of two lines with free slopes: log likelihood, level at 11 C and slope of each, the lower line first."""
    x, best = np.stack([np.ones(len(y)), temp - 11], 1), None
    for slope, apart in starts:
        middle, old = np.median(y - slope * x[:, 1]), -np.inf
        b, s, p = np.array([[middle - apart / 2, slope], [middle + apart / 2, slope]]), np.full(2, 2.0), np.full(2, 0.5)
        for turn in range(600):
            left = y[:, None] - x @ b.T
            each = p * np.exp(-0.5 * (left / s) ** 2) / (s * np.sqrt(2 * np.pi))
            fit = np.log(each.sum(1)).sum()
            if fit - old < 1e-7 and turn > 20:
                break
            share, old = each / each.sum(1, keepdims=True), fit
            for k in (0, 1):
                b[k] = np.linalg.solve((x * share[:, k:k + 1]).T @ x, x.T @ (share[:, k] * y))
                s[k] = max(np.sqrt(share[:, k] @ (y - x @ b[k]) ** 2 / share[:, k].sum()), 0.4)
            p = share.mean(0)
        best = (fit, b[np.argsort(b[:, 0])]) if best is None or fit > best[0] else best
    return best

def valley(rest):
    """Deepest valley between two tops of the curve smoothed over 1%, as a part of the lower top; 1 if there is none."""
    grid = np.arange(rest.min() - 3, rest.max() + 3, 0.1)
    d = np.exp(-0.5 * (grid[:, None] - rest) ** 2).sum(1)
    tops = [k for k in range(1, len(d) - 1) if d[k - 1] < d[k] >= d[k + 1] and d[k] > 0.15 * d.max()]
    return min([d[a:b + 1].min() / min(d[a], d[b]) for a in tops for b in tops if a < b], default=1.0)

def one_heap(rest, night, rng, trials):
    """Valleys of made-up single heaps with the same scatter inside nights, between nights and from day to day."""
    nights, i, count = np.unique(night, return_inverse=True, return_counts=True)
    mean = np.bincount(i, rest) / count
    inside = ((rest - mean[i]) ** 2).sum() / (len(rest) - len(nights))
    between = (count * (mean - rest.mean()) ** 2).sum() - (len(nights) - 1) * inside
    between = max(between, 1e-9) / (len(rest) - (count ** 2).sum() / len(rest))
    off, follow, out = mean - mean.mean(), np.flatnonzero(np.diff(nights) == 1), []
    keep = np.clip((off[follow] * off[follow + 1]).mean() / between, 0, 0.95)
    for _ in range(trials):
        level = rng.normal(size=nights.max() + 1)
        for q in range(1, len(level)):
            level[q] = keep * level[q - 1] + np.sqrt(1 - keep ** 2) * level[q]
        out.append(valley(between ** 0.5 * level[nights][i] + inside ** 0.5 * rng.normal(size=len(rest))))
    return np.array(out)

def row(t):
    """Members of the longest row and its steps, by the rule of the plan."""
    size, best = {}, (0, None)
    for j in range(len(t)):
        for i in [i for i in range(j) if t[j] - t[i] <= 6.2]:
            for k in [k for k in (1, 2) if 1.4 <= (t[j] - t[i]) / k <= 3.1]:
                step, found = (t[j] - t[i]) / k, (2, None)
                for h in [h for h in range(i) if t[i] - t[h] <= 6.2]:
                    for q in (1, 2):
                        if (i, h, q) in size and k + q < 4 and abs(step - (t[i] - t[h]) / q) < 0.12 * step:
                            found = max(found, (size[i, h, q][0] + 1, (i, h, q)), key=lambda f: f[0])
                size[j, i, k] = found
                best = max(best, (found[0], (j, i, k)), key=lambda f: f[0])
    key, members, steps = best[1], [], []
    while key:
        members, steps = members + [key[0]], steps + [(t[key[0]] - t[key[1]]) / key[2]]
        last, key = key[1], size[key][1]
    return (np.array((members + [last])[::-1]), np.median(steps)) if members else (np.zeros(0, int), 0)

def close(a, b):
    return ((np.abs(a[:, None] - b) >= 0.02) & (np.abs(a[:, None] - b) < 1.2)).sum()

def tell(table, saved, folder):
    with open(table) as f:
        rows = list(csv.DictReader(f))
    _, y, temp, night, _ = plan.pieces(rows, folder, "VAC2018-506")
    names, y = [r["recording"] for r in rows if int(r["row"]) >= 12], 100 * (y - np.log(plan.LEVEL))
    data, rest, rng = dict(np.load(saved)), y + 4.7 * (temp - 11), np.random.default_rng(7)
    high = rest > 2
    print(f"{len(y)} recordings with a row; parted at +2% from the foretold line: {(~high).sum()} low, "
          f"middle {np.median(rest[~high]):.2f}%, {high.sum()} high, middle {np.median(rest[high]):.2f}%")
    fit, lines = two_lines(temp, y, STARTS)
    same, drawn = sum(two_lines(temp, y, [s])[0] > fit - 0.5 for s in STARTS), []
    for _ in range(300):
        week = (night + rng.integers(7)) // 7
        k = np.concatenate([np.flatnonzero(week == w) for w in rng.choice(np.unique(week), len(np.unique(week)))])
        drawn.append(two_lines(temp[k], y[k], [(0.0, 6.0), (-4.7, 6.0), (-8.0, 4.0)])[1])
    ends = np.percentile(drawn, [2.5, 97.5], axis=0)
    print(f"\nTwo lines with free slopes, {same} of {len(STARTS)} starts end here, weeks drawn 300 times")
    for k, name in enumerate(("low", "high")):
        print(f"  {name}: {lines[k, 1]:.2f}% per degree ({ends[0, k, 1]:.2f} to {ends[1, k, 1]:.2f}), "
              f"{plan.LEVEL * np.exp(lines[k, 0] / 100):.2f} ms at 11 C")
    print(f"  apart at 11 C: {lines[1, 0] - lines[0, 0]:.2f}%")
    print("\nThe hollow: deepest valley as a part of the lower top, and single heaps with a valley as deep")
    for slope, trials in ((-4.7, 1000), (-3.5, 200), (-5.5, 200)):
        left = y - slope * (temp - 11)
        print(f"  from a line of {slope}%: {valley(left):.2f}, "
              f"{(one_heap(left, night, rng, trials) <= valley(left)).sum()} of {trials}")
    print("\nA row of each gap at once (8 pulses or more in each, 6 or more of each while both sound)")
    print("  recording         seconds  clicks low/high  step low/high  pairs under 1.2 s  by chance")
    pairs, chance, inside = 0, 0.0, np.zeros((2, 2))
    for name, degrees in zip(names, temp):
        t, gap = data[name][:, 0], 100 * np.log(data[name][:, 1] / plan.LEVEL)
        a, b = (t[np.abs(gap - line[0] - line[1] * (degrees - 11)) <= 2.2] for line in lines)
        if min(len(a), len(b)) >= 12:
            inside += [[close(c, c) / 2, len(c) * (len(c) - 1) / 297 * 1.18] for c in (a, b)]
        (in_a, step_a), (in_b, step_b) = row(a), row(b)
        if min(len(in_a), len(in_b)) < 8:
            continue
        a, b = a[in_a], b[in_b]
        start, end = max(a[0], b[0]), min(a[-1], b[-1])
        a, b = (c[(c >= start) & (c <= end)] for c in (a, b))
        if min(len(a), len(b)) >= 6:
            turned = [close(a, start + (b - start + q) % (end - start + 1)) for q in rng.uniform(0, end - start, 200)]
            pairs, chance = pairs + close(a, b), chance + np.mean(turned)
            print(f"  {name}  {end - start:7.0f}  {len(a):8d} / {len(b):<4d}  {step_a:6.2f} / {step_b:.2f}"
                  f"  {close(a, b):17d}  {np.mean(turned):9.1f}")
    print(f"  together: {pairs} pairs, by chance {chance:.0f}. Within one gap, as a part of chance: "
          f"low {inside[0, 0] / inside[0, 1]:.2f}, high {inside[1, 0] / inside[1, 1]:.2f}")
    print("\nDistance of the two groups by the envelope alone")
    print("  band             method                           apart  same side  valley")
    for k in range(6):
        gap = np.array([np.nanmedian(data[name][:, 2 + k]) for name in names])
        left = 100 * np.log(gap / plan.LEVEL) + 4.7 * (temp - 11)
        middles = np.median(left[~high]), np.median(left[high])
        side = 100 * np.mean((left > np.mean(middles)) == high)
        print("  {} to {} Hz ".format(*BANDS[k // 2]), METHODS[k % 2],
              f" {middles[1] - middles[0]:.2f}%  {side:8.1f}%  {valley(left):6.2f}")

if __name__ == "__main__":
    if sys.argv[1] == "pulses":
        with Pool(4) as pool:
            found = pool.map(collect, sorted(glob.glob(os.path.join(sys.argv[2], "*.flac"))), chunksize=8)
        np.savez(sys.argv[3], **dict(filter(None, found)))
    else:
        tell(*sys.argv[2:5])
