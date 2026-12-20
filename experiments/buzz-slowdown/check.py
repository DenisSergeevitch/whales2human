"""Independent T-402 recount from the three original tables and a --rows log."""
import argparse
import io
import math
import runpy
import warnings
import zipfile
from bisect import bisect_left
from datetime import datetime
from pathlib import Path
from statistics import median

import numpy as np
import pandas as pd
import rdata
from scipy.io import loadmat
from scipy.optimize import root
from scipy.special import expit


def sec(clock):
    dt = datetime.strptime(clock, "%H:%M:%S")
    return dt.hour*3600 + dt.minute*60 + dt.second


def rebuild(folder, dev):
    # Reuse only the byte check. Derive time origins from the minute records.
    verify = runpy.run_path(str(Path(__file__).with_name("score.py")))["checked"]
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        m = rdata.read_rda(verify(folder, "mtab.Rd"))["mtab"]
    with zipfile.ZipFile(verify(folder, "sheet.zip")) as z:
        with z.open("IsojunnoMiller_2018_btab.csv") as f:
            table = pd.read_csv(f, usecols=[0, 1, 2, 3], index_col=0, low_memory=False)
    windows = {"sw05_199": (sec("16:57:12")-7200, sec("14:43:15")-7200+13.5*3600)}
    if not dev:
        windows.update({"sw17_182": (sec("17:17:16"), 86400+sec("06:00:52")),
                        "sw17_186": (sec("23:08:53"), 86400+sec("11:46:32"))})
    for group, (lo, hi) in windows.items():
        starts, features, lengths, labels, pairs = {}, {}, {}, {}, {}
        path = verify(folder, "oldclicks.zip" if group == "sw05_199" else "clicks.zip")
        for suffix in ("abc" if group == "sw05_199" else "ab"):
            tag = group + suffix
            h = m[m.Tag_ID == tag].sort_values("Start_UTC")
            origin = round((h.Start_UTC.iloc[0] - h.sfromtot.iloc[0]) % 86400)
            with zipfile.ZipFile(path) as book:
                stream = io.BytesIO(book.read(f"C_table_{tag}.mat"))
                raw = loadmat(stream, variable_names=["sfromtot"])["sfromtot"].flatten()
                clicks = [round(float(t) * 1e9) for t in raw]
            clock = [round(1000*t) for t in h.sfromtot]
            for key, row in table.loc[table.ind == tag].iterrows():
                age = round(1000*row.duration)
                t = round(row.sfromtot*1000)
                if age <= 5000 or t+1000*origin < 1000*lo:
                    continue
                starts[key], lengths[key], labels[key] = t+1000*origin, age, tag
                i = bisect_left(clock, t+1)-1
                if i < 2:
                    continue
                old, last, now = (h.iloc[j] for j in (i-2, i-1, i))
                u = [now.depth_first, now.depth_first-last.depth_first,
                     last.depth_first-old.depth_first, (t-clock[i])/1000,
                     last.pitch_mean, last.fl_rate, last.RC_prop, last.BUZZ_prop,
                     last.nBUZZ+old.nBUZZ]
                if any(pd.isna(v) for v in u):
                    continue
                a = t*10**6
                times = [n-a for n in clicks[bisect_left(clicks, a):bisect_left(clicks, a+5*10**9)]]
                segments = [[], []]
                for left, right in zip(times, times[1:]):
                    if 2*10**6 <= right-left <= 200*10**6:
                        if 10**9 <= left < right < 3*10**9:
                            segments[0].append(right-left)
                        if left >= 3*10**9:
                            segments[1].append(right-left)
                if min(map(len, segments)) < 5 or times[-1] < 4750*10**6:
                    continue
                first, second = segments
                x = max(-1, min(1, math.log2(median(second)/median(first))))
                u.extend([math.log(1+len(times)), math.log(median(first+second)/1e6),
                          5-times[-1]/1e9])
                features[key] = u, x, len(times)
        # Work forward from each A landmark. Apply prefix quality after assignment.
        for a, ta in starts.items():
            for b, tb in starts.items():
                if labels[b] != labels[a] and ta+65000 <= tb <= ta+605000 and tb+10000 <= hi*1000:
                    pairs.setdefault(b, []).append(a)
        cases = {}
        for b, pool in pairs.items():
            newest = max(starts[k] for k in pool)
            win = [k for k in pool if starts[k] == newest]
            if len(win) != 1 or b not in features or win[0] not in features:
                continue
            a = win[0]
            bv, bx, bn = features[b]
            av, ax, an = features[a]
            lag = starts[b]-starts[a]-5000
            extra = av + [math.log(lag/1000), math.log(min(lengths[a], lag-55000)/1000),
                          abs(bv[0]-av[0])]
            cases[b] = (a, lag, bn, an, int(lengths[b] <= 10000), bx, ax,
                        bv+[bx], bv+extra, bv+[bx]+extra)
        yield group[-3:], cases


def train(cases, column):
    # Solve the penalized score equations directly, and use augmented least squares for q.
    values = np.array([v[column] for v in cases.values()], float)
    mu = np.average(values, axis=0)
    sigma = np.sqrt(np.mean((values-mu)**2, axis=0))
    sigma[sigma < 1e-10] = 1

    def matrix(records):
        data = np.array([v[column] for v in records], float)
        return np.c_[(data-mu)/sigma, np.ones(len(data))]
    x = matrix(cases.values())
    y = [v[4] for v in cases.values()]
    target = [v[6] for v in cases.values()]
    penalty = np.eye(x.shape[1])[:-1] * math.sqrt(10)
    q = np.linalg.lstsq(np.vstack([x, penalty]), np.r_[target, np.zeros(len(mu))], rcond=None)[0]

    def grad(w):
        return x.T @ (1/(1+np.exp(-x @ w))-y) + penalty.T @ (penalty @ w)

    coef = root(grad, np.zeros(x.shape[1]), method="lm", options={"ftol": 1e-13, "xtol": 1e-13})
    if np.max(abs(grad(coef.x))) > 1e-7:
        raise ValueError("Check second fit")
    return lambda v: (matrix(v) @ coef.x, np.clip(matrix(v) @ q, -1, 1))


def grid(path):
    """Independently count exact starts and half-second phases as decimal numbers."""
    from decimal import Decimal
    from collections import Counter

    def times(f):
        frame = pd.read_csv(f, usecols=["ind", "sfromtot", "duration"],
                            dtype=str, keep_default_na=False)
        return [(tag, Decimal(t), Decimal(d)) for tag, t, d in frame.itertuples(index=False)
                if tag != "NA"]

    with zipfile.ZipFile(path) as book:
        by_start = {}
        for tag, t, w in times(book.open("IsojunnoMiller_2018_ltab.csv")):
            key = tag, t
            by_start[key] = w if key not in by_start else None
        events = sorted(times(book.open("IsojunnoMiller_2018_btab.csv")))
    count = Counter()
    half = Decimal(".5")
    for tag in sorted({v[0] for v in events}):
        rows = [(d, by_start[tag, t]) for k, t, d in events
                if k == tag and by_start.get((tag, t)) is not None]
        for j, (d, w) in enumerate(rows):
            count["usable"] += 1
            for key, width in [("actual", w), ("cyclic", rows[(j+1) % len(rows)][1])]:
                err = (d + Decimal(".01") - width).remainder_near(half)
                count[key] += abs(err) <= Decimal(".000001")
    print("first bin check", len(events), dict(count))


def check(folder, log, dev):
    rows = {}
    for line in log.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("case "):
            _, b, a, *numbers = line.split()
            assert b not in rows
            rows[b] = (a, list(map(float, numbers)))
    for group, cases in rebuild(folder, dev):
        if group == "199":
            own, no_b, context = [train(cases, col) for col in (7, 8, 9)]
        seq = list(cases.values())
        eta, q = context(seq)
        h, ctrl = expit(own(seq)[0]), expit(no_b(seq)[0])
        x = np.array([v[6] for v in seq])
        p = expit(eta)
        odds = np.exp(eta) * np.power(1.5, x-q)
        f = odds / (1+odds)
        y = np.array([v[4] for v in seq], bool)
        saved = np.log(np.where(y, f, 1-f)) - np.log(np.where(y, p, 1-p))
        err = []
        for i, (b, v) in enumerate(cases.items()):
            a, numbers = rows.pop(b)
            assert a == v[0] and numbers[:4] == list(v[1:5]), b
            expected = [*v[5:7], q[i], h[i], ctrl[i], p[i], f[i], saved[i]]
            err.append(max(abs(numbers[4:]-np.array(expected))))
        tags = np.array([key[:9] for key in cases])
        delta = np.mean([saved[tags == tag].mean() for tag in set(tags)])
        print(group, "verified", len(cases), "ends", sum(y), "gain %.9f max diff %.3g" %
              (delta, max(err)))
        assert max(err) < 1e-7
    assert not rows
    if not dev:
        grid(folder/"sheet.zip")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("log", type=Path)
    parser.add_argument("--dev", action="store_true")
    args = parser.parse_args()
    check(args.folder, args.log, args.dev)
