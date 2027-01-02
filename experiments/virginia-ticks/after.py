#!/usr/bin/env python3
"""After the score: what the double click looks like, and where the caller is.

  after.py shape CLICKS OUT SOUND SET[,SET]    mean click and the sound after it, for every train of a set, OUT/shapes-SET[,SET].npz
  after.py read OUT                            shape, direction and later sound (not planned)
  after.py echo OUT                            where the echo from the surface stands (not planned)
  after.py night OUT                           share of trains between sunset and sunrise (not planned)
  after.py rest OUT                            what the amendments promised beside the tests
  after.py labels OUT                          such trains in the tables of T-2986, and days called "sperm" because of them (not planned)
  after.py fresh OUT                           amendment 5: the loudest unopened slow train of each day, OUT/fresh.csv
  after.py floor OUT SET[,SET]                 amendment 5, test D: does the echo come where a caller on the floor would have it?"""
import collections
import csv
import datetime
import gzip
import json
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor

import ticks
import numpy as np

FS, UP = ticks.FS, 16
BACK, ON = 160, 480                     # samples kept before and after a click
ARRAYS = "beat", "mean", "after"


def save(path, rows):
    np.savez(path, rows=json.dumps([{k: v for k, v in r.items() if k not in ARRAYS} for r in rows], default=lambda v: v.item()), **{f"{k}{i}": r[k] for i, r in enumerate(rows) for k in ARRAYS})


def load(out, sets):
    z = np.load(pathlib.Path(out) / f"shapes-{sets}.npz"); return [dict(r, **{k: z[f"{k}{i}"] for k in ARRAYS}) for i, r in enumerate(json.loads(str(z["rows"])))]


def lined_up(y, k):
    """Clicks shifted to the best match with their own mean on hydrophone 0, each divided by its greatest value"""
    k = k[(k > 4000) & (k < y.shape[1] - 8000)]; own = k.copy(); mean = y[0, k[np.argmax(abs(y[0, k]))] - BACK:][:BACK + ON] * 1.0
    for _ in range(4):
        w = np.stack([y[0, i - BACK - 100:i + ON + 100] for i in k]); own = k + np.array([np.correlate(v, mean, "valid").argmax() for v in w]) - 100
        cut = np.stack([y[0, i - BACK:i + ON] for i in own]); mean = (cut / abs(cut).max(1, keepdims=True)).mean(0)
    return own


def shape(a):
    import soundfile
    from scipy.signal import hilbert, resample_poly
    folder, rows, end, c = a; x, _ = soundfile.read(pathlib.Path(folder) / f"{rows[0]['recorder']}.{rows[0]['recording']}.flac", dtype="float32", always_2d=True); y = ticks.filtered(x.T, 1500); have = {(v["first"], v["last"], v["bearing"]): t for v, t in ticks.trains(end, c)}; out = []
    for r in rows:
        t = have[int(r["first"]), int(r["last"]), r["bearing"]]; k = lined_up(y, np.round(t * FS).astype(int)); w = np.stack([y[:, i - BACK:i + ON] for i in k]); w = w / abs(w).max((1, 2), keepdims=True); m = w.mean(0); u = resample_poly(m, UP, 1, axis=1)
        e = abs(hilbert(m[0])); lag = int(round(r["twin_ms"] * FS / 1000)); one = int(np.argmax(e[:-lag] * e[lag:])); beats = []
        for at in (one, one + lag):
            s = np.stack([np.roll(u[h], -(at - 20) * UP)[:44 * UP] for h in range(4)]) * np.hanning(44 * UP); d = []
            for h in (1, 2, 3):
                g = np.fft.irfft(np.fft.rfft(s[h], 4 * s.shape[1]) * np.conj(np.fft.rfft(s[0], 4 * s.shape[1]))); q = np.r_[g[-20 * UP:], g[:20 * UP]]; d.append((int(q.argmax()) - 20 * UP) / (FS * UP) * 1e6)
            beats.append(d)
        p = np.median(np.stack([np.convolve((y[:, i - 3200:i + 6800] ** 2).mean(0), np.ones(32) / 32, "same") for i in k if i < y.shape[1] - 6900 and i > 3300]), 0); base = np.median(p[:2800]); top = p[3200 - 40:3200 + 200].max() - base; late = p[3200 + 240:]
        out.append(dict(r, sides=beats, second=20 * np.log10(e[one + lag - 3:one + lag + 4].max() / e[one - 3:one + 4].max()), beat=m[0, max(one - 24, 0):one + 40], mean=m[0], echo=10 * np.log10(max(late.max() - base, 1e-20) / top), floor=10 * np.log10(base / top), after=(p - base) / top, noise=base / top))
    return out


def shapes(clicks, out, sound, sets):
    out = pathlib.Path(out); jobs = []
    for f in sets.split(","):
        by = collections.defaultdict(list)
        for r in ticks.read(out / f"{f}-measured.csv"):
            if r["role"] != "usual" or r["mate"] % 2 == 0: by[r["recorder"], r["recording"]].append(r)
        jobs += [(sound, by[n, rec], end, c) for n in ticks.SETS["virginia"] for rec, end, c in ticks.tables(clicks, n) if (n, rec) in by]
    with ProcessPoolExecutor(4) as pool: save(out / f"shapes-{sets}.npz", [x for r in pool.map(shape, jobs, chunksize=4) for x in r])


def tell(out):
    d = load(out, "virginia,listed"); q = lambda v: "/".join(f"{x:.2f}" for x in np.percentile(v, (10, 50, 90))); day = lambda r: (r["recorder"], r["recording"][:8])
    A = [r for r in d if r["role"] == "slow" and ticks.double(r)]; groups = {"double": A, "slow, not double": [r for r in d if r["role"] == "slow" and not ticks.double(r)], "usual": [r for r in d if r["role"] == "usual" and not ticks.double(r)]}
    for name, x in groups.items():
        print(f"{name}: {len(x)} trains. Second beat against the first {q([r['second'] for r in x])} dB. Its side delays differ from those of the first by {q([np.abs(np.subtract(*r['sides'])).max() for r in x])} millionths of a second. "
              f"Loudest later sound, 15 to 420 ms, {q([r['echo'] for r in x])} dB under the click (background {q([r['floor'] for r in x])}). Spectrum centre {q([r['khz'] for r in x])} kHz, height {q([r['height'] for r in x])}, hours 0 to 12 UTC {np.mean([int(r['recording'][9:11]) < 12 for r in x]):.0%}")
    def like(x):
        b = np.stack([r["beat"] for r in x if len(r["beat"]) == 64]); y = [r for r in x if len(r["beat"]) == 64]; f = np.fft.rfft(b / np.linalg.norm(b, axis=1, keepdims=True), 256, axis=1); return [np.fft.irfft(f[i] * np.conj(f[j]), 256).max() for i in range(len(y)) for j in range(i) if day(y[i]) != day(y[j])]
    for name, x in groups.items(): print(f"likeness of the first beat between trains of different days, {name}: {q(like(x))}")
    i, m = np.log([r["interval"] for r in A]), np.log([r["twin_ms"] for r in A]); print(f"double trains, delay between the beats against the interval: correlation {np.corrcoef(i, m)[0, 1]:+.2f}, slope of the logarithms {np.polyfit(i, m, 1)[0]:+.2f}")
    for n in ticks.SETS["virginia"]:
        x = [r for r in A if r["recorder"] == n]; print(n, len(x), "delay", q([r["twin_ms"] for r in x]), "interval", q([r["interval"] for r in x]))


def stacked(out):
    """Sound after the click, all double trains of a recorder added up, quiet ones less: an echo from the surface over a caller on the floor is due after twice the depth, less R/c for a caller R away"""
    d = load(out, "virginia,listed")
    for n, depth in (("VAC2018-510", 212), ("VAC2019-510", 257)):
        for name, x in (("double", [r for r in d if r["recorder"] == n and ticks.double(r)]), ("usual", [r for r in d if r["recorder"] == n and r["role"] == "usual" and not ticks.double(r)])):
            w = np.array([1 / r["noise"] ** 2 for r in x]); w = np.minimum(w, np.median(w) * 4); a = np.average(np.clip([r["after"] for r in x], -1, 0.05), axis=0, weights=w); f = a[3200 + 240:-120]; b = f[: len(f) // 80 * 80].reshape(-1, 80).mean(1); at = np.arange(len(b)) * 5 + 17.5; m = np.median(b); s = 1.48 * np.median(abs(b - m)); top = np.argsort(-b)[:4]
            print(f"{n} {name}, {len(x)} trains, twice the depth {2000 * depth / 1500:.0f} ms: greatest pieces of 5 ms at " + ", ".join(f"{at[i]:.0f} ms ({(b[i] - m) / s:.1f} scatters, {10 * np.log10(max(b[i], 1e-9)):.0f} dB)" for i in top))


def sun(rec, minutes=4):
    """Height of the sun at 37.2 N, 74.5 W some minutes after a time, to about half a degree"""
    lat = np.radians(37.2)
    t = datetime.datetime.strptime(rec, "%Y%m%dT%H%M%SZ") + datetime.timedelta(minutes=minutes); n = (t - datetime.datetime(2000, 1, 1, 12)).total_seconds() / 86400; g = np.radians(357.528 + 0.9856003 * n); l = np.radians(280.46 + 0.9856474 * n) + np.radians(1.915 * np.sin(g) + 0.02 * np.sin(2 * g))
    e = np.radians(23.439); ra = np.arctan2(np.cos(e) * np.sin(l), np.cos(l)); dec = np.arcsin(np.sin(e) * np.sin(l)); hour = np.radians((280.46062 + 360.98564737 * n - 74.5) % 360) - ra; return np.degrees(np.arcsin(np.sin(lat) * np.sin(dec) + np.cos(lat) * np.cos(dec) * np.cos(hour)))


def night(out):
    rows = ticks.read(pathlib.Path(out) / "virginia-all.csv")
    for name, low, high in (("slow", *ticks.SLOW), ("usual", *ticks.USUAL)):
        h = np.array([sun(r["recording"]) for r in rows if low <= r["interval"] < high]); print(f"{name}: {np.mean(h < -0.8):.1%} of {len(h)} trains with the sun below the horizon, {np.mean(h < -6):.1%} with the sun more than 6 degrees below")
    every = [r["recording"] for n in ticks.SETS["virginia"] for r in csv.DictReader(gzip.open(ticks.MINUTES / f"recordings/{n}.csv.gz", "rt")) if "03" <= r["recording"][4:6] <= "07"]; low = np.array([sun(r) < -0.8 for r in every]); hour = np.array([int(r[9:11]) for r in every])
    print(f"{len(every)} recordings of the tables from March to July: {low.mean():.1%} with the sun below the horizon")
    slow = collections.Counter(int(r["recording"][9:11]) for r in rows if ticks.SLOW[0] <= r["interval"] < ticks.SLOW[1]); print("slow trains per 100 recordings of March to July by hour UTC:", " ".join(f"{h}:{100 * slow[h] / max((hour == h).sum(), 1):.0f}" for h in range(24)))
    winter = [0, 0]
    for n in ticks.SETS["virginia"]:
        heard = collections.Counter(r["recording"][:6] for r in csv.DictReader(gzip.open(ticks.MINUTES / f"recordings/{n}.csv.gz", "rt")) if r["recording"][9:11] < "11"); found = collections.Counter(r["recording"][:6] for r in rows if r["recorder"] == n and ticks.SLOW[0] <= r["interval"] < ticks.SLOW[1] and r["recording"][9:11] < "11")
        print(f"{n}, slow trains per 100 recordings from 0 to 11 UTC, by month (recordings): " + ", ".join(f"{m[:4]}-{m[4:]} {100 * found[m] / heard[m]:.0f} ({heard[m]})" for m in sorted(heard))); cold = [m for m in heard if m[4:] in ("11", "12", "01", "02")]; winter[0] += sum(found[m] for m in cold); winter[1] += sum(heard[m] for m in cold)
    print(f"both, November to February: slow trains {winter[0]} in {winter[1]} recordings from 0 to 11 UTC")


def rest(out):
    out = pathlib.Path(out); rows = ticks.read(out / "virginia-measured.csv"); other = ticks.read(out / "pilot-measured.csv"); day = lambda r: (r["recorder"], r["recording"][:8]); slow = [r for r in rows if r["role"] == "slow" and r["interval"] <= ticks.ASKED]
    left = [r for r in slow if not ticks.double(r)]; usual = [r for r in rows if r["role"] == "usual" and r["mate"] in {x["mate"] for x in left} and not ticks.double(r)]; a, b, c, m, low, high, _ = ticks.part(left, usual, other)
    print(f"question 1 without double trains: clear {sum(r['clear'] for r in left):.0f} of {len(left)}, usual {b:.0%}, share of sperm whales {m:.2f} ({low:.2f} to {high:.2f}): {ticks.verdict(low, high)}")
    for name, x in (("before 1 January 2020 at VAC2019-510", [r for r in slow if r["recording"] < "20200101" and r["recorder"] == "VAC2019-510"]), ("all others", [r for r in slow if not (r["recording"] < "20200101" and r["recorder"] == "VAC2019-510")])): print(f"test C, {name}: double {sum(map(ticks.double, x))} of {len(x)}")
    for role in ("slow", "usual"): x = [r for r in rows if r["role"] == role and r["clear"]]; print(f"{role}: spacing under 2.2 ms in {sum(r['spacing'] < 2.2 for r in x)} of {len(x)} clear trains")
    listed = ticks.read(out / "listed-measured.csv"); have = {(r["recorder"], r["recording"]) for r in listed if ticks.double(r)}; print(f"recordings listed by T-3642 with a slow train in our count: {len({(r['recorder'], r['recording']) for r in listed})}, with a double one: {len(have)}")
    new = ticks.read(out / "fresh-measured.csv"); print(f"unopened recordings of test D: double {sum(map(ticks.double, new))} of {len(new)} trains, one a day"); every = [r for r in slow + [r for r in rows if r["role"] == "slow" and r["interval"] > ticks.ASKED] + listed + new if ticks.double(r)]; print(f"double trains found in all: {len({(r['recorder'], r['recording'], r['first'], r['bearing']) for r in every})} on {len(set(map(day, every)))} days")


def labels(out):
    days = {(r["recorder"], r["day"]): r for r in csv.DictReader(open(ticks.MINUTES / "days.csv"))}; like = lambda r: r["interval"] and r["low"] and float(r["interval"]) >= 1.4 and float(r["low"]) >= 0.9; true = collections.Counter(); known = collections.defaultdict(list)
    for f in ("virginia", "listed", "fresh"):
        for r in ticks.read(pathlib.Path(out) / f"{f}-measured.csv"): known[r["recorder"], r["recording"]].append(r)
    for n in ticks.SETS["virginia"]:
        by = collections.defaultdict(list); rows = [r for r in csv.DictReader(gzip.open(ticks.MINUTES / f"whales/{n}.csv.gz", "rt")) if r["interval"]]
        for r in rows:
            by[r["recording"][:8]].append(r)
            for k in known[n, r["recording"]]:
                if abs(ticks.turn(float(r["bearing"]), k["bearing"])) <= 10 and abs(np.log(float(r["interval"]) / k["interval"])) < 0.15: true["double" if ticks.double(k) else "other", "fits the rule" if like(r) else "does not"] += 1; break
        hit = [d for d, v in by.items() if any(map(like, v))]; lost = []
        for d in hit:
            v = [r for r in by[d] if not like(r)]
            if days.get((n, d), {}).get("kind") == "sperm" and (not v or sum(r["pulses"] != "" for r in v) / len(v) < 0.15): lost.append(d)
        print(f"{n}: {sum(like(r) for r in rows)} of {len(rows)} whales in the table have interval >= 1.4 and low >= 0.9, on {len(hit)} days. Days called sperm that lose the mark without them, {len(lost)}: {' '.join(lost)}")
    print("measured trains found in the table:", ", ".join(f"{a} {b}: {c}" for (a, b), c in sorted(true.items())))


LOUD, PIECE, SPAN, RUN, AWAY = 20.0, 5, (100, 420), 3, 40           # test D: least loudness, ms of a piece, ms searched, pieces in a row, m from the recorder
DEPTH, SPEED = {"VAC2018-510": 212, "VAC2019-510": 257}, 1500


def fresh(out):
    out = pathlib.Path(out); opened = {(r["recorder"], r["recording"]) for f in ("virginia", "listed") for r in ticks.read(out / f"{f}.csv")}; best = {}
    for r in ticks.read(out / "virginia-all.csv"):
        k = r["recorder"], r["recording"][:8]
        if ticks.SLOW[0] <= r["interval"] < ticks.SLOW[1] and r["loud"] >= LOUD and (r["recorder"], r["recording"]) not in opened and r["loud"] > best.get(k, dict(loud=0))["loud"]: best[k] = r
    ticks.write(out / "fresh.csv", ticks.FIELDS, [dict(r, role="slow", mate=i) for i, (_, r) in enumerate(sorted(best.items()))]); print(collections.Counter(k[0] for k in best))


def curve(x):
    """Sound after the click, added up over trains, running means of 15 ms and their middles in ms"""
    at = np.arange(*SPAN, PIECE); w = np.array([1 / r["noise"] ** 2 for r in x]); w = np.minimum(w, np.median(w) * 4); f = np.average(np.clip([r["after"] for r in x], -1, 0.05), axis=0, weights=w)[3200:]
    c = np.convolve([f[a * 16:(a + PIECE) * 16].mean() for a in at], np.ones(RUN) / RUN, "valid"); return c, at[:len(c)] + PIECE * RUN / 2


def floor(out, sets):
    d = load(out, sets); used = {(r["recorder"], r["recording"][:8]) for f in ("virginia", "listed") for r in ticks.read(pathlib.Path(out) / f"{f}.csv") if r["role"] != "usual"}; hits, rest = [], []
    for n, h in DEPTH.items():
        x = [r for r in d if r["recorder"] == n and r["role"] == "slow" or r["recorder"] == n and r["role"] == "listed"]; x = [r for r in x if ticks.double(r)]; late, early = 2000 * h / SPEED, 1000 * (np.hypot(2 * h, AWAY) - AWAY) / SPEED
        for name, y in (("all", x), ("days not used before", [r for r in x if (r["recorder"], r["recording"][:8]) not in used])):
            if len(y) < 5: continue
            c, mid = curve(y); i = int(c.argmax()); s = 1.48 * np.median(abs(c - np.median(c))); inside = early <= mid[i] <= late
            print(f"{n}, {name}: {len(y)} double trains, {len({r['recording'][:8] for r in y})} days. Due between {early:.0f} and {late:.0f} ms, highest at {mid[i]:.1f} ms ({(c[i] - np.median(c)) / s:.1f} scatters, {10 * np.log10(c[i]):.0f} dB): {'inside' if inside else 'outside'}")
            if name == "all": hits.append(inside); rest.append((n, y, i, early, late))
    print("TEST D:", ["NOT CONFIRMED", "ONE RECORDER ONLY", "THE CALLERS SIT CLOSE, ON OR NEAR THE FLOOR"][sum(hits)])
    for n, y, i, early, late in rest:          # not planned
        w = np.array([1 / r["noise"] ** 2 for r in y]); adds = np.minimum(w, np.median(w) * 4) * [curve([r])[0][i] - np.median(curve([r])[0]) for r in y]; c, mid = curve([y[j] for j in np.argsort(adds)[:-10]]); print(f"{n}, without the 10 trains that add most there: highest at {mid[c.argmax()]:.1f} ms: {'inside' if early <= mid[c.argmax()] <= late else 'outside'}")


if __name__ == "__main__":
    {"shape": shapes, "read": tell, "echo": stacked, "night": night, "rest": rest, "labels": labels, "fresh": fresh, "floor": floor}[sys.argv[1]](*sys.argv[2:])
