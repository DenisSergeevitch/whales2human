"""Whales an hour apart, too far to be one: are they alike in depth at Savannah Deep and Wilmington? See plan.md.
python3 hour.py count    python3 hour.py power    python3 hour.py score    python3 hour.py after"""
import csv
import hashlib
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "depth-elsewhere"), str(HERE.parent / "day-intervals")]
import cover  # noqa: E402
import elsewhere as E  # noqa: E402

SHA = {"elsewhere.csv": "f8af1942dd0ee5ee5f1e9cb0b67ad1c671f9f78a1b66052b608c37ddad77fdda",
       "escarpment.csv": "90672c8edeebb5747bbce6c483d643c7ef253e527d737d2e614107bc1fcbe5d7"}
HOURS, DRAWS, TRIES = (0.2, 1.5), 20_000, 300
VERSIONS = "plain", "against the place"


def whales(name):
    path = HERE.parent / "depth-elsewhere" / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA[name]:
        raise SystemExit(name + ": input digest differs")
    W = E.load(path)
    rows = list(csv.DictReader(open(path)))
    W.hour = np.array([(datetime.strptime(r["file"], "%Y%m%dT%H%M%S") - datetime(2017, 1, 1)).total_seconds() / 3600 for r in rows])
    d = W.plain()
    W.d = {"plain": d, "against the place": W.strangers(d)}
    return W


def partners(W, hours=HOURS, speed=2.0, extra=0.0, far=True, same=False):
    """whale and partner, as two lists. Far: further apart than a whale swims in the time, never less than in 20 minutes"""
    at = np.stack([W.x, W.y], 1)
    I, J = [], []
    for n in range(len(W.z)):
        gap = abs(W.hour - W.hour[n])
        ok = (W.station == W.station[n]) & (abs((W.a - W.a[n] + 180) % 360 - 180) >= E.APART)
        ok &= (W.file == W.file[n]) if same else (W.file != W.file[n]) & (gap >= hours[0]) & (gap <= hours[1])
        if far:
            ok &= np.hypot(*(at - at[n]).T) >= speed * 3600 * np.maximum(gap, 1 / 3) + extra
        k = np.flatnonzero(ok)
        I.extend([n] * len(k)), J.extend(k)
    return np.array(I, int), np.array(J, int)


def by_day(W, d, pairs):
    """station-day -> the two sums of the score. Every whale once, weighing 1 / sqrt(whales of its day)"""
    i, j = pairs
    m = np.isfinite(d[i]) & np.isfinite(d[j])
    i, j = i[m], j[m]
    n = np.bincount(i, minlength=len(d))
    mean = np.bincount(i, d[i] * d[j], minlength=len(d))[n > 0] / n[n > 0]
    days, k = np.unique(W.day[n > 0], return_inverse=True)
    w = 1 / np.sqrt(np.bincount(k)[k])
    return days, np.bincount(k, w * mean), np.bincount(k, w), int((n > 0).sum()), len(i)


def interval(top, weight, factor, draws=DRAWS):
    z = np.random.default_rng(0).integers(len(top), size=(draws, len(top)))
    v = top.sum() / weight.sum()
    lo, hi = np.percentile(top[z].sum(1) / weight[z].sum(1), [2.5, 97.5])
    return v, lo, hi, v - factor * (v - lo), v + factor * (hi - v)


def say(name, W, d, pairs, factor=None):
    days, top, weight, whales_, n = by_day(W, d, pairs)
    if len(days) < 3:
        return print(f"   {name:44s} {whales_} whales on {len(days)} station-days, too few")
    f = factor or cover.factor(weight)
    v, lo, hi, a, b = interval(top, weight, f)
    print(f"   {name:44s} {v:+.2f} ({lo:+.2f} to {hi:+.2f}), widened x{f:.2f} ({a:+.2f} to {b:+.2f}); {whales_} whales, {n} pairs, {len(days)} station-days")
    return v, a, b


def lines(B, P):
    """half of the score of Blake Escarpment, each version"""
    out = {}
    for t in VERSIONS:
        _, top, weight, _, _ = by_day(B, B.d[t], P)
        out[t] = top.sum() / weight.sum() / 2
    return out


def verdict(q, line):
    """q: version -> (widened lower end, widened upper end)"""
    if all(q[t][0] > 0 for t in VERSIONS):
        return "HELD"
    return "CONTRADICTED" if any(q[t][1] < line[t] for t in VERSIONS) else "UNDECIDED"


def count(W, P):
    days, _, weight, n, pairs = by_day(W, np.zeros(len(W.z)), P)
    print(f"Savannah Deep and Wilmington: {len(W.z)} whales, {n} with a partner, {pairs} pairs, {len(days)} station-days, worth {weight.sum() ** 2 / (weight ** 2).sum():.1f} equal ones")
    for s in ("sav", "wil"):
        m = np.array([x.startswith(s) for x in days])
        print(f"   {s}: {m.sum()} station-days")


def power(W, P, B, Q):
    target = by_day(W, np.zeros(len(W.z)), P)[3]
    weights = {t: by_day(W, W.d[t], P)[2] for t in VERSIONS}                  # weights only, no depth is compared
    factor = {t: cover.factor(weights[t]) for t in VERSIONS}
    line = lines(B, Q)
    print("Blake Escarpment, the whole of it (known before):")
    for t in VERSIONS:
        say(t, B, B.d[t], Q)
    print(f"line: plain {line['plain']:+.2f}, against the place {line['against the place']:+.2f}; factors " + ", ".join(f"{factor[t]:.2f}" for t in VERSIONS))
    rng = np.random.default_rng(1)
    for label, deal in (("as at Blake Escarpment", False), ("depths dealt anew, nothing to find", True)):
        got = []
        for _ in range(TRIES):
            d = {t: B.d[t] for t in VERSIONS}
            if deal:
                order = rng.permutation(len(B.z))
                d = {t: B.d[t][order] for t in VERSIONS}
            q = {}
            S = {t: by_day(B, d[t], Q) for t in VERSIONS}
            per = by_day(B, np.zeros(len(B.z)), Q)
            count_by_day = dict(zip(per[0], np.bincount(np.unique(B.day[np.unique(Q[0])], return_inverse=True)[1])))
            chosen, n = [], 0
            while n < target:
                day = per[0][rng.integers(len(per[0]))]
                chosen.append(day)
                n += count_by_day[day]
            for t in VERSIONS:
                days, top, weight, _, _ = S[t]
                at = {x: k for k, x in enumerate(days)}
                k = np.array([at[x] for x in chosen if x in at])
                q[t] = interval(top[k], weight[k], factor[t], 2000)[3:]
            got.append(verdict(q, line))
        print(f"{label}: " + ", ".join(f"{v} {got.count(v)}" for v in ("HELD", "CONTRADICTED", "UNDECIDED")) + f" of {TRIES}")


def score(W, P, B, Q):
    line = lines(B, Q)
    print(f"line: plain {line['plain']:+.2f}, against the place {line['against the place']:+.2f}")
    q = {t: say(t, W, W.d[t], P)[1:] for t in VERSIONS}
    print("->", verdict(q, line))


def after(W):
    def both(name, pairs):
        for t in VERSIONS:
            say(f"{name}, {t}", W, W.d[t], pairs)

    print("without a vote")
    both("1.5 to 6 hours", partners(W, (1.5, 6)))
    both("three days or more", partners(W, (72, 1e9)))
    both("0.2 to 1.5 hours, no far rule", partners(W, far=False))
    both("1.5 to 6 hours, no far rule (added after)", partners(W, (1.5, 6), far=False))
    both("three days or more, no far rule (added after)", partners(W, (72, 1e9), far=False))
    print(f"   farthest two places of one site: " + ", ".join(f"{s} {max(np.hypot(W.x[W.station == s] - x, W.y[W.station == s] - y).max() for x, y in zip(W.x[W.station == s], W.y[W.station == s])) / 1000:.1f} km" for s in ("sav", "wil")))
    both("far rule with 1 km added", partners(W, extra=1000))
    both("far rule at 2.5 m/s", partners(W, speed=2.5))
    both("same recording, 2.4 km apart", partners(W, same=True))
    P = partners(W)
    for t in VERSIONS:
        days, top, weight, _, _ = by_day(W, W.d[t], P)
        for s in ("sav", "wil"):
            m = np.array([x.startswith(s) for x in days])
            v, lo, hi, a, b = interval(top[m], weight[m], cover.factor(weight[m]))
            print(f"   {s} alone, {t:30s} {v:+.2f} widened ({a:+.2f} to {b:+.2f}), {m.sum()} station-days")
        m = np.arange(len(days)) != np.argmax(weight)
        v, lo, hi, a, b = interval(top[m], weight[m], cover.factor(weight[m]))
        print(f"   without the heaviest station-day, {t:18s} {v:+.2f} widened ({a:+.2f} to {b:+.2f})")
        # same recording less an hour apart, on the station-days that have both
        S = by_day(W, W.d[t], partners(W, same=True))
        common = np.intersect1d(S[0], days)
        a_, b_ = np.isin(S[0], common), np.isin(days, common)
        x, y = S[1][a_] / S[2][a_], top[b_] / weight[b_]
        w = np.minimum(S[2][a_], weight[b_])
        v, lo, hi, a, b = interval(w * (x - y), w, cover.factor(w))
        print(f"   same recording less 0.2 to 1.5 hours, {t:18s} {v:+.2f} widened ({a:+.2f} to {b:+.2f}), {len(common)} station-days")


def main():
    W = whales("elsewhere.csv")
    P = partners(W)
    what = sys.argv[1]
    if what == "count":
        return count(W, P)
    if what == "after":
        return after(W)
    B = whales("escarpment.csv")
    {"power": power, "score": score}[what](W, P, B, partners(B))


if __name__ == "__main__":
    main()
