"""T-2414. Replay the Bahamas chains and issue separate, minute-local forecasts."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import re
import sys

import numpy as np
from scipy import signal
from scipy.io import wavfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "adeon"))
import bahamas as array


def inputs(folder):
    # Read the existing six pins without importing the unrelated movie decoder.
    text = (HERE / "bahamas_echo.py").read_text(encoding="utf-8")
    pins = dict(re.findall(r'"(\w+\.txt)": "([a-f0-9]{64})"', text))
    for line in (HERE / "adeon/bahamas.sha256").read_text().splitlines():
        digest, name = line.split()
        pins[name] = digest
    if len(pins) != 30:
        raise ValueError("Expected 24 WAV and six text pins")
    for name, digest in pins.items():
        if sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Checksum mismatch for {name}")
    h = np.loadtxt(folder / "hydgeom.txt", comments=";", skiprows=1, usecols=(1, 2, 3))
    np.testing.assert_array_equal(h, array.PLACE[[0, 1, 2, 4]])
    # Absence is distinct from a coordinate at zero.
    labels = np.full((1200, 5, 3), np.nan)
    for k in range(5):
        t, x, y, z = np.loadtxt(folder / f"autec{k+1}.txt").T
        if not (0 <= t[0] <= t[-1] < 1200 and np.all(np.diff(t) == 1) and np.all(t % 1 == 0)):
            raise ValueError(f"Invalid track clock {k+1}")
        labels[t.astype(int), k] = np.column_stack((x, y, z))
    return labels


def paths(folder, grid):
    """Replay #1254 up to joining. Keep the provenance of every retained part."""
    times = [array.clicks(folder, c) - late for c, late in zip(array.CHANNEL, array.LATE)]
    rng = np.random.default_rng(0)
    chance = []
    for _ in range(4):
        slid = [np.sort((t + s) % 1200) for t, s in zip(times, rng.uniform(30, 1100, 5))]
        chance.extend(score for score, _ in array.chains(array.peaks(slid, *grid), 3))
    found = array.chains(array.peaks(times, *grid), 8)
    print("slide max", round(max(chance), 2), "scores", [round(float(s), 2) for s, _ in found])
    return [array.segment(times, p) for s, p in found if s >= 2 * max(chance)]


def minute_clicks(folder, name, minute):
    block = 35 + (minute // 5) * 5
    fs, samples = wavfile.read(folder / f"{name}_{block}-{block+5}.wav", mmap=True)
    if fs != 48000 or samples.shape != (300 * fs,):
        raise ValueError("Expected five minutes of mono at 48 kHz")
    start = (minute % 5) * 60 * fs
    x = samples[start:start+60*fs].astype(np.float32)
    y = signal.sosfiltfilt(signal.butter(4, [3000, 15000], "band", fs=fs, output="sos"), x)
    e = signal.sosfiltfilt(signal.butter(2, 400, fs=fs, output="sos"), y ** 2)
    noise = np.repeat(np.median(e.reshape(60, fs), 1), fs)
    level = 10 * np.log10(np.maximum(e, 1e-9) / np.maximum(noise, 1e-9))
    return signal.find_peaks(level, height=10, distance=int(.02 * fs))[0] / fs


def minutes(folder, grid):
    points, delay = grid
    out = []
    maxima = 0
    for minute in range(20):
        times = [minute_clicks(folder, c, minute) - late
                 for c, late in zip(array.CHANNEL, array.LATE)]
        s = array.agreement(times, 15, delay)
        peaks = []
        for _ in range(25):
            k = s.argmax()
            if s[k] < 16:
                break
            peaks.append((30, s[k], *points[k]))
            s[np.hypot(*(points[:, :2] - points[k, :2]).T) < 250] = -99
        fixes = array.segment(times, peaks)[:, 1:3] if peaks else np.empty((0, 2))
        maxima += len(peaks)
        out.append(fixes)
    print("20 minutes, maxima, fixes", maxima, sum(map(len, out)))
    return out


def links(a, b, radius):
    """Require exactly one candidate in each direction, allowing missing rows."""
    close = np.linalg.norm(a[:, None] - b, axis=2) <= radius
    i, j = np.nonzero(close & (close.sum(1)[:, None] == 1) & (close.sum(0) == 1))
    return dict(zip(i.tolist(), j.tolist()))


def compare(parts, labels):
    # The extra column survives joining but doesn't enter its cost.
    tagged = [np.column_stack((p, np.full(len(p), k))) for k, p in enumerate(parts)]
    groups = array.join(tagged)
    long = [p for p in groups if len(p) >= 6 and p[-1, 0] - p[0, 0] >= 600]
    membership = [list(dict.fromkeys(p[:, -1].astype(int).tolist())) for p in long]
    ids = [k for g in membership for k in g]
    fixes = np.concatenate(tagged)
    frames = {t: fixes[fixes[:, 0] == t] for t in np.unique(fixes[:, 0]).astype(int)}
    print("long tracks by part (zero-based)", membership)
    print("all fixes, long fixes", len(fixes), sum(map(len, long)))

    def counts(radius, offset=0):
        table = np.zeros((len(parts), 5), dtype=int)
        for t, rows in frames.items():
            match = links(rows[:, 1:3], labels[(t + offset) % 1200, :, :2], radius)
            for i, j in match.items():
                table[int(rows[i, -1]), j] += 1
        return table

    tally = counts(150)
    for k, (p, row) in enumerate(zip(parts, tally)):
        print("part, fixes, matches to labels 1-5, misses", k, len(p), row, len(p) - row.sum())
    good = (tally >= 3) & (3*tally >= 2*np.array(list(map(len, parts)))[:, None])
    common = [np.flatnonzero(good[g].all(0)).tolist() for g in membership]
    print("common labels per long track (one-based)", [[i+1 for i in g] for g in common])
    totals = [int(counts(150, t)[ids].sum()) for t in range(0, 1200, 60)]
    print("matched long fixes, shifts 0 to 1140", totals)
    print("matched long fixes at 75, 300 m", counts(75)[ids].sum(), counts(300)[ids].sum())
    print("trio corroborated", len(long) == 3 and len({g[0] for g in common if g}) == 3
          and totals[0] > max(totals[1:]))

    # After scoring, locate the misses within each long track and check how
    # often the independent series is linear in the gap that was joined.
    for p, group, target in zip(long, membership, common):
        if not target:
            continue
        k = target[0]
        distance = np.linalg.norm(p[:, 1:3] - labels[p[:, 0].astype(int), k, :2], axis=1)
        print("part(s), absent label, outside radius in m",
              group, int(np.isnan(distance).sum()), distance[distance > 150].round(1).tolist())
        for i, j in zip(group, group[1:]):
            start, end = int(parts[i][-1, 0]), int(parts[j][0, 0])
            change = np.linalg.norm(np.diff(labels[start:end+1, k], n=2, axis=0), axis=1)
            print("joined gap in s, linear / interior", end-start, (change < .01).sum(), len(change))


def predict(past, now):
    """Return all forecasts before looking at follow-up or other annotations."""
    back = links(now, past, 300)
    trials = []
    if len(back) < 3:
        return back, trials
    for b in back:
        others = [k for k in back if k != b]
        distance = np.linalg.norm(now - now[b], axis=1)
        a = min(others, key=lambda k: (distance[k], k))
        c = min((k for k in others if k != a), key=lambda k: (-distance[k], k))
        trio = b, a, c
        if any(min(np.linalg.norm(now[i] - now[j]), np.linalg.norm(past[back[i]] - past[back[j]])) < 600
               for i, j in combinations(trio, 2)):
            continue
        own, near, far = (now[k] - past[back[k]] for k in trio)
        trials.append((trio, np.array([own, (own + near)/2, (own + far)/2])))
    return back, trials


def forecast(frames, labels):
    count = Counter()
    scores = []
    for m in range(1, 19):
        past, now, after = frames[m-1:m+2]
        back, trials = predict(past, now)
        count["current"] += len(now)
        count["linked"] += len(back)
        count["three or more"] += len(back) if len(back) >= 3 else 0
        count["issued"] += len(trials)
        follow = links(now, after, 300)
        old, current, future = [links(frames[i], labels[60*i + 30, :, :2], 150) for i in (m-1, m, m+1)]
        for trio, estimates in trials:
            b, a, c = trio
            seen = {k for k in trio if k in current and old.get(back[k]) == current[k]}
            count["all three earlier labels"] += len(seen) == 3
            if b not in follow:
                count["missing follow-up"] += 1
                continue
            # A reciprocal unique match makes the three current labels distinct.
            target_ok = b in seen and future.get(follow[b]) == current[b]
            ok = target_ok and len(seen) == 3
            count["scored with B labels"] += target_ok
            count["scored with B and A labels"] += target_ok and a in seen
            error = np.linalg.norm(estimates - (after[follow[b]] - now[b]), axis=1)
            scores.append(((m+1)*60, ok, error))
            print("issue time, B labels, A labels, C labels, errors",
                  (m+1)*60, target_ok, a in seen, c in seen, error.round(3).tolist())
    print("forecast funnel", dict(count))
    for name, rows in [("scored", [e for _, _, e in scores]),
                       ("corroborated", [e for _, ok, e in scores if ok]),
                       ("first", [e for t, ok, e in scores if ok and t <= 600]),
                       ("second", [e for t, ok, e in scores if ok and t > 600])]:
        wins = sum(int(e[1] < min(e[0], e[2])) for e in rows)
        print(name, len(rows), "wins", wins, "mean errors B/B+A/B+C",
              np.mean(rows, axis=0).round(3).tolist() if rows else "NA")


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    labels = inputs(folder)
    grid = array.grid()
    compare(paths(folder, grid), labels)
    forecast(minutes(folder, grid), labels)
