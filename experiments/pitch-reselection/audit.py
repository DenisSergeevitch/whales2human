"""Replay the T-4008 pitch forecast after interventions on continuous traces."""
import csv
import hashlib
import sys
from collections import Counter
from decimal import Decimal
from itertools import product
from math import ceil
from pathlib import Path
from typing import NamedTuple

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import s06

GROUPS = ["14_106a", "14_114b 15_100b 16_133a", "14_119a 15_091b 15_097a",
          "15_061b", "15_078a 15_085a 15_090b", "16_103a"]
TABLE = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
PINS = "experiments/same-call/inputs.sha256"
WEAR = "experiments/behaviour-labels/deployments.csv"
FREQ = np.arange(12, 36) / 100
BEFORE = np.arange(-160, 0)
AFTER = np.arange(10, 70)


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def load(folder):
    for name, digest in [
        (PINS, "9277d0151b241688eb84b2eb22fe1d19558def599648c222134ec86577ea0f30"),
        (WEAR, "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"),
        ("tools/s06.py", "092ecc707559ce7471744e7e39e3f0cae945d99e6a143a38789cec0ae9a5b225"),
        ("experiments/nose-axis/stays.csv",
         "3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82"),
    ]:
        if hashlib.sha256((ROOT / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest() != digest:
            raise ValueError(name)
    pins = {name: h for h, name in map(str.split, (ROOT / PINS).read_text().splitlines())}

    def verified(name):
        file = folder / name
        with file.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != pins[name]:
                raise ValueError(name)
        return file

    rows = read(verified(TABLE))
    wear = {r["tag"]: r for r in read(ROOT / WEAR)}
    pitch, metadata = [], []
    offset = 0
    counts = Counter()
    for group, tags in enumerate(GROUPS):
        for suffix in tags.split():
            tag = "sw" + suffix
            mat = s06.loadmat(verified(f"S06/{tag}prh10.mat"), repair=s06.KNOWN,
                              blame="acc", variable_names=["pitch", "p", "fs"])
            if mat["fs"].item() != 10:
                raise ValueError(tag)
            x = np.degrees(mat["pitch"].ravel()).astype(float)
            p = mat["p"].ravel()
            pitch.append(x)
            start = 10 * (int(wear[tag]["on_whale_s"]) + 30)
            end = int(wear[tag]["off_whale_s"])
            if tag == "sw14_106a":
                end = min(end, 30000)
            stop = min(len(x), len(p), 10 * (end - 30))
            bad = [(a - 1, b + 1) for a, b in s06.FAULTS.get(tag, [])]
            bad += [(t, t) for t in s06.jumps(tag)]
            marks = sorted((s, i, r["Focal"]) for i, r in enumerate(rows, 2)
                           if r["Tag"] == "sw" + tag[-4:]
                           and (s := Decimal(r["TsTo"] or "NaN")).is_finite() and s >= 0)
            counts["marks"] += len(marks)
            for i, (stamp, line, role) in enumerate(marks):
                if role != "0.0":
                    continue
                counts["other"] += 1
                if ((i and stamp - marks[i-1][0] <= 1)
                        or (i+1 < len(marks) and marks[i+1][0] == stamp)):
                    continue
                counts["anchor"] += 1
                for lag in (0, 30):
                    s = stamp - lag
                    k = ceil(10 * s)
                    lo, hi = k - 160, k + 70
                    if (lo < start or hi > stop or any(lo/10 <= b and a < hi/10 for a, b in bad)
                            or not np.isfinite(x[lo:hi]).all() or not np.isfinite(p[lo:hi]).all()):
                        continue
                    counts[lag] += 1
                    history = [r for t, _, r in marks if s - 20 <= t < s]
                    metadata.append((group, int(tag[-4:-1]), offset + k, line, lag,
                                     p[k-1], p[k-1] - p[k-51], np.log1p(len(history)),
                                     np.log1p(history.count("1.0"))))
            offset += len(x)
    print("annotation rows, screens", len(rows), dict(counts))
    return np.concatenate(pitch), np.array(metadata)


def design(samples, f):
    t = samples / 10
    return np.column_stack((np.ones(len(t)), t, np.cos(2*np.pi*f*t), np.sin(2*np.pi*f*t)))


class Panel(NamedTuple):
    z: np.ndarray
    h: np.ndarray
    y: np.ndarray
    actual: np.ndarray
    early: np.ndarray
    greedy: np.ndarray


def measure(future, freq, scale, check=False):
    w = np.empty(len(freq), complex)
    for f in FREQ:
        ix = freq == f
        m = design(AFTER, f)
        beta = np.linalg.pinv(m) @ future[ix].T
        if check and ix.any():
            np.testing.assert_allclose(beta, np.linalg.lstsq(m, future[ix].T, rcond=None)[0],
                                       atol=1e-8, rtol=0)
        w[ix] = beta[2] - 1j * beta[3]
    return w / scale


def screen(trace, meta, check=False):
    group, day, k, _, lag = meta[:, :5].astype(int).T
    prior = trace[k[:, None] + BEFORE]
    line = design(BEFORE, 0)[:, :2]
    base = np.sum((prior - (prior @ np.linalg.pinv(line).T) @ line.T)**2, axis=1)
    rss = np.full(len(k), np.inf)
    best = np.empty((len(k), 4))
    freq = np.empty(len(k))
    for f in FREQ:
        m = design(BEFORE, f)
        beta = prior @ np.linalg.pinv(m).T
        err = np.sum((prior - beta @ m.T)**2, axis=1)
        if check:
            ref = np.linalg.lstsq(m, prior.T, rcond=None)[0].T
            np.testing.assert_allclose(beta, ref, atol=1e-8, rtol=0)
        take = err < rss
        rss[take], best[take], freq[take] = err[take], beta[take], f
    z = best[:, 2] - 1j * best[:, 3]
    amp = abs(z)
    scale = 1 + amp
    h = np.column_stack((amp/scale, freq, z.real/scale, z.imag/scale,
                         freq*z.real/scale, freq*z.imag/scale, prior.mean(1),
                         best[:, 1]/scale, np.sqrt(rss/160)/scale, meta[:, 5:]))
    y = measure(trace[k[:, None] + AFTER], freq, scale, check)
    good = (amp >= 1) & (base > 0) & (rss <= .8*base)
    for d in np.unique(day):
        on_day = day == d
        if any(np.sum(good & on_day & (lag == t)) < 5 for t in (0, 30)):
            good[on_day] = False
    actual, early = (np.flatnonzero(good & (lag == t)) for t in (0, 30))
    if len(actual) < 200 or len(set(group[actual])) < 4:
        raise ValueError("lost coverage")
    last, keep = {}, []
    for i in actual:  # chronological within each tag
        if k[i] - last.get(day[i], -230) >= 230:
            keep.append(i)
            last[day[i]] = k[i]
    return Panel(z, h, y, actual, early, np.array(keep))


def weights(group, day):
    n = Counter(day)
    dates = Counter(g for g, _ in set(zip(group, day)))
    return np.array([1 / (len(dates)*dates[g]*n[d]) for g, d in zip(group, day)])


def predict(x, y, test, wt, check):
    center = wt @ x
    scale = np.sqrt(wt @ abs(x - center)**2)
    scale[scale < 1e-10] = 1
    a = (x - center) / scale
    b = y - wt @ y
    penalty = .05 * np.eye(a.shape[1])
    left = a.conj().T * wt
    coef = np.linalg.solve(left @ a + penalty, left @ b)
    point = (test - center) / scale
    if check:
        # Independent real least squares, with a row per penalised parameter.
        u = np.vstack((a * np.sqrt(wt[:, None]), np.sqrt(penalty)))
        v = np.r_[b * np.sqrt(wt), np.zeros(a.shape[1])]
        real = np.block([[u.real, -u.imag], [u.imag, u.real]])
        c, d = np.split(np.linalg.lstsq(real, np.r_[v.real, v.imag], rcond=None)[0], 2)
        np.testing.assert_allclose(point @ coef, point @ (c + 1j*d), atol=1e-8, rtol=0)
    return point @ coef + wt @ y


class Score(NamedTuple):
    gain: float
    contrast: float
    strict: bool
    omissions: list
    worst: int


def score(meta, panel, ix, target=None, early=None, check=False, detail=False):
    g, day = meta[ix, :2].astype(int).T
    h, z = panel.h[ix], panel.z[ix]
    y = panel.y[ix] if target is None else target
    if np.any(abs(z) == 0):
        raise ValueError("zero amplitude")
    models = [h, np.column_stack((h, z/(1+abs(z)) * (z/abs(z))))]
    if early is not None:
        models.append(np.column_stack((h, z/(1+abs(z)) * (z/abs(z))**2)))
    sq = np.empty((len(ix), len(models)))
    for group in np.unique(g):
        test = g == group
        wt = weights(g[~test], day[~test])
        for j, x in enumerate(models):
            pred = predict(x[~test], y[~test], x[test], wt, check)
            sq[test, j] = abs(pred - y[test])**2
    w = weights(g, day)
    loss = w @ sq
    gain = 1 - loss[1]/loss[0]
    worst = int(meta[ix[np.argmax(sq[:, 1] - sq[:, 0])], 3])
    omissions, strict = [], False
    if early is not None:
        wins = 0
        for group in np.unique(g):
            test = g == group
            wins += w[test] @ (sq[test, 0] - sq[test, 1]) > 0
            omissions.append(score(meta, panel, ix[~test]).gain)
        strict = (gain >= .02 and loss[1] < loss[2] and gain - early >= .02
                  and wins > len(omissions)/2 and min(omissions) > 0)
    if detail:
        print("losses", loss, "worst line", worst, "losses", sq[np.argmax(sq[:, 1]-sq[:, 0])])
        print("omit gains", np.round(omissions, 7))
        for d in sorted(set(day)):
            print("date", d, sum(day == d), sq[day == d].mean(0))
    return Score(gain, loss[1] - .98*loss[0], strict, omissions, worst)


def run(trace, meta, original, kind, d, quadrants):
    ix = original.greedy
    group = meta[ix, 0].astype(int)
    z = original.z[ix]
    phase = np.array(quadrants)[group] * np.pi/2
    if kind == "reset":
        u = z * np.exp(1j*np.arcsin(d*np.sin(phase - np.angle(z)))) / (1+d)
    else:
        u = (z + abs(z)*d*np.exp(1j*phase)) / (1+d)
    changed = trace.copy()
    samples = meta[ix, 2].astype(int)[:, None] + AFTER
    wave = np.exp(2j*np.pi*original.h[ix, 1, None]*AFTER/10)
    changed[samples] += ((u-z)[:, None] * wave).real
    check = kind != "mixed"
    new = screen(changed, meta, check)
    early = score(meta, new, new.early, check=check).gain
    detail = kind == "reset" and d == .5 and quadrants[0] == 0
    greedy, full = [score(meta, new, rows, early=early, check=check, detail=detail)
                    for rows in (new.greedy, new.actual)]

    a = u/(1+abs(z))
    b = original.y[ix] - z/(1+abs(z))
    same = np.array_equal(ix, new.greedy)
    deviation = max(abs(original.h[ix] - new.h[ix]).max(), abs(a+b - new.y[ix]).max())
    fixed = score(meta, original, ix, a+b, check=check)
    invariant = same and deviation <= 1e-8 and abs(fixed.gain - greedy.gain) <= 1e-8
    if check:
        ideal, back, reverse = [score(meta, original, ix, v, check=True) for v in (a, b, a-b)]
        direct = (fixed.contrast + reverse.contrast)/2
        cross = fixed.contrast - ideal.contrast - back.contrast
        np.testing.assert_allclose(direct, ideal.contrast + back.contrast, atol=1e-8, rtol=0)
        old = original.actual
        future = changed[meta[old, 2].astype(int)[:, None] + AFTER]
        frozen = measure(future, original.h[old, 1], 1+abs(original.z[old]), True)
        freeze = score(meta, original, old, frozen, check=True)
        refit = score(meta, new, old, check=True)
        common = np.intersect1d(old, new.actual)
        moved = sum(original.h[common, 1] != new.h[common, 1])
        print(kind, d, quadrants[0], "greedy n / max deviation", len(new.greedy), f"{deviation:.2g}")
        print("  ideal fixed rerun gain %", np.round(100*np.array([ideal.gain, fixed.gain, greedy.gain]), 5))
        print("  C ideal background cross sum total",
              np.round([ideal.contrast, back.contrast, cross, direct, fixed.contrast], 7))
        print("  n in out freq", len(new.actual), len(new.actual)-len(common), len(old)-len(common), moved)
        print("  frozen refit reselect early gain %",
              np.round(100*np.array([freeze.gain, refit.gain, full.gain, early]), 5))
    return [invariant, greedy.gain, full.gain, greedy.strict, full.strict]


def main(folder):
    trace, meta = load(folder)
    original = screen(trace, meta, True)
    sizes = [len(x) for x in original[3:]]
    print("actual early greedy", sizes)
    if sizes != [1048, 1032, 292]:
        raise ValueError("parent counts disagree")
    for day in sorted(set(meta[:, 1].astype(int))):
        print("original date", day, *[sum(meta[x, 1] == day) for x in original[3:]])
    scenarios = [(d, (q,)*6) for d in (.5, .8) for q in range(4)]
    for kind, suite in [("unchanged", [(0, (0,)*6)]), ("reset", scenarios),
                        ("additive", scenarios), ("mixed", list(product([0, 2], repeat=6)))]:
        results = []
        for case in suite:
            d, q = (.5, case) if kind == "mixed" else case
            try:
                results.append(run(trace, meta, original, kind, d, q))
            except ValueError as exc:
                print("unresolved", kind, case, exc)
        print("summary", kind, "scored/attempted", len(results), len(suite))
        if results:
            same, greedy, full, sg, sf = np.array(results).T
            print("  invariant", int(sum(same)), "margin greedy/all", sum(greedy >= .02),
                  sum(full >= .02), "strict greedy/all", int(sum(sg)), int(sum(sf)))
            print("  gain % min max greedy/all",
                  np.round(100*np.array([min(greedy), max(greedy), min(full), max(full)]), 5))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
