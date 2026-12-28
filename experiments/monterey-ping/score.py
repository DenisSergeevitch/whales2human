"""T-3374. Count low-band hits on a schedule learned in the high band."""
import hashlib
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.signal import butter, find_peaks, sosfiltfilt

HERE = Path(__file__).resolve().parent


def pick(samples, band, threshold, spacing):
    sos = butter(4, band, 'bandpass', fs=256000, output='sos')
    env = np.abs(sosfiltfilt(sos, samples)).astype('f4').reshape(-1, 256).max(axis=1)
    floor = np.median(env)
    if floor <= 0:
        raise ValueError("empty band")
    return find_peaks(env, height=threshold * float(floor), distance=spacing)[0], env


def clock(high):
    # Tenths of milliseconds. Maximizing the tuple implements the tie breaks.
    times = high[high < 30000] * 10
    if len(times) < 18:
        return len(times), None, None
    periods = np.arange(12300, 12701)[:, None]
    best = None
    for start in times:
        phase = (times - start) % periods
        error = np.minimum(phase, periods - phase)
        hits = error <= 100
        counts = hits.sum(axis=1)
        costs = (hits * error).sum(axis=1)
        i = np.lexsort((costs, -counts))[0]
        candidate = (counts[i], -costs[i], -periods[i, 0], -start)
        if best is None or candidate > best:
            best = candidate
    return best[0], -best[2], -best[3]


def windows(peaks, centers):
    # Centers in twentieths of ms to keep both half-cycle controls exact.
    marks = peaks * 20
    left = np.searchsorted(marks, centers - 400)
    right = np.searchsorted(marks, centers + 400, side='right')
    return (right > left).astype(int)


def contrast(hits):
    return (hits[:, 1] - (hits[:, 0] + hits[:, 2]) / 2).mean()


def codes(hits):
    return ''.join(map(str, hits @ [4, 2, 1]))


def alternating(high):
    phases = high[high < 30000] % 2500
    best = (0, 0, None, None)
    if len(phases) >= 18:
        errors = {a: np.abs((phases - a + 1250) % 2500 - 1250) for a in np.unique(phases)}
        for a, b in combinations(errors, 2):
            if 1000 <= b - a <= 1500:
                distances = np.minimum(errors[a], errors[b])
                hits = distances[distances <= 10]
                best = min(best, (-len(hits), hits.sum(), a, b))
    return -best[0], best[2], best[3]


def schedule(a, b):
    times = np.sort(np.r_[np.arange(a, 59301, 2500), np.arange(b, 59301, 2500)])
    return times[times >= 30700] * 20


def score(day, raw, repeat):
    words = np.frombuffer(raw, 'u1').reshape(-1, 3).astype('i4')
    pcm = words @ [1, 256, 65536]
    samples = (((pcm ^ 8388608) - 8388608) / 8388608).astype('f4')
    high, _ = pick(samples, (36000, 40000), 20, 300)
    low, env = pick(samples, (2000, 20000), 8, 40)
    n, first, second = alternating(high) if repeat else clock(high)
    print(day, len(high), len(low), (high < 30000).sum(), end=' ')
    if n < 18:
        print("skip")
        return
    equal = []
    if repeat:
        centers = schedule(first, second)[:, None] + [-12500, 0, 12500]
        rival = schedule(first, (first + 1250) % 2500)
        equal = [windows(high, rival).sum(), len(rival)]
    else:
        beats = np.arange(second, 593001, first)
        centers = 2 * beats[beats >= 307000, None] + [-first, 0, first]
    h, l = windows(high, centers), windows(low, centers)
    db = np.array([[20 * np.log10(float(env[(c-400+19)//20:(c+400)//20+1].max()))
                    for c in row] for row in centers])
    gain = np.median(db[:, 1] - db[:, [0, 2]].mean(axis=1))
    print(n, first, second, len(l), *h.sum(axis=0), *l.sum(axis=0), f"{gain:.3f}", codes(h), codes(l), *equal)
    return contrast(h), contrast(l), gain, len(l), h.sum(axis=0), l.sum(axis=0), *equal


def report(name, dates):
    groups = defaultdict(list)
    for day, row in dates.items():
        if row is not None:
            groups[day[:6]].append(row)
    print(name, "files", len(dates), "supported", sum(map(len, groups.values())), "months", len(groups))
    if len(groups) < 2:
        return 'unsupported'
    rows = [r for month in sorted(groups) for r in groups[month]]
    print("beats", sum(r[3] for r in rows), "high", *sum(r[4] for r in rows), "low", *sum(r[5] for r in rows))
    if len(rows[0]) > 6:
        print("equal spacing", sum(r[6] for r in rows), sum(r[7] for r in rows))
        if not any(r[5][1] for r in rows):
            print("upper month probability", round(1 - .05**(1/len(groups)), 4))
    months = np.array([np.mean([r[:3] for r in groups[m]], axis=0) for m in sorted(groups)])
    control, effect, gain = months.mean(axis=0)
    x = months[:, 1]
    draws = np.random.default_rng(1568).choice(x, (20000, len(x))).mean(axis=1)
    lo, hi = np.quantile(draws, [.025, .975])
    omit = (x.sum() - x) / (len(x) - 1)
    print(f"high {control:.6f} low {effect:.6f} interval {lo:.6f} {hi:.6f} "
          f"omit {omit.min():.6f} {omit.max():.6f} dB {gain:.3f}")
    if len(groups) < 5 or control < .50:
        return 'unsupported'
    if hi < .05:
        return 'fail'
    return 'pass' if effect >= .05 and lo > 0 else 'unclear'


def main(folder, repeat):
    source = 'repeat.txt' if repeat else 'dates.txt'
    manifest = 'repeat-inputs.txt' if repeat else 'inputs.txt'
    pins = [line.split() for line in (HERE / manifest).read_text().splitlines()]
    expected = [line[:8] for line in (HERE / source).read_text().splitlines() if line.endswith('.wav')]
    if [day for day, _, _ in pins] != expected or len({r[2] for r in pins}) != len(expected):
        raise ValueError("incomplete manifest or repeated sound")
    panels = {'A': {}, 'B': {}}
    fit = "phase1 phase2" if repeat else "period anchor"
    extra = " equal_hits equal_total" if repeat else ""
    print(f"date high low early_high hits {fit} beats H- H0 H+ L- L0 L+ dB high_codes low_codes{extra}")
    for day, _, digest in pins:
        raw = (folder / (day + '.pcm')).read_bytes()
        if len(raw) != 46080000 or hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError(day)
        panels['B' if day[:4] >= '2022' else 'A'][day] = score(day, raw, repeat)
    states = [report(name, dates) for name, dates in panels.items()]
    verdict = ('undecided' if 'unsupported' in states else 'retire' if 'fail' in states
               else 'retain' if states == ['pass', 'pass'] else 'undecided')
    print(*states, verdict)
    if repeat:
        for panel, year in zip(panels.values(), ('2021', '2022')):
            report(year, {d: r for d, r in panel.items() if d.startswith(year)})


if __name__ == '__main__':
    main(Path(sys.argv[1]), '--repeat' in sys.argv)
