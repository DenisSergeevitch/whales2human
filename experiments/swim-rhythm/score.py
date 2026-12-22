"""Do codas start at a preferred phase of the caller's own stroke cycle? See plan.md.

Usage: python3 -I experiments/swim-rhythm/score.py S19A.csv S06_DIR --planted | --real
Needs NumPy and SciPy. --planted never looks at the true times of the calls.
"""
import collections
import csv
import hashlib
import pathlib
import sys

import numpy as np
import scipy.io
import scipy.signal

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MONTH = {"מרץ": "03", "מאי": "05"}
HZ, LEAST, AMPLITUDE = 10, 10, 2
DROPPED = []


def disputed(rows):
    """Rows of one coda credited to the wearers of two tags on one date. Both copies go.

    Copies have the same clicks within 2 ms and one clock offset per pair of tags.
    """
    own, pairs = collections.defaultdict(list), collections.defaultdict(list)
    for i, r in enumerate(rows):
        if r["Tag"] != "sw133b" and r["Focal"] and float(r["Focal"]) == 1:
            gaps = np.array([float(r[f"ICI{k}"] or 0) for k in range(1, 41)])
            own[r["Tag"][:-1]].append((r["Tag"], i, r["nClicks"], gaps))
    for calls in own.values():
        for n, (tag, i, count, gaps) in enumerate(calls):
            for other, j, size, more in calls[n + 1:]:
                if tag != other and count == size and np.abs(gaps - more).max() < .002:
                    pairs[tag, other].append((float(rows[i]["TsTo"]) - float(rows[j]["TsTo"]), i, j))
    skip = set()
    for found in pairs.values():
        clock = np.median([p[0] for p in found])
        skip |= {k for p in found if abs(p[0] - clock) < 1 for k in p[1:]}
    return skip


def codas(path):
    raw = pathlib.Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        sys.exit("unexpected S19A version")
    rows = list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))
    skip = disputed(rows)
    out = collections.defaultdict(lambda: ([], []))
    for i, r in enumerate(rows):
        if i in skip:
            continue
        if r["Tag"] != "sw133b" and r["Focal"]:
            d, m, y = r["Date"].split("-")
            out[f"{y}-{MONTH.get(m, m)}-{d}", r["Tag"]][int(float(r["Focal"]) == 1)].append(float(r["TsTo"]))
    return {k: (np.sort(a), np.sort(b)) for k, (a, b) in sorted(out.items())}


def stroke_rate(x, p):
    """Peak of the pitch spectrum above its trend, in minutes of steady descent or ascent."""
    w = 60 * HZ
    parts = [i for i in range(0, len(x) - w, w) if p[i:i + w].min() > 20 and abs(p[i + w] - p[i]) > 36]
    if len(parts) < 3:
        return None
    f, _ = scipy.signal.welch(x[:w], HZ, nperseg=40 * HZ, nfft=200 * HZ)
    power = np.median([scipy.signal.welch(scipy.signal.detrend(x[i:i + w]), HZ, nperseg=40 * HZ, nfft=200 * HZ)[1]
                       for i in parts], 0)
    use = (f >= .05) & (f <= .6)
    lf, lp = np.log(f[use]), np.log(power[use])
    above = lp - np.polyval(np.polyfit(lf, lp, 1), lf)
    band = (f[use] >= .1) & (f[use] <= .3)
    return float(f[use][band][np.argmax(above[band])])


def strokes(folder, tag):
    """Stroke rate, then complex pitch oscillation around and before every 0.1 s."""
    m = scipy.io.loadmat(next(pathlib.Path(folder).glob(f"sw??_{tag[2:]}prh*.mat")), variable_names=["pitch", "p", "fs"])
    fs, x = float(m["fs"].squeeze()), np.degrees(m["pitch"].astype(float).ravel())
    near = np.round(np.arange(int(len(x) / fs * HZ)) * fs / HZ).astype(int)
    near = near[near < len(x)]
    x, p = x[near], m["p"].ravel()[near]
    bad = ~np.isfinite(x)
    x[bad] = 0
    main = stroke_rate(x, p)
    sos = scipy.signal.butter(3, [main / 1.5, main * 1.5], "band", fs=HZ, output="sos")
    around = scipy.signal.hilbert(scipy.signal.sosfiltfilt(sos, x))
    t = np.arange(-20 * HZ, 1) / HZ
    design = np.stack([np.cos(2 * np.pi * main * t), np.sin(2 * np.pi * main * t), np.ones(len(t)), t], 1)
    a, b = np.linalg.pinv(design)[:2]
    before = np.convolve(x, a[::-1])[:len(x)] - 1j * np.convolve(x, b[::-1])[:len(x)]
    before[:len(t)] = 0
    return main, np.where(bad, 0, around), np.where(bad, 0, before)


def locking(rng, wave, starts, shifts):
    """Real and moved n R^2 on the codas that count in both places, for each offset."""
    z = np.round(starts * HZ).astype(int)
    z = z[(z >= 0) & (z < len(wave))]
    z = z[np.abs(wave[z]) > AMPLITUDE]
    if len(z) < LEAST:
        return None
    offset = np.round(rng.uniform(30, 600, shifts) * rng.choice([-1, 1], shifts) * HZ).astype(int)
    moved = z + offset[:, None]
    inside = (moved >= 0) & (moved < len(wave))
    there = np.where(inside, wave[np.where(inside, moved, 0)], 0)
    both = np.abs(there) > AMPLITUDE
    n = both.sum(1)
    unit = wave[z] / np.abs(wave[z])
    real = np.abs((unit * both).sum(1)) ** 2 / np.maximum(n, 1)
    null = np.abs(np.where(both, there / np.maximum(np.abs(there), 1e-9), 0).sum(1)) ** 2 / np.maximum(n, 1)
    good = n >= len(z) / 2
    if good.sum() < shifts / 20:  # too few places nearby where the whale also swims
        DROPPED.append(len(z))
        return None
    use = rng.choice(np.flatnonzero(good), shifts)
    return real[use], null[use], len(z), np.abs(unit.mean()), np.angle(unit.mean())


def score(rng, waves, starts, shifts=2000, log=None):
    """Share of offsets beaten, by date."""
    dates = collections.defaultdict(list)
    for key in starts:
        got = locking(rng, waves[key], starts[key], shifts)
        if got:
            dates[key[0]].append((key[1], got))
        elif log is not None and len(DROPPED) and DROPPED[-1]:
            log[key[1]] = DROPPED[-1]
        DROPPED.append(0)
    out = {}
    for date, tags in dates.items():
        real, null = (sum(g[i] for _, g in tags) for i in (0, 1))
        out[date] = np.mean(real > null) + .5 * np.mean(real == null), [(t, g[2], g[3], g[4]) for t, g in tags]
    return out


def reference(rng, waves, mains, starts, sets, q=0):
    """Mean u of call sets that sit off their true times, with a share q moved to one phase."""
    out = []
    for _ in range(sets):
        got = score(rng, waves, {k: plant(rng, waves[k], mains[k], v, q) for k, v in starts.items()}, 300)
        out.append({d: g[0] for d, g in got.items()})
    return out


def tail(u, sets, drop=None):
    """One-sided p of the real mean u against the off-time sets."""
    null = [np.mean([v for d, v in s.items() if d != drop]) for s in sets if set(s) - {drop}]
    return (1 + np.sum(np.array(null) >= np.mean(u) - 1e-12)) / (1 + len(null))


def plant(rng, wave, main, starts, q):
    """Calls off their true times, a share q moved to the nearest moment of one phase."""
    z = np.round((starts + rng.uniform(30, 600) * rng.choice([-1, 1])) * HZ).astype(int)
    z = z[(z >= 100) & (z < len(wave) - 100)]
    target, half = np.exp(1j * rng.uniform(0, 2 * np.pi)), int(HZ / main / 2)
    step = np.arange(-half, half + 1)
    unit = wave[z[:, None] + step]
    best = step[np.argmax((unit * np.conj(target)).real / np.maximum(np.abs(unit), 1e-9), 1)]
    return np.sort(z + np.where(rng.random(len(z)) < q, best, 0)) / HZ


def main():
    rng = np.random.default_rng(20261222)
    table = codas(sys.argv[1])
    mains, around, before = {}, {}, {}
    for key in table:
        mains[key], around[key], before[key] = strokes(sys.argv[2], key[1])
    own = {k: v[1] for k, v in table.items() if len(v[1])}
    other = {k: v[0] for k, v in table.items() if len(v[0])}
    if "--planted" in sys.argv:
        print("stroke rate, Hz", {k[1]: round(v, 3) for k, v in mains.items()})
        counts = {k[1]: int((np.abs(around[k][np.round(v * HZ).astype(int).clip(0, len(around[k]) - 1)]) > AMPLITUDE).sum())
                  for k, v in own.items()}
        print("own codas that count", counts, sum(counts.values()))
        null = reference(rng, around, mains, own, 400)
        for q in (0, .1, .2, 1 / 3, .5):
            sets = reference(rng, around, mains, own, 200, q)
            u = [np.mean(list(s.values())) for s in sets]
            print(f"share moved {q:.2f}  found in {np.mean([tail(v, null) < .05 for v in u]):.3f} of sets  "
                  f"mean u {np.mean(u):.3f}  dates {np.median([len(s) for s in sets]):.0f}", flush=True)
        return
    for name, waves, starts in (("P1 own codas", around, own), ("P2 own codas, phase from before", before, own),
                                ("P3 other voices", around, other)):
        lost = {}
        got = score(rng, waves, starts, log=lost)
        null = reference(rng, waves, mains, starts, 1000)
        u = {d: g[0] for d, g in got.items()}
        print(f"{name}: mean u {np.mean(list(u.values())):.4f}  p {tail(list(u.values()), null):.4f}  dates {len(u)}")
        print(f"  calls scored {sum(t[1] for g in got.values() for t in g[1])}  tags without a comparison {lost}")
        big = max(got, key=lambda d: sum(t[1] for t in got[d][1]))
        rest = [v for d, v in u.items() if d != big]
        print(f"  without {big}: mean u {np.mean(rest):.4f}  p {tail(rest, null, big):.4f}")
        for d, (value, tags) in got.items():
            print(f"  {d} u {value:.3f} ", " ".join(f"{t} n {n} R {r:.3f} phase {np.degrees(a):.0f}" for t, n, r, a in tags), flush=True)


if __name__ == "__main__":
    main()
