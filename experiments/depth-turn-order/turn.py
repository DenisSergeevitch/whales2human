"""Turn order on published ADEON depth tracks. Run from the repository root."""

import csv
import gzip
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from statistics import mean

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
FIT = "2018-2019"
EXPECTED = {FIT: 391, "2017-2018": 626, "2019-2020": 470}


def check(ok, why):
    if not ok:
        raise ValueError(why)


def read_inputs():
    manifest = ROOT / "experiments/depth-order/inputs.sha256"
    for line in manifest.read_text().splitlines():
        digest, path = line.split()
        check(hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest, path)
    with (ROOT / "experiments/which-animal/kinds.csv").open() as handle:
        return {(r["recorder"][:3].lower(), r["recorder"].split("-")[-1], r["day"])
                for r in csv.DictReader(handle) if r["kind"] == "other"}


@dataclass
class Point:
    dm: int
    rate: float
    range: float
    bearing: float


@dataclass
class Issue:
    start: datetime
    key: tuple
    variables: tuple
    turn: bool
    y: bool
    five: bool
    concordant: bool
    source: int


def recordings(season, other, dates):
    files = defaultdict(lambda: defaultdict(dict))
    with gzip.open(ROOT / f"experiments/forecast/{season}.csv.gz", "rt") as handle:
        for r in csv.DictReader(handle):
            unit, stamp = r["recording"].split(".")
            site = r["site"]
            t = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")
            for day in (t.date(), (t + timedelta(seconds=1799)).date()):
                check(dates.setdefault(day, season) == season, "shared date across seasons")
            m = int(r["minute"])
            if (not 0 <= m < 30 or not r["depth"] or (site, unit[4:], stamp[:8]) in other):
                continue
            track = files[t, site, unit][int(r["whale"])]
            check(m not in track, (unit, stamp, r["whale"], m))
            z = float(r["depth"])
            check(z * 10 == round(z * 10), "unexpected depth precision")
            track[m] = Point(round(z * 10), float(r["rate"]), float(r["range"]), float(r["bearing"]))
    return files


def apart(a, b, j):
    return (j in a and j in b and max(a[j].range, b[j].range) <= 3500
            and abs((a[j].bearing - b[j].bearing + 180) % 360 - 180) >= 15)


def history(track, m):
    first, mid, last = [track[i].dm for i in (m-3, m-2, m-1)]
    return (mid - first) / 10, (last - mid) / 10


def sample(season, other, dates):
    out, count = [], Counter()
    prior = defaultdict(list)
    for (start, site, unit), tracks in sorted(recordings(season, other, dates).items()):
        log = prior[site, unit]
        prev = [z for t, z in log if start - timedelta(hours=720) <= t < start]
        log.extend((start, mean(p.dm for p in tr.values()) / 10) for tr in tracks.values())
        if len(prev) < 5:
            continue
        u = mean(prev)
        for b, B in sorted(tracks.items()):
            for a, A in sorted(tracks.items()):
                if a == b:
                    continue
                for m in range(30):
                    if not all(apart(A, B, j) for j in (m-2, m-1)):
                        continue
                    count["two-minute pair"] += 1
                    measured = m+1 in B and m+2 in B
                    count["parent scored"] += int(measured)
                    if not apart(A, B, m-3):
                        count["missing third history"] += 1
                        continue
                    b0, b1 = history(B, m)
                    a0, a1 = history(A, m)
                    if b0 * b1 <= 0 or a1 * b1 >= 0 or not a0:
                        count["direction screen"] += 1
                        continue
                    s = 1 if b1 > 0 else -1
                    turn = a0 * s > 0
                    x, z = A[m-1], B[m-1]
                    cols = (s, z.dm / 10, s * (z.dm / 10 - u), abs(b0), abs(b1),
                            s*z.rate, s*B[m-2].rate, s*(x.dm - z.dm)/10, abs(a1),
                            s*x.rate, x.range, z.range)
                    if not measured:
                        count["missing turn" if turn else "missing sustained"] += 1
                        continue
                    delta = B[m+1].dm + B[m+2].dm - 2*z.dm
                    y = s * delta < 0
                    # Direct time ordering instead of signed products.
                    az = [A[i].dm for i in (m-3, m-2, m-1)]
                    bz = [B[i].dm for i in (m-3, m-2, m-1)]
                    later = (B[m+1].dm + B[m+2].dm) / 2
                    if bz[0] < bz[1] < bz[2]:
                        check(az[2] < az[1] and turn == (az[0] < az[1]) and y == (later < bz[2]), "down")
                    else:
                        check(bz[0] > bz[1] > bz[2] and az[2] > az[1]
                              and turn == (az[0] > az[1]) and y == (later > bz[2]), "up")
                    key = ((start, site, unit), b, m)
                    out.append(Issue(start, key, cols, turn, y,
                                     min(abs(v) for v in (a0, a1, b0, b1)) >= 5, s*z.rate > 0, a))
    print(season, dict(sorted(count.items())))
    check(count["parent scored"] == EXPECTED[season], "strict parent row count")
    return out


def weights(rows):
    partners = Counter(r.key for r in rows)
    times = Counter(key[0] for key in partners)
    return np.array([1 / (len(times) * times[r.key[0]] * partners[r.key]) for r in rows])


def response(rows):
    return np.array([r.y for r in rows], float)


def features(rows):
    return np.array([r.variables for r in rows], float)


def logistic(z):
    return np.exp(-np.logaddexp(0., -z))


def fit(rows):
    w, y, x = weights(rows), response(rows), features(rows)
    mu = w @ x
    sd = np.sqrt(w @ ((x - mu)**2))
    keep = np.ptp(x, axis=0) > 0

    def design(matrix):
        return np.column_stack((np.ones(len(matrix)), ((matrix - mu)[:, keep] / sd[keep])))

    X = design(x)
    coef = np.zeros(X.shape[1])
    penalty = np.diag([0.] + [.02] * (len(coef) - 1))
    for _ in range(100):
        p = logistic(X @ coef)
        grad = X.T @ (w*(p-y)) + penalty @ coef
        if max(abs(grad)) < 1e-12:
            break
        curvature = X.T @ ((w*p*(1-p))[:, None] * X) + penalty
        coef -= np.linalg.solve(curvature, grad)
    else:
        raise ArithmeticError("logistic fit did not converge")
    f = w @ [r.turn for r in rows]
    print("Turn frequency", f"{f:.6f}", "coefficients", fmt(coef))
    return lambda rows: logistic(design(features(rows)) @ coef), f


def fmt(values):
    return " ".join(f"{v:+.7f}" for v in values)


def tally(label, rows):
    turn_files = len({r.key[0] for r in rows if r.turn})
    by_cue = [[r.y for r in rows if r.turn == cue] for cue in (True, False)]
    print(label, len(rows), "pairs,", len({r.key for r in rows}), "targets,",
          len({r.key[0] for r in rows}), "files,", turn_files, "turn files,",
          "reversals new/sustained", *(f"{sum(y)}/{len(y)}" for y in by_cue))
    return all(by_cue) and len(set(response(rows))) == 2 and turn_files >= 3


def losses(rows, model):
    predict, f = model
    p, y = predict(rows), response(rows)
    step = .1 * (1 - p)
    d = np.array([r.turn for r in rows]) * step
    spread = f * step
    err = np.array([(y - p)**2, (y - p - d)**2, (y - p - spread)**2]).T
    gains = err[:, [0, 2]] - err[:, [1]]
    test = np.array([(d-x) * (2*(y-p)-d-x) for x in (0, spread)]).T
    check(np.allclose(gains, test, rtol=0, atol=1e-12), "score checks differ")
    return np.column_stack((err, gains))


def show(label, rows, model):
    enough = tally(label, rows)
    if not rows:
        return enough, None
    score = weights(rows) @ losses(rows, model)
    print(" ", fmt(score))
    return enough, score[-2:]


def amplitude(rows, model, uniform):
    """Exploration after seeing the 2019-20 near tie. Do smaller steps work?"""
    predict, f = model
    w, p, y = weights(rows), predict(rows), response(rows)
    a = (1-p) * [r.turn for r in rows]
    plain = (y - uniform)**2
    print(f"  Constant training rate {uniform:.6f}, Brier {w @ plain:.7f}")
    for label, other in (("history", 0), ("spread", (1-p)*f)):
        linear = w @ (2*(a-other)*(y-p))
        quadratic = w @ (a*a-other*other)
        print(f"  vs {label}: linear {linear:+.9f}, quadratic {quadratic:+.9f},",
              f"nonzero root {linear / quadratic:+.7f}" if quadratic else "no quadratic term")
    hot = w * losses(rows, model)[:, 3]
    for label, idx in (("largest win", np.argmax(hot)), ("largest loss", np.argmin(hot))):
        r = rows[idx]
        print(" ", label, r.key[0][0].isoformat(), r.key[0][2], "A,B,minute", r.source, *r.key[1:],
              f"predicted {p[idx]:.6f} observed {int(r.y)} weighted gain {hot[idx]:+.6f}")


def blocks(rows, model):
    # A file crossing UTC midnight ties the dates together even across devices.
    items = []
    end = None
    for r in sorted(rows, key=lambda r: r.start):
        if end is None or r.start.date() > end:
            items.append([])
        items[-1].append(r)
        end = (r.start + timedelta(seconds=1799)).date()
    totals, counts = [], []
    print("UTC group, files, pairs, turn pairs, gains")
    for block in items:
        v = weights(block) @ losses(block, model)[:, -2:]
        n = len({r.key[0] for r in block})
        print(block[0].start.date(), n, len(block), sum(r.turn for r in block), fmt(v))
        totals.append(n * v)
        counts.append(n)
    totals, counts = np.asarray(totals), np.asarray(counts)
    pooled = totals.sum(axis=0) / counts.sum()
    check(np.allclose(pooled, weights(rows) @ losses(rows, model)[:, -2:]), "block weighting")
    omitted = (totals.sum(axis=0)-totals) / (counts.sum()-counts[:, None])
    print("Deletion minima", fmt(omitted.min(axis=0)), "maxima", fmt(omitted.max(axis=0)))
    rng = np.random.default_rng(2331)
    index = rng.integers(len(items), size=(50000, len(items)))
    draws = totals[index].sum(axis=1) / counts[index].sum(axis=1, keepdims=True)
    lo, hi = np.percentile(draws, [2.5, 97.5], axis=0)
    print("Lower", fmt(lo), "upper", fmt(hi))
    return lo


def main():
    dates, other = {}, read_inputs()
    data = {season: sample(season, other, dates) for season in EXPECTED}
    print("Brier scores: history, turn update, spread update, gains over history and spread")
    training = data.pop(FIT)
    support = [tally("Fit", training)]
    model = fit(training)
    gains = []
    for season, rows in data.items():
        ok, gain = show(season, rows, model)
        support.append(ok)
        gains.append(gain)
    test = sum(data.values(), [])
    show("Pooled", test, model)
    lo = blocks(test, model)
    if not all(support):
        print("INSUFFICIENT SUPPORT")
    elif np.any(np.array(gains) <= 0):
        print("FAILED")
    elif np.all(lo > 0):
        print("LEAD")
    else:
        print("UNRESOLVED")
    for kind in ("five", "concordant"):
        for label, rows in list(data.items()) + [("pooled", test)]:
            show(kind+" "+label, [r for r in rows if getattr(r, kind)], model)
    print("After scoring: constant forecast, multiplier sensitivity and extreme rows")
    for label, rows in data.items():
        print(label)
        amplitude(rows, model, float(weights(training) @ response(training)))


if __name__ == "__main__":
    main()
