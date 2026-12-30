"""Use only one arrival to forecast a second local wave's time and direction."""

from pathlib import Path
import math
import sys
from collections import Counter
import numpy as np
from scipy import signal, ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import echo

KERNEL = signal.firwin(81, [2000, 24000], pass_zero=False, fs=100000)
CUTOFF = math.cos(math.radians(10))
B = 0.385 * np.sqrt(2 / 3)
NAMES = "ABCD"
DATES = ("D28", "D15", "J11", "D29", "J01")


def fir(x):
    return [np.convolve(v.astype(float), KERNEL, "same") for v in x]


def peaks(x):
    energy = np.convolve(x * x, np.ones(31), "same")
    local = np.flatnonzero(energy == ndimage.maximum_filter1d(energy, 61))
    local = local[(local >= 10100) & (local + 102 < len(x))]
    chunks = []
    for a in range(0, len(local), 16384):
        t = local[a : a + 16384]
        prior = energy[t[:, None] + np.arange(-30, 0)]
        chunks.append(t[energy[t] > prior.max(axis=1)])
    return energy, np.concatenate(chunks) if len(chunks) else np.array([], dtype=int)


def seeds(energy, local):
    last = -1000
    for j in range(0, len(local), 4096):
        t = local[j : j + 4096]
        prior = energy[t[:, None] + np.arange(-10000, 0, 100)]
        med = np.maximum(1e-30, np.median(prior, axis=1))
        for i in np.flatnonzero(energy[t] >= 64 * med):
            if t[i] - last >= 120:
                last = int(t[i])
                yield last, float(med[i])


def match(y, t):
    v = y[0][t - 25 : t + 26]
    xs = [echo.corr(v, x[t - 62 : t + 63], 37) for x in y[1:]]
    if any(tup[0] < 0.75 for tup in xs):
        return None
    h = [x[t + j - 25 : t + j + 26] for x, (_, j, _) in zip(y[1:], xs)]
    if any(echo.corr(h[a], h[b], 0)[0] < 0.75 for a, b in [(0, 1), (1, 2), (0, 2)]):
        return None
    lags = np.array([0.0] + [tup[2] for tup in xs])
    p = lags - lags.mean()
    c = 0.385 * 100000 / (np.sqrt(2) * max(1e-30, np.linalg.norm(p)))
    if not 1300 <= c <= 1650:
        return None
    return t + lags.mean(), p


def forecast(m, h):
    T, p = m
    delta = p[3] - p[:3].mean()
    d = 2 * h * delta / B
    q = p + np.array([0.5, 0.5, 0.5, -1.5]) * delta
    assert abs(np.linalg.norm(p) - np.linalg.norm(q)) < 1e-8
    return T, d, p, q


def issues(arr, code, rec):
    h = echo.DEPTH[code][rec]
    y = fir(arr)
    e, times = peaks(y[0])
    memo = {}

    def at(t):
        if t not in memo:
            memo[t] = match(y, t)
        return memo[t]

    tally = Counter()
    logs = []
    wide = []
    for t, n in seeds(e, times):
        tally["trigger"] += 1
        obs = at(t)
        if obs is None:
            continue
        tally["coherent"] += 1
        T, d, p, q = forecast(obs, h)
        if d < 600 or d > 3000:
            continue
        blank = len(e) - t < 3500
        row = dict(
            code=code,
            rec=rec,
            t=t,
            end=t + 102,
            T=T,
            d=d,
            noise=n,
            level=10 * np.log10(e[t] / n),
            tail=int(blank),
        )
        for i, k in enumerate(echo.SIDES):
            row["p" + k] = p[i]
            row["q" + k] = q[i]
        logs.append(row.copy())
        tally["issued"] += 1
        if blank:
            tally["tail"] += 1
            continue
        sn = d * echo.DEPTH[code][echo.SWAP[rec]] / h
        row.update(swapped=sn, comparable=int(600 <= sn <= 3000))
        left, right = np.searchsorted(times, [t + 205, t + 3376])
        ticks = times[left:right]
        found = []
        for j in ticks[e[ticks] >= 16 * n]:
            j = int(j)
            assert j - 102 > t + 102 and j + 102 < len(e)
            w = at(j)
            if w is None:
                continue
            S, v = w
            outcome = dict(
                code=code,
                rec=rec,
                t=t,
                s=j,
                actual=S - T,
                mirror=(q @ v) / (np.linalg.norm(q) * np.linalg.norm(v)),
                original=(p @ v) / (np.linalg.norm(p) * np.linalg.norm(v)),
                received=10 * np.log10(e[j] / n),
            )
            found.append(outcome)
        wide.append((row, found))
    audits = dict(
        code=code,
        rec=rec,
        samples=len(e),
        peaks=len(times),
        **{k: tally[k] for k in ("trigger", "coherent", "issued", "tail")},
        scored=len(wide),
    )
    return logs, wide, audits


def plus(mask, interval, lo, hi):
    start = max(600, math.ceil(interval - lo))
    stop = min(3000, math.floor(interval + hi))
    if stop >= start:
        mask[start - 600 : stop - 599] = 1


def metrics(seq):
    n = len(seq)
    if n == 0:
        return [], Counter()
    ds = np.array([r["d"] for r, events in seq])
    shifts = np.zeros(n, dtype=int)
    informed = np.zeros(2401, dtype=int)
    data = []
    for i, (r, events) in enumerate(seq):
        joint = np.zeros(n, dtype=bool)
        mask = np.zeros(2401, dtype=int)
        bits = Counter()
        for v in events:
            c = v["actual"]
            dp = c - r["d"]
            mirrors = v["mirror"] >= CUTOFF
            if mirrors:
                plus(mask, c, 75, 75)
                joint |= abs(c - ds) <= 75
                if r["comparable"] and abs(c - r["swapped"]) <= 75:
                    bits["swap"] = 1
            if abs(dp) <= 75 and v["original"] >= CUTOFF:
                bits["same"] = 1
            for key, offset in [("center", 0), ("left", -250), ("right", 250)]:
                if abs(dp - offset) <= 75:
                    bits["time_" + key] = 1
                    if mirrors:
                        bits[key] = 1
        assert bits["center"] == joint[i]
        informed += mask
        shifts += np.roll(joint, -i)
        data.append(
            dict(
                **r,
                **{
                    k: bits[k]
                    for k in "center left right time_center time_left time_right same swap".split()
                },
            )
        )
    assert shifts[0] == sum(r["center"] for r in data)
    return data, dict(
        constant=int(informed.max()),
        fitted_tick=600 + int(informed.argmax()),
        shift_median=np.median(shifts[1:]) if n > 1 else float("nan"),
        shift_max=max(shifts[1:], default=float("nan")),
    )


def prefix(arr, logs, code, rec):
    # A true cut of all four input vectors at a selected issue.
    if not logs:
        return 0
    stops = []
    for i in sorted({0, len(logs) // 2, len(logs) - 1}):
        r = logs[i]
        t = r["t"]
        # Only 102 preceding samples for FIR and history are needed by
        # this local calculation, plus background up to t-10000.
        base = max(0, t - 10500)
        y = fir([x[base : t + 103] for x in arr])
        j = t - base
        e = np.convolve(y[0] * y[0], np.ones(31), "same")
        assert e[j - 30 : j + 31].argmax() == 30
        assert np.isclose(np.median(e[j - 10000 : j : 100]), r["noise"], rtol=1e-10, atol=1e-30)
        T, d, p, q = forecast(match(y, j), echo.DEPTH[code][rec])
        assert abs(T + base - r["T"]) < 1e-7 and abs(d - r["d"]) < 1e-7
        assert all(abs(q[k] - r["q" + name]) < 1e-9 for k, name in enumerate(echo.SIDES))
        stops.append(t)
    return len(stops)


def folder(root, code, rec, out):
    arr = echo.load(root, code, rec)
    logs, seq, base = issues(arr, code, rec)
    base["cuts"] = prefix(arr, logs, code, rec)
    rows, summary = metrics(seq)
    if not rows:
        summary = dict(constant=0, fitted_tick=600, shift_median=np.nan, shift_max=np.nan)
    key = out / (code + "-" + rec)
    if logs:
        echo.table(key.with_suffix(".issued.tsv"), echo.rounded(logs))
    if rows:
        echo.table(key.with_suffix(".trials.tsv"), echo.rounded(rows))
    probes = [e for r, events in seq for e in events]
    if probes:
        echo.table(key.with_suffix(".probes.tsv"), echo.rounded(probes))
    names = "center left right time_center time_left time_right same comparable swap".split()
    counts = {k: sum(r[k] for r in rows) for k in names}
    counts["common"] = sum(r["center"] * r["comparable"] for r in rows)
    return dict(**base, **counts, **summary)


def verdict(rows):
    n = sum(v["scored"] for v in rows)
    m = sum(v["scored"] >= 10 for v in rows)

    def score(sub):
        return sum(v["center"] - 0.5 * (v["left"] + v["right"]) for v in sub)

    def gain(sub):
        total = sum(v["scored"] for v in sub)
        return score(sub) / total if total else np.nan

    omitted = [gain([v for v in rows if v["rec"] != k]) for k in NAMES]

    def s(k):
        return sum(v[k] for v in rows)

    result = (
        "few"
        if n < 40 or m < 2
        else "pass"
        if 100 * s("center") >= 15 * n
        and 10 * score(rows) >= n
        and 20 * (s("center") - s("constant")) >= n
        and s("center") > s("same")
        and min(omitted) > 0
        else "fail"
    )
    return dict(
        code=rows[0]["code"],
        n=n,
        buoys=m,
        hit=s("center"),
        left=s("left"),
        right=s("right"),
        gain=gain(rows),
        min_gain=min(omitted),
        same=s("same"),
        constant=s("constant"),
        comparable=s("comparable"),
        common=s("common"),
        swapped=s("swap"),
        cuts=s("cuts"),
        result=result,
    )


def run(root, out, codes):
    out.mkdir(exist_ok=True, parents=True)
    for code in codes:
        rows = []
        for rec in NAMES:
            row = folder(root, code, rec, out)
            rows.append(row)
            print(code, rec, "counts", row["scored"], row["center"], row["constant"], flush=True)
        echo.table(out / (code + "-counts.tsv"), echo.rounded(rows))
        summary = verdict(rows)
        print(summary, flush=True)
        echo.table(out / (code + "-score.tsv"), echo.rounded([summary]))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit("Run python3 -IB first.py INPUT OUTPUT")
    run(Path(sys.argv[1]), Path(sys.argv[2]), DATES)
