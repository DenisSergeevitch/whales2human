"""Course and formation of the sperm whales recorded at AUTEC, Bahamas, on 25 March 2002.

    python3 -I bahamas.py AUDIO_FOLDER

AUDIO_FOLDER holds the 24 files 3M_ch4..6 and 3S_ch4..6, minutes 35-55, of the 2005 Monaco workshop."""
import itertools
import sys

import numpy as np
import scipy.io.wavfile as wavfile
import scipy.signal as signal
from scipy.optimize import linear_sum_assignment, minimize

# metres, from the workshop overview. Hydrophone D recorded 63 clicks in 20 minutes and is left out.
PLACE = np.array([(18501.34, 9494.38, -1687.63), (10447.48, 4244.37, -1677.27), (14119.88, 3034.43, -1627.08),
                  (12557.48, 7471.71, -1670.99), (17691.59, 1975.28, -1633.92)])
CHANNEL = ["3M_ch4", "3M_ch5", "3M_ch6", "3S_ch5", "3S_ch6"]
LATE = np.array([1.4987, 1.4987, 1.4987, 0, 0])  # published clock offset of the first recorder, s
GRID_SPEED, SPEED = 1505.0, 1495.0  # m/s. The second gave the best agreement of arrival times out of 1485 to 1525
PAIRS = list(itertools.combinations(range(5), 2))
STEP, WINDOW, LAG, BIN = 20, 30, 6.0, 0.01


def clicks(folder, name):
    x = np.concatenate([wavfile.read(f"{folder}/{name}_{p}.wav")[1] for p in ("35-40", "40-45", "45-50", "50-55")])
    fs = 48000
    y = signal.sosfiltfilt(signal.butter(4, [3000, 15000], "band", fs=fs, output="sos"), x.astype(np.float32))
    e = signal.sosfiltfilt(signal.butter(2, 400, fs=fs, output="sos"), y ** 2)
    n = len(e) // fs
    noise = np.repeat(np.median(e[:n * fs].reshape(n, fs), 1), fs)
    noise = np.r_[noise, np.full(len(e) - len(noise), noise[-1])]
    level = 10 * np.log10(np.maximum(e, 1e-9) / np.maximum(noise, 1e-9))
    return signal.find_peaks(level, height=10, distance=int(0.02 * fs))[0] / fs


def grid():
    axes = np.arange(8000, 21001, 100), np.arange(-1000, 12501, 100), np.array([-400, -800, -1200])
    g = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3).astype(float)
    return g, np.linalg.norm(g[:, None] - PLACE[None], axis=2) / GRID_SPEED


def agreement(times, start, delay):
    """for every grid point, how well the arrival differences of all hydrophone pairs meet there"""
    total = np.zeros(len(delay))
    for i, j in PAIRS:
        a = times[i][(times[i] >= start) & (times[i] < start + WINDOW)]
        b = times[j][(times[j] >= start - LAG) & (times[j] < start + WINDOW + LAG)]
        d = (b[None] - a[:, None]).ravel()
        h = np.histogram(d[abs(d) < LAG], np.arange(-LAG, LAG + BIN / 2, BIN))[0].astype(float)
        h = np.convolve(h, [0.5, 1, 1, 0.5], "same")
        z = np.clip((h - h.mean()) / (h.std() + 1e-9), -1, 12)
        k = ((delay[:, j] - delay[:, i] + LAG) / BIN).astype(int)
        ok = (k >= 0) & (k < len(z))
        s = np.full(len(delay), -1.0)
        s[ok] = z[k[ok]]
        total += s
    return total


def peaks(times, points, delay):
    out = []
    for start in range(0, 1200 - WINDOW + 1, STEP):
        s, rows = agreement(times, start, delay), []
        for _ in range(25):
            k = s.argmax()
            rows.append((s[k], *points[k]))
            s[np.hypot(*(points[:, :2] - points[k, :2]).T) < 250] = -99
        out.append(np.array(rows))
    return out


def chains(found, count, floor=16.0):
    """best chains of peaks, at most 3 m/s and six steps apart"""
    found, out = [p.copy() for p in found], []
    for _ in range(count):
        best, back = [], []
        for i, p in enumerate(found):
            own = p[:, 0] - floor
            b, link = own.copy(), [(-1, -1)] * len(p)
            for g in range(1, min(6, i) + 1):
                q = found[i - g]
                d = np.hypot(p[:, None, 1] - q[None, :, 1], p[:, None, 2] - q[None, :, 2])
                s = np.where(d <= 3.0 * STEP * g + 110, best[i - g][None] - 3 * (g - 1) - d / 100 / g, -1e9)
                j = s.argmax(1)
                m = s[np.arange(len(p)), j]
                for a in np.flatnonzero(own + m > b):
                    b[a], link[a] = own[a] + m[a], (i - g, j[a])
            best.append(b)
            back.append(link)
        i = max(range(len(found)), key=lambda q: best[q].max())
        a = best[i].argmax()
        score, path = best[i][a], []
        while i >= 0:
            path.append((i * STEP + WINDOW / 2, *found[i][a]))
            step = back[i][a]
            found[i][a, 0] = -50
            i, a = step
        out.append((score, np.array(path[::-1])))
        for t, _, x, y, _ in path:
            q = found[int((t - WINDOW / 2) / STEP)]
            q[np.hypot(q[:, 1] - x, q[:, 2] - y) < 300, 0] = -50
    return out


def refine(times, t, place, half=None):
    d = np.linalg.norm(PLACE - place, axis=1) / GRID_SPEED
    near = []
    for i, j in PAIRS:
        a = times[i][(times[i] >= t - WINDOW / 2) & (times[i] < t + WINDOW / 2)]
        a = a if half is None else a[half::2]
        b = times[j][(times[j] >= t - WINDOW / 2 - 7) & (times[j] < t + WINDOW / 2 + 7)]
        q = (b[None] - a[:, None]).ravel()
        near.append((i, j, q[abs(q - (d[j] - d[i])) < 0.12]))

    def cost(v, s):
        d = np.sqrt(((PLACE - v) ** 2).sum(1)) / SPEED
        k = sum(np.sqrt(1 + np.exp(-0.5 * ((q - (d[j] - d[i])) / s) ** 2).sum()) - 1 for i, j, q in near if len(q))
        return -k + max(0, v[2] + 20) / 20 + max(0, -1600 - v[2]) / 20

    best = None
    for depth in (-300, -700, -1100):
        v = np.array([place[0], place[1], depth], float)
        for s in (0.02, 0.008, 0.004):
            simplex = v + np.array([[0, 0, 0], [60, 0, 0], [0, 60, 0], [0, 0, 150]])
            v = minimize(cost, v, args=(s,), method="Nelder-Mead", options=dict(initial_simplex=simplex, maxiter=400)).x
        k = cost(v, 0.004)
        if best is None or k < best[0]:
            best = k, v
    return best[1]


def segment(times, path):
    rows = []
    for r in path:
        v = refine(times, r[0], r[2:5])
        a, b = (refine(times, r[0], v, h) for h in (0, 1))
        rows.append((r[0], *v, np.hypot(*(a - b)[:2])))
    rows = np.array(rows)
    return rows[rows[:, 4] < 60]


def join(parts):
    """one-to-one links across gaps, least speed needed, at most 2.5 m/s"""
    n = len(parts)
    k = np.full((n, 2 * n), 3.0)
    for i, j in itertools.permutations(range(n), 2):
        gap = parts[j][0, 0] - parts[i][-1, 0]
        if gap > 0:
            v = np.hypot(*(parts[j][0, 1:3] - parts[i][-1, 1:3])) / gap
            k[i, j] = v if v <= 2.5 else 3.0
    after = {i: j for i, j in zip(*linear_sum_assignment(k)) if j < n and k[i, j] < 3}
    out = []
    for i in range(n):
        if i not in after.values():
            chain = [i]
            while chain[-1] in after:
                chain.append(after[chain[-1]])
            out.append(np.concatenate([parts[q] for q in chain]))
    return out


def score(whales, label, length):
    whales = [w for w in whales if len(w) > 5 and w[-1, 0] - w[0, 0] >= length]
    print(f"\n{label}: {len(whales)} whales")
    if len(whales) < 2:
        return
    v = np.array([[np.polyfit(w[:, 0], w[:, k], 1)[0] for k in (1, 2)] for w in whales])
    for w, c in zip(whales, v):
        print(f"  {w[0, 0]:5.0f}-{w[-1, 0]:.0f} s, {len(w)} fixes, {np.hypot(*c):.2f} m/s, course {np.degrees(np.arctan2(c[1], c[0])) % 360:.0f} deg"
              f" (from the x axis), depth {-np.median(w[:, 3]):.0f} m, odd-even clicks {np.median(w[:, 4]):.0f} m")
    pair = list(itertools.combinations(range(len(whales)), 2))
    course = np.arctan2(v[:, 1], v[:, 0])
    same = np.mean([np.cos(course[a] - course[b]) for a, b in pair])
    turn = np.random.default_rng(0).uniform(0, 2 * np.pi, (40000, len(whales)))
    chance = np.mean([np.cos(turn[:, a] - turn[:, b]) for a, b in pair], 0)
    print(f"  1 shared course, mean cos {same:+.3f}, random courses reach it with p {(chance >= same).mean():.4f}")
    ahead, line = np.arctan2(*v.mean(0)[::-1]), []
    for a, b in pair:
        for t in range(0, 1200, 60):
            q = [w[(w[:, 0] >= t) & (w[:, 0] < t + 60)] for w in (whales[a], whales[b])]
            if len(q[0]) and len(q[1]):
                d = np.median(q[1][:, 1:3], 0) - np.median(q[0][:, 1:3], 0)
                line.append((a, b, np.hypot(*d), np.arctan2(d[1], d[0])))
    line = np.array(line)
    rank = np.cos(2 * (line[:, 3] - ahead)).mean()
    chance = np.cos(2 * (line[:, 3][None] - np.linspace(0, np.pi, 361)[:, None])).mean(1)
    print(f"  2 rank, {rank:+.3f} in {len(line)} pair-minutes, random courses as low with p {(chance <= rank).mean():.3f}")
    for a, b in pair:
        m = (line[:, 0] == a) & (line[:, 1] == b)
        if m.any():
            print(f"      whales {a}, {b}: {m.sum()} min, {np.median(line[m, 2]):.0f} m apart, {np.cos(2 * (line[m, 3] - ahead)).mean():+.2f}")


def main():
    times = [clicks(sys.argv[1], c) - late for c, late in zip(CHANNEL, LATE)]
    points, delay = grid()
    rng, chance = np.random.default_rng(0), []
    for _ in range(4):
        slid = [np.sort((t + s) % 1200) for t, s in zip(times, rng.uniform(30, 1100, 5))]
        chance += [s for s, _ in chains(peaks(slid, points, delay), 3)]
    found = chains(peaks(times, points, delay), 8)
    print(f"best chain in recordings slid against each other {max(chance):.0f}. Chains found", [round(s) for s, _ in found])
    parts = [segment(times, p) for s, p in found if s >= 2 * max(chance)]
    score(parts, "chains as found, at least 10 min", 600)
    score(join(parts), "joined across gaps, at least 10 min", 600)
    score(join(parts), "joined across gaps, any length", 0)


if __name__ == "__main__":
    main()
