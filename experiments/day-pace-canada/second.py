"""The second program for plan.md: written from the text of the plan by another agent.

  python3 second.py score TABLES      the one score, second whales included, some six minutes
  python3 second.py spread TABLES     do the stations differ more than chance? From a description in words, after the score

Its author had reviewed the plan. Of day_pace.py only `answer` and `turn` were read before the score, to compare
them with the rule in the text. The rest of day_pace.py, chain.py, before.py and after.py was not read before the numbers were compared.
TABLES as in plan.md. Needs numpy and numba.
"""
import datetime
import gzip
import json
import pathlib
import re
import sys
import zlib
from multiprocessing import get_context

import numpy as np
from numba import njit

EAST = {"386": -54.19047, "507": -54.19012, "376": -53.46022, "504": -53.46050, "377": -49.19638, "506": -49.19592,
        "384": -53.27441, "510": -53.27477, "383": -48.73373, "505": -48.73358, "385": -49.38087, "509": -46.52543}
NEW_YEAR = datetime.datetime(2016, 1, 1, tzinfo=datetime.UTC).timestamp()
EDGE, NOISY_DAY, NOISY_EVENING, COMPANY = np.log(0.965), 0.0055, 0.0032, 0.18


# ---- the chain, the echoes and the second whale, from the texts of T-2184, T-2565 and plan.md

@njit
def best(t, h, r):
    """Value and places of the best chain. h: heights compared from click to click, r: what a peak earns"""
    n, wide = len(t), 64
    value = np.full((n, wide), -1e9)  # [j, j - i - 1] is the best chain that ends with the clicks i and j
    pace = np.zeros((n, wide))
    before = np.full((n, wide), -2, np.int64)
    start, start_from = np.zeros(n), np.full(n, -1, np.int64)
    end, end_pair = np.zeros(n), np.full(n, -1, np.int64)
    for j in range(n):
        top, at = 0.0, -1
        i = j - 1
        while i >= 0 and t[j] - t[i] <= 10.0:
            if t[j] - t[i] > 2.2 and end[i] - 4 > top:
                top, at = end[i] - 4, i
            i -= 1
        start[j], start_from[j] = r[j] + top, at
        end[j], end_pair[j] = start[j], -1
        i = j - 1
        while i >= 0 and t[j] - t[i] <= 2.2:
            gap, k = t[j] - t[i], j - i - 1
            if gap >= 0.35 and k < wide:
                jump = min(((h[j] - h[i]) / 5) ** 2 / 2, 3.0)
                for m in (1, 2):
                    p, extra = np.log(gap / m), 1.5 * (m - 1)
                    v, f = start[i] - 1 - extra, -1
                    for q in range(wide):
                        if value[i, q] > -1e8:
                            c = value[i, q] - min(((p - pace[i, q]) / 0.1) ** 2 / 2, 4.0) - extra
                            if c > v:
                                v, f = c, q
                    v += r[j] - jump
                    if v > value[j, k]:
                        value[j, k], pace[j, k], before[j, k] = v, p, f
                if value[j, k] > end[j]:
                    end[j], end_pair[j] = value[j, k], k
            i -= 1
    j = int(np.argmax(end))
    total, chain, k = end[j], [j], end_pair[j]
    while True:
        if k >= 0:
            i = j - k - 1
            k = before[j, k]
            j = i
            chain.append(j)
        else:
            if start_from[j] < 0:
                break
            j = start_from[j]
            chain.append(j)
            k = end_pair[j]
    return total, np.array(chain[::-1])


def whale(t, h, seed):
    """Is the best chain of these peaks a whale?"""
    if len(t) < 25:
        return False
    g = 1.5 * (h - 5)
    r = np.minimum(g / 15, 2.0)
    value, k = best(t, g, r)
    u = t[k]
    if len(u) < 25 or u[-1] - u[0] <= 20:
        return False
    if not 0.004 <= np.median(abs(np.diff(np.log(np.diff(u))))) <= 0.15:
        return False
    rng, most = np.random.default_rng(seed), 0.0
    for _ in range(5):
        s = t + rng.uniform(-0.5, 0.5, len(t))
        o = np.argsort(s, kind="stable")
        most = max(most, best(s[o], g[o], r[o])[0])
    return value > 1.5 * most


def echoes(chain, t, seconds=59.9):
    """True for the peaks t that are echoes of the chain"""
    gone, middle = np.zeros(len(t), bool), chain.mean()
    for _ in range(4):
        left = np.flatnonzero(~gone)
        u = t[left]
        if not len(u):
            break
        i = np.searchsorted(chain, u, "right")
        lag, who, at = [], [], []
        for back in range(1, 5):
            j = i - back
            v = np.where(j >= 0, u - chain[np.maximum(j, 0)], -1)
            ok = (j >= 0) & (v >= 0.004) & (v <= 2)
            lag.append(v[ok])
            who.append(np.flatnonzero(ok))
            at.append(u[ok] - middle)
        lag, who, at = map(np.concatenate, (lag, who, at))
        if not len(lag):
            break
        top = (0, None)
        for change in np.arange(-25, 26) * 0.0001:
            z = lag - change * at
            o = np.argsort(z)
            y = z[o]
            n = np.searchsorted(y, y + 0.012, "right") - np.arange(len(y))
            a = int(n.argmax())
            if n[a] > top[0]:
                top = (n[a], who[o[a:a + n[a]]])
        hit = np.unique(top[1])
        if len(hit) - len(chain) * 0.012 * len(u) / seconds < len(chain) / 5:
            break
        gone[left[hit]] = True
    return gone


def second(t, h, chain, seed):
    """Is there a second whale beside the chain?"""
    far = np.min(abs(t[:, None] - chain[None]), 1) > 0.001
    t, h = t[far], h[far]
    if len(t) < 25:
        return False
    e = echoes(chain, t)
    return whale(t[~e], h[~e], seed)


# ---- the tables

def steady(t):
    d = np.diff(t)
    e, d = d[:-1], d[1:]
    return d[(d >= 0.35) & (d <= 2) & (e >= 0.35) & (e <= 2) & (abs(d / e - 1) < 0.2)]


def read(job):
    """One row for each recording: station, device, start, short, shots, pieces with a whale, steady intervals, pace, share with a second whale"""
    path, company = job
    out = []
    for line in gzip.open(path, "rt"):
        r = json.loads(line)
        name = r["file"]
        station, device = re.search(r"(stn\d+)_amar(\d+)", name).groups()
        t = datetime.datetime.strptime(re.search(r"(\d{8}T\d{6})Z", name)[1], "%Y%m%dT%H%M%S").replace(tzinfo=datetime.UTC).timestamp()
        if r.get("short") or "pieces" not in r:
            out.append((station, device, t, 1, 0, 0, 0, np.nan, np.nan))
            continue
        chains = [(i, np.array(q["tc"])) for i, q in enumerate(r["pieces"]) if q]
        d = np.concatenate([steady(c) for _, c in chains]) if chains else np.zeros(0)
        share = np.nan
        if company and "peaks" in r and len(chains) >= 3:
            seed = zlib.crc32(name.encode()) % 2**31
            share = np.mean([second(np.array(r["peaks"][i][0], float), np.array(r["peaks"][i][1], float), c, seed + i) for i, c in chains])
        out.append((station, device, t, 0, len(r["shots"]), len(chains), len(d), np.log(np.median(d)) if len(d) else np.nan, share))
    return out


def load(folder, company):
    files = sorted(pathlib.Path(folder).glob("*/*part-*.jsonl.gz"))
    with get_context("spawn").Pool(4) as pool:
        rows = [r for part in pool.imap(read, [(f, company) for f in files]) for r in part]
    station, device, *rest = zip(*rows)
    t, short, shots, whales, n, pace, share = np.array(rest, float)
    station, device, short = np.array(station), np.array(device), short > 0
    there, loud = np.zeros(len(t), int), np.zeros(len(t), int)  # recordings of the station in the 63 minutes before, and those with 8 shots or more
    for s in np.unique(station):
        k = np.flatnonzero(station == s)
        k = k[np.argsort(t[k])]
        a, b = np.searchsorted(t[k], t[k] - 63 * 60, "left"), np.searchsorted(t[k], t[k], "left")
        c = np.r_[0, np.cumsum((shots[k] >= 8) & ~short[k])]
        there[k], loud[k] = b - a, c[b] - c[a]
    count = ~short & (shots < 8) & (whales >= 3) & (n >= 60) & (there >= 3) & (loud == 0)
    middle = t + 339
    solar = middle / 3600 + np.array([EAST[d] for d in device]) / 15
    return dict(station=station, device=device, t=middle, solar=solar, week=weeks(middle), count=count, pace=pace, share=share)


def weeks(t):
    return np.floor((t - NEW_YEAR) / 604800).astype(int)


def sides(hour):
    return (hour >= 6) & (hour < 15), hour >= 18


# ---- the measure and the rule

def usual(v, t, device, ok):
    """v less the mean of the recordings of the same device within less than 180 hours, five or more"""
    out = np.full(len(v), np.nan)
    for d in np.unique(device):
        k = np.flatnonzero((device == d) & ok)
        k = k[np.argsort(t[k])]
        s = np.r_[0, np.cumsum(v[k])]
        a, b = np.searchsorted(t[k], t[k] - 648000, "right"), np.searchsorted(t[k], t[k] + 648000, "left")
        out[k] = np.where(b - a >= 5, v[k] - (s[b] - s[a]) / (b - a), np.nan)
    return out


def contrast(r, device, week, hour):
    """Mean by day less mean in the evening, 95% from 4,000 draws of weeks of a device, recordings by day, in the evening, weeks"""
    day, evening = sides(hour)
    k = np.isfinite(r) & (day | evening)
    _, w = np.unique(np.c_[device[k].astype(int), week[k]], axis=0, return_inverse=True)
    w, d, e = w.ravel(), day[k], evening[k]
    n = w.max() + 1
    z = np.array([np.bincount(w, q, n) for q in (r[k] * d, d * 1.0, r[k] * e, e * 1.0)])
    less = lambda s: s[0] / s[1] - s[2] / s[3]
    draws = less(z[:, np.random.default_rng(0).integers(n, size=(4000, n))].sum(2))
    return less(z.sum(1)), *np.percentile(draws, (2.5, 97.5)), int(d.sum()), int(e.sum()), int(n)


def rule(r, c, slow):
    _, lo, hi, _, _, n = r
    up, down = COMPANY * max(c[2], 0), COMPANY * min(c[1], 0)
    low = lo + down - NOISY_EVENING
    if n < 10:
        return "no verdict"
    if hi < 0 and hi + up < -NOISY_DAY and slow[2] < -NOISY_DAY:
        return "yes, but under 5%" if low > EDGE else "yes"
    if lo > 0 and low > 0:
        return "the opposite"
    if lo <= 0 <= hi and low > EDGE:
        return "no, 5% excluded"
    return "not clear"


def turn(r):
    _, lo, hi, *_ = r
    if hi < 0:
        return (-NOISY_DAY - hi) / COMPANY
    return ((0 if lo > 0 else EDGE) + NOISY_EVENING - lo) / COMPANY


def say(name, r):
    per = [100 * np.expm1(v) for v in r[:3]]
    print(f"{name}: {r[0]:+.5f} ({r[1]:+.5f} to {r[2]:+.5f}) in the logarithm, {per[0]:+.2f}% ({per[1]:+.2f} to {per[2]:+.2f}), {r[3]} by day, {r[4]} in the evening, {r[5]} weeks")


def score(folder):
    d = load(folder, True)
    hour, count = d["solar"] % 24, d["count"]
    day, evening = sides(hour)
    print(f"recordings that count: {count.sum()} at any hour, {(count & day).sum()} by day, {(count & evening).sum()} in the evening")
    pace = usual(d["pace"], d["t"], d["device"], count)
    main = contrast(pace, d["device"], d["week"], hour)
    say("all", main)
    slow = contrast(np.where(np.exp(d["pace"]) >= 1.4, np.nan, pace), d["device"], d["week"], hour)
    say("without 1.4 s or more", slow)
    full = np.isfinite(d["share"])
    c = contrast(usual(d["share"], d["t"], d["device"], full), d["device"], d["week"], hour)
    print(f"recordings with all peaks: {full.sum()} at any hour, {(full & day).sum()} by day, {(full & evening).sum()} in the evening")
    print(f"a second whale noticed, by day less in the evening: {100 * c[0]:+.2f} points ({100 * c[1]:+.2f} to {100 * c[2]:+.2f}), {c[3]} by day, {c[4]} in the evening, {c[5]} weeks")
    print(f"answer: {rule(main, c, slow)}")
    print(f"from the lower end, corrected, to the line for 5%: {main[1] + COMPANY * min(c[1], 0) - NOISY_EVENING - EDGE:+.5f}. It would turn at {100 * turn(main):+.2f} points of company")


# ---- the stations, after the score

def spread(folder, times=5000):
    d = load(folder, False)
    pace = usual(d["pace"], d["t"], d["device"], d["count"])
    k = np.isfinite(pace)
    pace, station, device, t, solar, week = pace[k], d["station"][k], d["device"][k], d["t"][k], d["solar"][k], d["week"][k]
    hour = solar % 24
    names, at = np.unique(station, return_inverse=True)
    place = np.unique(np.char.add(station, device), return_inverse=True)[1]
    size = np.bincount(at)
    print(f"{len(pace)} recordings at any hour")

    def gaps(h):
        mean = lambda q: np.bincount(at[q], pace[q], len(names)) / np.bincount(at[q], minlength=len(names))
        a, b = sides(h)
        return mean(a) - mean(b)

    def apart(v, use):
        w = size[use] / size[use].sum()
        return np.sqrt((w * (v[use] - w @ v[use]) ** 2).sum())

    for s in names:
        q = station == s
        say(s, contrast(pace[q], device[q], week[q], hour[q]))
    q = station == "stn16"
    say("stn16 if its clock were 3.5 h behind", contrast(pace[q], device[q], weeks(t[q] + 3.5 * 3600), (hour[q] + 3.5) % 24))

    real, sets = gaps(hour), (("six stations", np.arange(len(names))), ("without station 16", np.flatnonzero(names != "stn16")))
    for name, unit in (("week", week), ("day by the sun", np.floor(solar / 24).astype(int)), ("day in UTC", np.floor(t / 86400).astype(int))):
        _, g = np.unique(np.c_[place, unit], axis=0, return_inverse=True)
        g, rng = g.ravel(), np.random.default_rng(16339)
        chance = [gaps((hour + rng.uniform(0, 24, g.max() + 1)[g]) % 24) for _ in range(times)]
        for lab, use in sets:
            x, r = np.array([apart(v, use) for v in chance]), apart(real, use)
            print(f"each {name} of a device turned by itself, {lab}: apart by {r:.4f}, by chance {np.median(x):.4f}, 95% below {np.percentile(x, 95):.4f}, as far or farther {(x >= r).sum()} of {times}")


if __name__ == "__main__":
    {"score": score, "spread": spread}[sys.argv[1]](sys.argv[2])
