#!/usr/bin/env python3
"""Counted after the page had been read by reviewers. Nothing here was planned.

  later.py nights OUT            do trains of different nights come from one direction?
  later.py hours OUT             how much of the night and of the day is in the click tables at all, and the share of the night without that choice
  later.py rows OUT              which rows of the table rule were heard, and the days that lose the mark "sperm"
  later.py window OUT CLICKS SOUND    the rule of test C on every measured train with a window that begins earlier, and the early echoes
  later.py gap OUT               does the gap of the double click go with the pace? For each recorder, as @crimeacs asked in #3654, and inside single trains
  later.py pair CLICKS SOUND     two callers of one recording that @abarsegov asked about in #3654: the double click in both, and are they two?
  later.py cases NEXT CLICKS SOUND [TABLE.csv]    are the slow trains in the forecasts of T-3642 the double click, and its slope without those; NEXT is experiments/next-way-elsewhere of #3642
  later.py pitch OUT SOUND CLICKS AUDIO_2 AUDIO_3    the sound from 100 Hz on, single clicks under the rule of test C, and the chorus the same way"""
import collections
import csv
import datetime
import gzip
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction

import numpy as np

import after
import ticks

VAC = ticks.SETS["virginia"]
EARLY = 160          # samples, 10 ms: where the window of test C begins if the time in the table is that of the second beat
KIND = lambda i: "slow" if ticks.SLOW[0] <= i < ticks.SLOW[1] else "usual" if ticks.USUAL[0] <= i < ticks.USUAL[1] else None


def nights(out, near=5, apart=7, draws=2000):
    """A night runs from 17 to 17 UTC. One train of each night is drawn, pairs of nights 1 to 7 apart are compared."""
    rng = np.random.default_rng(6); by = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in ticks.read(pathlib.Path(out) / "virginia-all.csv"):
        if KIND(r["interval"]): by[KIND(r["interval"]), r["recorder"]][(datetime.datetime.strptime(r["recording"], "%Y%m%dT%H%M%SZ") - datetime.timedelta(hours=17)).toordinal()].append(r["bearing"])
    def share(kind, again):
        hit = n = 0
        for rec in VAC:
            days = np.array(sorted(by[kind, rec])); days = rng.choice(days, len(days)) if again else days; b = np.array([rng.choice(by[kind, rec][d]) for d in days]); gap = abs(days[:, None] - days[None]); use = np.triu(gap, 1) > 0; use &= gap <= apart
            hit += (abs(ticks.turn(b[:, None], b[None])) <= near)[use].sum(); n += use.sum()
        return hit / n
    got = {k: (np.mean([share(k, False) for _ in range(300)]), np.array([share(k, True) for _ in range(draws)])) for k in ("slow", "usual")}
    for k, (m, d) in got.items(): print(f"{k}: trains of two nights 1 to {apart} apart come from within {near} degrees in {m:.1%} ({np.percentile(d, 2.5):.1%} to {np.percentile(d, 97.5):.1%}) of pairs. By chance {2 * near / 360:.1%}")
    d = got["slow"][1] - got["usual"][1]; print(f"difference {np.percentile(d, 2.5):.1%} to {np.percentile(d, 97.5):.1%}")
    print("the fullest direction, picked after looking: the stretch of 15 nights and the 10 degrees that hold most slow trains")
    for rec in VAC:
        B, best = by["slow", rec], (0,)
        for start in sorted(B):
            b = np.array([x for d in range(start, start + 15) for x in B.get(d, [])])
            for way in range(-180, 180, 2):
                k = int((abs(ticks.turn(b, way)) <= near).sum()); best = max(best, (k, start, way, len(b)))
        k, start, way, n = best; span = range(start, start + 15); inside = sum(any(abs(ticks.turn(x, way)) <= near for x in B.get(d, [])) for d in span); u = [x for d in span for x in by["usual", rec].get(d, [])]
        print(f"{rec}, {datetime.date.fromordinal(start)} and 14 nights more, direction {way % 360}: {k} of {n} slow trains, on {inside} of the {sum(bool(B.get(d)) for d in span)} nights with any; usual trains {sum(abs(ticks.turn(x, way)) <= near for x in u)} of {len(u)}")


def hours(out):
    dark = lambda rec: after.sun(rec) < -0.8; spring = lambda t: "03" <= t[4:6] <= "07"; per = collections.defaultdict(lambda: np.zeros((3, 2))); month = collections.defaultdict(lambda: [0, 0])     # a day: recordings made, listened to, slow trains; by day and by night
    for n in VAC:
        for r in csv.DictReader(gzip.open(ticks.MINUTES / f"hours/{n}.csv.gz", "rt")):
            month[n, r["hour"][:6]][0] += int(r["recordings"]); month[n, r["hour"][:6]][1] += int(r["listened"])
            for m in ("01", "21", "41") if spring(r["hour"]) else (): per[n, r["hour"][:8]][0, int(dark(f"{r['hour']}{m}30Z"))] += int(r["recordings"]) / 3      # one begins every 20 minutes
        for r in csv.DictReader(gzip.open(ticks.MINUTES / f"recordings/{n}.csv.gz", "rt")):
            if spring(r["recording"]): per[n, r["recording"][:8]][1, int(dark(r["recording"]))] += 1
    for r in ticks.read(pathlib.Path(out) / "virginia-all.csv"):
        if ticks.SLOW[0] <= r["interval"] < ticks.SLOW[1] and spring(r["recording"]): per[r["recorder"], r["recording"][:8]][2, int(dark(r["recording"]))] += 1
    for names in (VAC[:1], VAC[1:], VAC):
        d = np.array([v for k, v in sorted(per.items()) if k[0] in names]); s = d.sum(0); rate = s[2] / s[1]; q = d[np.random.default_rng(7).integers(len(d), size=(2000, len(d)))].sum(1); q = q[:, 2] / q[:, 1]; low, high = np.percentile(q[:, 1] / q[:, 0], (2.5, 97.5)); alike = rate * s[0]
        print(f"{' and '.join(names)}, March to July: {s[0].sum():.0f} recordings made, {s[0, 1] / s[0].sum():.0%} by night. In the tables {s[1, 1] / s[0, 1]:.0%} of those of the night and {s[1, 0] / s[0, 0]:.0%} of those of the day")
        print(f"  {s[2].sum():.0f} slow trains, {s[2, 1] / s[2].sum():.0%} by night. A recording of the night holds {rate[1] / rate[0]:.1f} times as many as one of the day ({low:.1f} to {high:.1f}, days drawn again). With all recordings listened to alike it would be {alike[1] / alike.sum():.0%} by night")
    for n in VAC: print(f"{n}, in the tables of all made, by month: " + ", ".join(f"{m[:4]}-{m[4:]} {b}/{a}" for (k, m), (a, b) in sorted(month.items()) if k == n))


def rows(out):
    known = collections.defaultdict(list); days = {(r["recorder"], r["day"]): r for r in csv.DictReader(open(ticks.MINUTES / "days.csv"))}; count = collections.Counter(); marked = lambda v: bool(v) and sum(r["pulses"] != "" for r in v) / len(v) >= 0.15
    for f in ("virginia", "listed", "fresh"):
        for r in ticks.read(pathlib.Path(out) / f"{f}-measured.csv"): known[r["recorder"], r["recording"]].append(r)
    like = lambda r: bool(r["interval"] and r["low"]) and float(r["interval"]) >= 1.4 and float(r["low"]) >= 0.9
    for n in VAC:
        by = collections.defaultdict(list)
        for r in csv.DictReader(gzip.open(ticks.MINUTES / f"whales/{n}.csv.gz", "rt")):
            if r["interval"]: by[r["recording"][:8]].append(r)
        for day, v in sorted(by.items()):
            hit = [r for r in v if like(r)]; heard = []
            for r in hit:
                k = [k for k in known[n, r["recording"]] if abs(ticks.turn(float(r["bearing"]), k["bearing"])) <= 10 and abs(np.log(float(r["interval"]) / k["interval"])) < 0.15]; heard.append("not heard" if not k else "double" if ticks.double(k[0]) else "no double click")
            count.update(heard)
            if hit and days.get((n, day), {}).get("kind") == "sperm" and not marked([r for r in v if not like(r)]):
                all_day = [k for (a, b), x in known.items() if a == n and b[:8] == day for k in x if k["role"] != "usual"]; print(f"{n} {day}: loses the mark. Its rows: {', '.join(heard)}. Slow trains heard that day: {len(all_day)}, double {sum(map(ticks.double, all_day))}. Share of its hours marked for sperm whales by JASCO: {days[n, day]['jasco_sperm'] or 'not in the list'}")
    print("rows of the rule:", ", ".join(f"{a} {b}" for a, b in sorted(count.items())))


def rule(y, t, lead=32):
    """Test C on one train: likeness of a second beat, its delay in ms, double or not"""
    same, apart, third = ticks.twin(y, t, lead); return same, apart, ticks.double(dict(twin=same, third=third))


def again(job):
    import soundfile
    folder, (name, rec), end, c, want = job; x, _ = soundfile.read(pathlib.Path(folder) / f"{name}.{rec}.flac", dtype="float32", always_2d=True); y = ticks.filtered(x.T, ticks.BANDS["high"][0]); out = {}
    for v, t in ticks.trains(end, c):
        k = name, rec, v["first"], v["last"], v["bearing"]
        if k in want: out[k] = ticks.twin(y, t, EARLY)
    return out


def window(out, clicks, sound):
    name = lambda r: (r["recorder"], r["recording"], int(r["first"]), int(r["last"]), r["bearing"]); passes = lambda v: ticks.double(dict(twin=v[0], third=v[2])); sets = {}; early = {}; by = collections.defaultdict(set)
    for f in ("virginia", "listed", "fresh", "north", "pilot", "sperm"):
        for r in ticks.read(pathlib.Path(out) / f"{f}-measured.csv"): sets.setdefault((f, r["role"], "1.5 to 2 s" if r["interval"] <= 2 else "2 to 3 s") if r["role"] == "slow" and f == "virginia" else (f, r["role"]), []).append(r); by[r["recorder"], r["recording"]].add(name(r))
    jobs = [(sound, (n, rec), end, c, by[n, rec]) for n in sorted({k[0] for k in by}) for rec, end, c in ticks.tables(clicks, n) if (n, rec) in by]
    with ProcessPoolExecutor(5) as pool:
        for got in pool.map(again, jobs, chunksize=4): early.update(got)
    print("the rule of test C as it is, and with its window begun 10 ms before the click, not 2")
    for k, v in sets.items(): print(f"  {', '.join(dict.fromkeys(k))}: {sum(map(ticks.double, v))} and {sum(passes(early[name(r)]) for r in v)} of {len(v)}")
    slow = {name(r): r for k, v in sets.items() if k[0] in ("virginia", "listed", "fresh") and k[1] != "usual" for r in v}; fail = {k: r for k, r in slow.items() if not ticks.double(r)}; more = {k for k in fail if passes(early[k])}
    print(f"{len(slow)} different slow trains measured at Virginia Canyons, {len(fail)} fail the rule as it is, {len(more)} of these pass with the earlier window. All {len(fail)}: second beat and delay as it is, then with the earlier window")
    for k, r in sorted(fail.items()): print(f"  {k[0]} {k[1]} from {k[4]:.0f}: {r['twin']:.3f} {r['twin_ms']:.2f} ms, {early[k][0]:.3f} {early[k][1]:.2f} ms {'double' if k in more else 'no'}")
    groups = collections.defaultdict(dict)
    for r in (r for s in ("virginia,listed", "fresh") for r in after.load(out, s)):
        k = name(r); g = "usual" if r["role"] == "usual" else "double by the rule as it is" if k not in fail else "double with the earlier window only" if k in more else "double with neither"
        e = np.convolve(r["after"], np.ones(80) / 80, "valid")[3200 + 240:3200 + 960 - 80]
        if r["role"] != "usual" or not ticks.double(r): groups[g][k] = 10 * np.log10(max(e.max(), 1e-5))
    print("early echoes, loudest 5 ms from 15 to 60 ms after the click")
    for g, v in groups.items(): v = np.array(list(v.values())); print(f"  {g}: {len(v)} trains, {np.median(v):.1f} dB (middle train), above -20 dB in {(v > -20).sum()}")


def gap(out, draws=4000):
    ranks = lambda v: np.unique(v, return_inverse=True, return_counts=True)[1:]; rng = np.random.default_rng(11)
    def rank(v): i, n = ranks(v); return (np.cumsum(n) - (n - 1) / 2)[i]
    link = lambda z: np.corrcoef(rank(z[:, 0]), rank(z[:, 1]))[0, 1]; slope = lambda z: np.polyfit(z[:, 0], z[:, 1], 1)[0]; through = lambda z: z[:, 0] @ z[:, 1] / (z[:, 0] @ z[:, 0])
    def season(z):
        q = np.column_stack([rank(z[:, i]) for i in range(3)]); a = np.column_stack([np.ones(len(q)), q[:, 2], q[:, 2] ** 2]); return np.corrcoef((q[:, :2] - a @ np.linalg.lstsq(a, q[:, :2], rcond=None)[0]).T)[0, 1]
    def days(x, values, f):
        by = collections.defaultdict(list)
        for r in x: by[r["recording"][:8]].append(values(r))
        g = [np.array(by[d], float) for d in sorted(by)]; b = [f(np.concatenate([g[i] for i in rng.integers(len(g), size=len(g))])) for _ in range(draws)]; z = np.concatenate(g)
        return z, len(g), f"{f(z):+.2f} ({np.percentile(b, 2.5):+.2f} to {np.percentile(b, 97.5):+.2f})"
    have = {(r["recorder"], r["recording"], r["first"], r["last"], r["bearing"]): r for name in ("virginia", "listed", "fresh") for r in ticks.read(pathlib.Path(out) / f"{name}-measured.csv")}
    for n in VAC:
        x = [r for r in have.values() if r["recorder"] == n]; double = [r for r in x if r["role"] != "usual" and ticks.double(r)]; clear = [r for r in x if r["role"] == "usual" and r["clear"]]
        for name, y, ms in (("double clicks, gap and interval", double, "twin_ms"), ("usual trains with clear pulses, their spacing and interval", clear, "spacing")):
            z, d, text = days(y, lambda r: (r["interval"], r[ms], datetime.datetime.strptime(r["recording"][:8], "%Y%m%d").timetuple().tm_yday), link); print(f"{n} {name}: {len(z)} trains of {d} days, rank correlation {text}, without the day of the year {season(z):+.2f}")
        between = days(double, lambda r: (np.log(r["interval"]), np.log(r["spacing"])), slope)[2]; z, _, inside = days(double, lambda r: (np.log(r["late"] / r["early"]), np.log(r["spacing_second"] / r["spacing_first"])), through); m = abs(z[:, 0]) > 0.03
        print(f"  slope of the logarithms of gap on interval: between trains {between}, between the halves of a train {inside}. In {m.sum()} trains the halves differ in pace by over 3%, {np.median(abs(z[m, 0])):.1%} in the middle, and in gap by {np.median(abs(z[m, 1])):.1%}")


def pair(clicks, sound, n="VAC2019-510", rec="20200408T040213Z", at=((-48, 8), (-152, 12))):
    import soundfile
    ticks.fetch("pair", {(n, rec)}, sound); x, _ = soundfile.read(pathlib.Path(sound) / f"{n}.{rec}.flac", dtype="float32", always_2d=True); y = ticks.filtered(x.T, ticks.BANDS["high"][0]); both = []
    c = next(c for r, _, c in ticks.tables(clicks, n) if r == rec); late = c["second"] > 175; print(f"{n} {rec}, the clicks 20 dB or more over the background after 175 s from two directions, chosen by eye")
    for middle, wide in at:
        k = np.flatnonzero(late & (abs(ticks.turn(c["bearing"], middle)) <= wide) & (c["loud"] >= 20)); k = k[ticks.beat(c["second"][k], c["loud"][k])]; t = c["second"][k]; a, b = rule(y, t), rule(y, t, EARLY); both.append(t)
        print(f"  bearing {middle}, height {np.median(c['height'][k]):.0f} degrees: {len(t)} clicks from {t[0]:.0f} to {t[-1]:.0f} s, one every {ticks.steps(np.diff(t))[0]:.2f} s, second beat {a[0]:.2f} after {a[1]:.2f} ms, {'double' if a[2] else 'no'}, with the earlier window {b[0]:.2f}, {'double' if b[2] else 'no'}")
    a, b = both; b = b[(b >= a[0]) & (b <= a[-1])]; lag = np.array([a[np.argmin(abs(a - s))] - s for s in b]); print(f"  from a click of the second to the nearest one of the first, 10/25/50/75/90% of {len(b)}: {'/'.join(f'{v:+.2f}' for v in np.percentile(lag, (10, 25, 50, 75, 90)))} s. An echo would keep one delay")


def scored(folder):
    """The scored forecasts of T-3642 at its seven other places, and those with a slow train"""
    sys.path.insert(0, folder); import live
    here = pathlib.Path(folder); every = [r for r in live.load(here / "forecasts", live.FAMILIES["seven other places"]) if r["next"] == r["next"]]
    return live, every, {key(r): r for r in csv.DictReader(open(here / "odd-trains.csv")) if max(float(r["own_s"]), float(r["slowest_neighbour_s"])) >= 1.5}


def key(r):
    return r["recorder"], r["recording"], int(r.get("c", r.get("half_minute"))), float(r["bearing"])


def heard_before(job):
    """Slow tracks of one recording: clicks of the four minutes before a forecast, as in find() of T-3642, and the rule of test C on them"""
    import live
    import soundfile
    folder, name, rec, end, t, b, loud, rows = job; x, _ = soundfile.read(pathlib.Path(folder) / f"{name}.{rec}.flac", dtype="float32", always_2d=True); y = ticks.filtered(x.T, ticks.BANDS["high"][0]); out = []; tracks = live.follow(t, b, loud, int(end // live.BIN))
    for r in rows:
        c = r["c"]; roles = [("whale", r["bearing"])] + [("neighbour", a) for a, _ in r["near"]]
        for tr in tracks:
            past = [k for k in tr["way"] if c - live.BACK <= k < c]
            if len(past) < 3: continue
            role = [n for n, a in roles if abs(ticks.turn(tr["way"][max(past)], a)) < 0.01]
            if not role: continue
            at, db = (np.concatenate(v) for v in zip(*[(a[m], d[m]) for a, d in tr["t"] for m in [(a >= (c - live.BACK) * live.BIN) & (a < c * live.BIN)]]))
            if live.steady(at, db)[0] < 1.5: continue
            keep = []
            for i in np.lexsort((at, -db)):
                if all(abs(at[i] - k) >= live.CLOSE for k in keep): keep.append(at[i])
            out.append((key(r), role[0], len(keep), *rule(y, np.sort(keep)), *rule(y, np.sort(keep), EARLY)))
    return out


def cases(folder, clicks, sound, table=None):
    live, every, odd = scored(folder); slow = [r for r in every if key(r) in odd]; by = collections.defaultdict(list); of = collections.defaultdict(list)
    print(f"{len(every)} forecasts of T-3642, {len(slow)} with a slow train, from {len({key(r)[:2] for r in slow})} recordings on {len({r['day'] for r in slow})} days")
    for r in slow:
        if r["recorder"] in VAC: by[r["recorder"], r["recording"]].append(r)
    jobs = [(sound, n, rec, end, t, b, loud, by[n, rec]) for n in VAC for rec, end, t, b, loud in live.tables(clicks, n) if (n, rec) in by]
    ticks.fetch("cases", by, sound)
    with ProcessPoolExecutor(4) as pool:
        for g in (x for v in pool.map(heard_before, jobs) for x in v): of[g[0]].append(g[1:])
    double, wider = ({k for k, v in of.items() if any(g[i] for g in v)} for i in (4, 7)); wider |= double
    if table:
        with open(table, "w") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(("recorder", "recording", "half_minute", "bearing", "double_click", "earlier_window")); w.writerows((*k, int(k in double), int(k in wider)) for k in sorted(of))
    print(f"  {sum(map(len, by.values()))} at the two recorders, all slow trains of {len(of)} heard, with the clicks before the forecast alone: double click in {len(double)}, from {len({k[:2] for k in double})} recordings, none in {len(of) - len(double)}, from {len({k[:2] for k in of if k not in double})}. Not heard, at other recorders: {len(slow) - len(of)}")
    print(f"  by that rule or with its window begun 10 ms before the click, not 2: double click in {len(wider)}, from {len({k[:2] for k in wider})} recordings, none in {len(of) - len(wider)}, from {len({k[:2] for k in of if k not in wider})}")
    for k, v in sorted(of.items()): print(f"  {k[0]} {k[1]} half minute {k[2]}, whale at {k[3]:.0f}: " + "; ".join(f"{g[0]} {g[1]} clicks, second beat {g[2]:.3f} after {g[3]:.2f} ms, {'double' if g[4] else 'no'}, with the earlier window {g[5]:.3f}, {'double' if g[7] else 'no'}" for g in v))
    print("slope of T-3642 by its own program")
    for name, out in (("all", ()), ("without the double clicks", double), ("without those of either window", wider), ("without all slow trains", odd)):
        T = live.Table([r for r in every if key(r) not in out]); live.say(f"  {name} ({len(T.next)})", live.slope(T.next.clip(-live.MOST, live.MOST), T.way, T.own + [T.spin], T.week))


EDGES = ((100, 300), (300, 600), (600, 1000), (1000, 1500), (1500, 2000), (2000, 2500), (2500, 3500), (3500, 4300), (4300, 5500), (5500, 7500))


def look(x, rate, at):
    """Spectrum of clicks at the times `at`: dB over the sound 40 to 120 ms before, by band, and the centre of the energy from 1 to 4.3 kHz with the background taken off"""
    n = int(0.032 * rate); w = np.hanning(n); f = np.fft.rfftfreq(n, 1 / rate); p = lambda i: abs(np.fft.rfft(x[i:i + n] * w)) ** 2
    at = [int(t * rate) - n // 4 for t in at]; at = [i for i in at if i - int(0.12 * rate) > 0 and i + n < len(x)]
    if len(at) < 5: return None
    click = np.median([p(i) for i in at], 0); quiet = np.median([p(i - int(d * rate)) for i in at for d in (0.04, 0.08, 0.12)], 0); band = lambda s, a, b: s[(f >= a) & (f < b)].mean(); use = (f >= 1000) & (f < 4300); e = np.maximum(click - quiet, 0)[use]
    return [10 * np.log10(band(click, a, b) / band(quiet, a, b)) if b <= rate / 2 else np.nan for a, b in EDGES], (e * f[use]).sum() / e.sum() / 1000


def alone(y, at):
    """The rule of test C on single clicks of one hydrophone, 1.5 to 4.3 kHz, as chorus.py uses it"""
    r = np.array([ticks.twin(np.stack([y] * 4), np.array([t])) for t in at if 0.02 < t < len(y) / ticks.FS - 0.05]).reshape(-1, 3); d = (r[:, 0] > ticks.TWIN) & (r[:, 2] < ticks.THIRD); return len(r), int(d.sum()), int((d & (r[:, 1] >= 4) & (r[:, 1] <= 4.5)).sum())


def train(job):
    import soundfile
    from scipy.signal import butter, sosfiltfilt
    (n, rec, bearing), at, path = job; x = soundfile.read(path, always_2d=True)[0][:, 0]; y = sosfiltfilt(butter(4, [1500, 4300], "band", fs=ticks.FS, output="sos"), x); return look(x, ticks.FS, at), alone(y, at[np.linspace(0, len(at) - 1, min(20, len(at))).astype(int)])


def pitch(out, sound, clicks, *chorus):
    import soundfile
    from scipy.signal import butter, find_peaks, hilbert, resample_poly, sosfiltfilt
    show = lambda name, got: print(f"{name}: dB over the background " + ", ".join(f"{a}-{b} Hz {v:.0f}" for (a, b), v in zip(EDGES, np.nanmedian([g[0] for g in got], 0)) if v == v) + f". Centre from 1 to 4.3 kHz {np.median([g[1] for g in got]):.2f} kHz")
    data = ticks.read(pathlib.Path(out) / "virginia-measured.csv")
    for n in VAC:
        want = {r["recording"] for r in data if r["recorder"] == n}; times = {(rec, v["first"], v["last"], v["bearing"]): t for rec, end, c in ticks.tables(clicks, n) if rec in want for v, t in ticks.trains(end, c)}
        for name, ok in (("double", lambda r: r["role"] == "slow" and ticks.double(r)), ("usual", lambda r: r["role"] == "usual" and not ticks.double(r))):
            day = {}
            for r in sorted((r for r in data if r["recorder"] == n and ok(r)), key=lambda r: r["loud"]): day[r["recording"][:8]] = r
            use = sorted(day.values(), key=lambda r: -r["loud"])[:14]; jobs = [((n, r["recording"], r["bearing"]), times[r["recording"], int(r["first"]), int(r["last"]), r["bearing"]], pathlib.Path(sound) / f"{n}.{r['recording']}.flac") for r in use]
            with ProcessPoolExecutor(3) as pool: got = list(pool.map(train, jobs))
            show(f"{n}, {name}, loudest train of {len(jobs)} days", [g[0] for g in got if g[0]]); s = np.sum([g[1] for g in got], 0); print(f"   single clicks by the rule of test C: {s[1]} of {s[0]} double ({s[1] / s[0]:.0%}), {s[2]} with a delay of 4.0 to 4.5 ms ({s[2] / s[0]:.0%})")
    for path in chorus:
        x, rate = soundfile.read(path, always_2d=True); x = x[:, 0]; q = Fraction(ticks.FS, int(rate)).limit_denominator(4000); y = sosfiltfilt(butter(4, [1500, 4300], "band", fs=ticks.FS, output="sos"), resample_poly(x, q.numerator, q.denominator)); e = np.convolve(abs(hilbert(y)), np.ones(16) / 16, "same")
        show(f"New Jersey, {pathlib.Path(path).name}, loud pulses", [look(x, rate, find_peaks(e, height=8 * np.median(e), distance=320)[0] / ticks.FS)])


if __name__ == "__main__": {"nights": nights, "hours": hours, "rows": rows, "window": window, "gap": gap, "pair": pair, "cases": cases, "pitch": pitch}[sys.argv[1]](*sys.argv[2:])
