#!/usr/bin/env python3
"""The gap foretold from the temperature, on clicks nobody has measured. See forecast-plan.md.

forecast.py known SOUND      the measure on the recordings opened for T-3654, named RECORDER.TIME.flac: known-pieces.csv and what the forecast rests on
forecast.py water            VAC2018-506-floor.csv, the temperature at the floor from June to November 2018
forecast.py power            what the test can see
forecast.py hear PIECES      the measure on the pieces of VAC2018-506. Only after the plan is public
forecast.py score            the verdict
"""
import collections
import csv
import gzip
import pathlib
import sys
import urllib.parse
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

import numpy as np
from scipy.stats import t as student

import after
import warmth

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "results"
sys.path.insert(0, str(HERE.parent / "virginia-summer"))

NEW, FOLDER, FLOOR = "VAC2018-506", "en626-vac-55144", ("2018062020", "2018111208")     # hours at the floor, a few left out at both ends
SAME = "VAC2018-510"                # the recorder of the next year at the same site
GAP = 3.0, 6.4                      # ms between the two beats
TWIN, THIRD, BEST = 0.3, 0.15, 0.85  # least likeness of the second beat, greatest of a third one, least share of the best likeness at any other gap
ROW, PULSES, MOST = 12, 6000, 1500   # least clicks of a row; loud and double pulses looked at in a piece, the loudest first
FINE = 8                            # steps in a sample of 1/8 ms
SLOPE, STEEP, FLAT, HALF = -0.047, -0.053, -0.040, -0.023     # the forecast, from both known recorders with this measure, the ends of its interval, and about half of it
WARM, FAR = 11.0, 0.02              # degrees at which the level is given; half of the distance between the levels of the two known recorders
FACTOR = {m: v for m, v in enumerate(student.ppf(0.975, np.r_[1, 1, np.arange(1, 40)]))}     # for m blocks
NIGHTS, PIECES = 20, 60             # with fewer there is no verdict
TRIALS = 1000


# ---- one piece

def gaps(x, rate):
    """Time and gap in ms of every double pulse, the gap to 1/64 ms"""
    import summer
    from scipy.signal import find_peaks, hilbert
    y, e, back = summer.heard(x, rate); loud = e / back; at, _ = find_peaks(loud, height=10 ** (summer.LOUD / 20), distance=int(summer.APART * summer.FS)); at = at[(at > 200) & (at < len(y) - 400)]
    at = np.sort(at[np.argsort(-loud[at], kind="stable")[:PULSES]]); edge = np.r_[np.hanning(16)[:8], np.ones(196), np.hanning(32)[16:]]; ms = np.arange(125 * FINE) / (summer.FS * FINE) * 1000; out = [np.zeros((0, 2))]
    low, high, near, far = np.searchsorted(ms, (2.8, 6.6, 1.5, 9.0))
    for k in range(0, len(at), 1000):
        some = at[k:k + 1000]; q = np.fft.irfft(abs(np.fft.rfft(np.stack([y[i - 80:i + 140] for i in some]) * edge, 1024, axis=1)) ** 2, 1024 * FINE, axis=1)[:, :len(ms)]; q /= q[:, :1] + 1e-20
        top = low + abs(hilbert(q, axis=1))[:, low:high].argmax(1); j = np.array([t - 2 * FINE + v[t - 2 * FINE:t + 2 * FINE + 1].argmax() for v, t in zip(q, top)]); like = q[np.arange(len(q)), j]
        third = np.array([v[2 * i - 3 * FINE:2 * i + 3 * FINE + 1].max(initial=-1) for v, i in zip(q, j)]); ok = (ms[j] > GAP[0]) & (ms[j] < GAP[1]) & (like > TWIN) & (third < THIRD) & (like >= BEST * q[:, near:far].max(1)); out.append(np.c_[some / summer.FS, ms[j]][ok])
    d = np.concatenate(out)
    if len(d) > MOST: d = d[np.sort(np.argsort(-loud[np.round(d[:, 0] * summer.FS).astype(int)], kind="stable")[:MOST])]
    return d


def piece(path):
    import summer
    name, rec = path.stem.split(".")[:2]; x, rate, _ = summer.first_piece(path); d = gaps(x, rate); row = summer.rows(d[:, 0], *summer.STEP, summer.EVEN)[0] if len(d) > 1 else 0
    return name, rec, len(d), row, f"{np.median(d[:, 1]):.4f}" if len(d) else ""


def measure(paths, target):
    with ProcessPoolExecutor(4) as pool: got = sorted(pool.map(piece, paths, chunksize=8))
    with open(target, "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["recorder", "recording", "double", "row", "gap"]); w.writerows(got)
    return got


# ---- pieces with a row, and the water

def table(path, name, months=("03", "07")):
    x = sorted((r["recording"], float(r["gap"])) for r in csv.DictReader(open(path)) if r["recorder"] == name and int(r["row"]) >= ROW and months[0] <= r["recording"][4:6] <= months[1])
    return at([a for a, _ in x], np.log([b for _, b in x]))


def at(recordings, gap=None):
    t = np.array([warmth.days(r, "%Y%m%dT%H%M%SZ") for r in recordings]) + 148.5 / 86400; noon = t - 0.5
    return dict(t=t, night=np.floor(noon) - np.floor(noon.min()), hour=noon % 1 * 24, gap=gap, recordings=recordings)


def summer_water():
    r = [r for r in csv.DictReader(open(OUT / f"{NEW}-floor.csv")) if FLOOR[0] <= r["hour"] <= FLOOR[1]]; return np.array([warmth.days(x["hour"], "%Y%m%d%H") + int(x["minute"]) / 1440 for x in r]), np.array([float(x["celsius"]) for x in r])


def forecast():
    """The line at the same site: log of the gap at WARM degrees, and without the temperature"""
    s = table(OUT / "known-pieces.csv", SAME); c = np.interp(s["t"], *after.water(OUT)[SAME]); return (s["gap"] - SLOPE * (c - WARM)).mean(), s["gap"].mean()


def known(sound):
    got = measure(sorted(pathlib.Path(sound).glob("*.flac")), OUT / "known-pieces.csv"); import summer
    away = [g for g in got if g[0][:3] != "VAC"]; day = [g for g in got if g[0][:3] == "VAC" and summer.sun(g[1]) > summer.DAY]
    print(f"{len(got)} opened recordings. A row of {ROW} in {sum(g[3] >= ROW for g in away)} of {len(away)} pieces of other places, in {sum(g[3] >= ROW for g in day)} of {len(day)} of Virginia Canyons by day")
    series = after.water(OUT); s = {n: table(OUT / "known-pieces.csv", n) for n in series}; part = lambda n: (s[n]["gap"], np.interp(s[n]["t"], *series[n]), warmth.season(s[n]), s[n]["night"])
    for tag, ns in [("both", list(s))] + [(n, [n]) for n in s]: print(f"  {tag}: {after.text(*warmth.slope([part(n) for n in ns]))}, {sum(len(s[n]['t']) for n in ns)} pieces with a row")
    for n in s: c = np.interp(s[n]["t"], *series[n]); print(f"  {n}: {np.exp((s[n]['gap'] - SLOPE * (c - WARM)).mean()):.3f} ms at {WARM:.0f} degrees with {100 * SLOPE:.1f}% per degree")
    a, b = forecast(); print(f"FORECAST for {NEW}: {np.exp(a):.3f} ms at {WARM:.0f} degrees, {100 * SLOPE:.1f}% per degree. Without the temperature: {np.exp(b):.3f} ms")


def water():
    k = warmth.files(FOLDER)
    with ThreadPoolExecutor(16) as pool: c = list(pool.map(lambda f: warmth.when(warmth.fetch(warmth.ARCHIVE + urllib.parse.quote(f), 124)), k))
    with open(OUT / f"{NEW}-floor.csv", "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(["hour", "minute", "celsius"]); w.writerows((f"20{a[-12:-4]}", m, f"{b:.3f}") for a, (m, b) in zip(k, c) if b is not None)
    t, c = summer_water(); print(f"{len(k)} files, {len(t)} hours at the floor, {c.min():.1f} to {c.max():.1f} degrees")


# ---- the test

def slope(y, c, a, night):
    """Slope and half width of its 95% interval: errors from blocks of 7 nights, Student's factor for their number, the middle one of the 7 nights a block can begin with"""
    y, c = warmth.rest(y, a), warmth.rest(c, a); b = (y @ c) / (c @ c); half = []
    for first in range(warmth.BLOCK):
        _, k = np.unique((night + first) // warmth.BLOCK, return_inverse=True); off = np.bincount(k, c * (y - b * c)); m = len(off); half.append(FACTOR[m] * np.sqrt(m / (m - 1) * (off @ off)) / (c @ c))
    return b, np.median(half)


def judge(s, series):
    c = np.interp(s["t"], *series); part = lambda first=None: (s["gap"], c, warmth.season(s, first), s["night"]); curve = slope(*part()); level = tuple(np.median([slope(*part(k)) for k in range(warmth.LEVEL)], 0))
    a = warmth.season(s); y = warmth.rest(s["gap"], a); z = warmth.rest(np.c_[warmth.moved(s, *series), c], a); r = y @ z / np.sqrt((y @ y) * (z * z).sum(0)); low = (r[:-1] <= r[-1]).mean()
    b, e = curve
    if max(b + e, sum(level)) < 0 and low < 0.05: v = "IT FOLLOWS, MORE THAN FORETOLD" if b + e < STEEP else "THE FORECAST HOLDS" if b <= HALF and b - e <= FLAT else "IT FOLLOWS, BUT LESS THAN FORETOLD"
    else: v = "THE FORECAST FAILS" if b - e > FLAT else "UNCLEAR"
    return curve, level, low, len(r) - 1, v


def line(s, series):
    """How far the nights lie from the two fixed forecasts: mean error of the line, and mean square errors of the line and of one gap for all"""
    a, b = forecast(); c = np.interp(s["t"], *series); k = np.unique(s["night"]); e, f = (np.array([v[s["night"] == n].mean() for n in k]) for v in (s["gap"] - a - SLOPE * (c - WARM), s["gap"] - b)); return e.mean(), (e**2).mean(), (f**2).mean(), len(k)


def new_nights(): return sorted(r["recording"] for r in csv.DictReader(gzip.open(HERE.parent / "virginia-summer/recordings.csv.gz", "rt")) if (r["set"], r["recorder"]) == ("night", NEW))


def noise():
    """Scatter of the known gaps around season and temperature: inside a night, from night to night, and how fast that is forgotten"""
    series = after.water(OUT); inside, apart = [], collections.defaultdict(list)
    for n in series:
        s = table(OUT / "known-pieces.csv", n); e = warmth.rest(s["gap"], np.c_[warmth.season(s), np.interp(s["t"], *series[n])]); gap = s["night"][:, None] - s["night"]
        for i, j in zip(*np.nonzero((gap <= 7) & (s["t"][:, None] > s["t"]))): apart[int(gap[i, j])].append(e[i] * e[j])
        inside += list(e * e)
    total = np.mean(inside); c = {k: np.mean(v) for k, v in sorted(apart.items())}; night = max(c[0], 0); keep = float(np.clip(np.mean([c[1], c[2]]) / night, 0, 0.9)) if night else 0.0
    return np.sqrt(max(total - night, 0)), np.sqrt(night), keep


def nights(rng, s, night, keep):
    """One made-up offset for every night, part of it kept on the next one"""
    u = [rng.normal(0, night)]
    for _ in range(int(s["night"].max())): u.append(keep * u[-1] + rng.normal(0, night * np.sqrt(1 - keep**2)))
    return np.array(u)[s["night"].astype(int)]


def power():
    rec = new_nights(); s = at(rec); series = summer_water(); c = np.interp(s["t"], *series); one, night, keep = noise(); rng = np.random.default_rng(4)
    print(f"{len(rec)} pieces on {len(set(s['night']))} nights, temperature 5/50/95% {'/'.join(f'{v:.1f}' for v in np.percentile(c, (5, 50, 95)))}, spread left after season and hour {warmth.rest(c, warmth.season(s)).std():.2f}\nscatter of the known gaps: {100 * one:.1f}% inside a night, {100 * night:.1f}% from night to night, {keep:.2f} of it left on the next one or two nights")
    for times in (1, 1.5):
        for share in (0.05, 0.37):
            print(f"\nscatter x {times}, a row in {share:.0%} of the pieces, {TRIALS} trials")
            for b in (0, -0.01, HALF, -0.035, -0.042, SLOPE, -0.06):
                got = collections.Counter(); found = []; inside = 0
                for _ in range(TRIALS):
                    k = np.sort(rng.choice(len(rec), int(share * len(rec)), replace=False)); u = nights(rng, s, night, keep)
                    now = {n: v[k] for n, v in s.items() if n in ("t", "night", "hour")}; now["gap"] = b * c[k] + times * (u[k] + rng.normal(0, one, len(k))); j = judge(now, series); got[j[-1]] += 1; found.append(j[0][0]); inside += abs(j[0][0] - b) <= j[0][1]
                print(f"  true {100 * b:+.1f}% per degree: found {100 * np.mean(found):+.1f} +- {100 * np.std(found):.1f}, true value inside the interval {inside / TRIALS:.0%} | " + ", ".join(f"{n} {v / TRIALS:.0%}" for n, v in got.most_common()), flush=True)
    power_level()


def power_level():
    s = at(sorted(new_nights())); c = np.interp(s["t"], *summer_water()); one, night, keep = noise(); rng = np.random.default_rng(5); print(f"\nthe level, a row in 37% of the pieces, {TRIALS} trials: how often it holds")
    for times in (1, 1.5):
        for b in (SLOPE, 0):
            told = []
            for off in (0, 0.01, 0.02, 0.03, 0.04):
                hit = 0
                for _ in range(TRIALS):
                    k = np.sort(rng.choice(len(c), int(0.37 * len(c)), replace=False)); e = off + (b - SLOPE) * (c - c.mean())[k] + times * (nights(rng, s, night, keep)[k] + rng.normal(0, one, len(k))); n = s["night"][k]; hit += abs(np.mean([e[n == i].mean() for i in np.unique(n)])) <= FAR
                told.append(f"{100 * off:.0f}% off {hit / TRIALS:.0%}")
            print(f"  scatter x {times}, true change {100 * b:+.1f}% per degree: " + ", ".join(told))


def hear(folder): print(len(measure(sorted(pathlib.Path(folder).glob(f"{NEW}.*.flac")), OUT / "new-pieces.csv")), "pieces measured, no gap shown")


def score():
    s, series = table(OUT / "new-pieces.csv", NEW, ("07", "09")), summer_water(); print(f"{NEW}: {len(s['t'])} pieces with a row on {len(set(s['night']))} nights")
    if len(set(s["night"])) < NIGHTS or len(s["t"]) < PIECES: return print(f"NO VERDICT, fewer than {NIGHTS} nights or {PIECES} pieces with a row")
    curve, level, low, m, v = judge(s, series); mean, with_, without, nights = line(s, series); c = np.interp(s["t"], *series)
    print(f"temperature 5/50/95% {'/'.join(f'{x:.1f}' for x in np.percentile(c, (5, 50, 95)))}, spread left after season and hour {warmth.rest(c, warmth.season(s)).std():.2f}\nslope: {after.text(*curve)}\n  a level for every {warmth.LEVEL} nights: {after.text(*level)}\n  as low on {low:.1%} of {m} wrong dates\nBY THE PLAN: {v}. {100 * SLOPE:.1f}% lies " + ("inside" if abs(curve[0] - SLOPE) <= curve[1] else "outside") + " the interval")
    print(f"level: the nights lie {100 * mean:+.1f}% from the line. {'THE LEVEL HOLDS' if abs(mean) <= FAR else 'THE LEVEL DOES NOT HOLD'}\n  told beside it, error of a night, root of the mean square: {100 * np.sqrt(with_):.1f}% with the temperature, {100 * np.sqrt(without):.1f}% with one gap for all, {nights} nights")


if __name__ == "__main__":
    steps = {"known": known, "water": water, "power": power, "hear": hear, "score": score}
    if len(sys.argv) < 2 or sys.argv[1] not in steps: sys.exit(__doc__)
    steps[sys.argv[1]](*sys.argv[2:])
