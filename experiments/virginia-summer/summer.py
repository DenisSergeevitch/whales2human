#!/usr/bin/env python3
"""Does the double click of #3654 sound off Virginia every night of July and August? One hydrophone, sound below 4 kHz. See plan.md.

  summer.py known SOUND TRAINS MEASURED     the rule on the recordings opened for #3654: SOUND holds them as RECORDER.TIME.flac, TRAINS is its table of all trains, MEASURED the folder with its *-measured.csv
  summer.py jersey AUDIO_1 AUDIO_2 AUDIO_3  the rule on the published chorus off New Jersey
  summer.py power [SOUND]                   how many nights are found if callers are rare; with SOUND also how faint a planted caller can be
  summer.py choose                          recordings.csv.gz from the lists of the archive
  summer.py hear SET OUT [JOBS]             streams the recordings of a set, checks MD5, keeps no sound. Only after the plan is public
  summer.py gate OUT                        false rows, planted callers, and how many pieces a night needs
  summer.py score OUT                       the verdict"""
import base64
import collections
import csv
import datetime
import gzip
import hashlib
import io
import json
import math
import pathlib
import re
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soundfile
from numba import njit
from scipy.signal import butter, find_peaks, hilbert, resample_poly, sosfiltfilt
from scipy.stats import beta, binom

HERE = pathlib.Path(__file__).resolve().parent
MINUTES = HERE.parent / "whale-minutes"
FS, PIECE = 8000, 297                                   # samples a second; s, the shortest recording. Of longer ones only this much is used
BAND = 1200, 3700                                       # Hz
LOUD, APART = 12.0, 0.02                                # dB over the background of the same second; s between two pulses
GAP = 3.6, 5.2                                          # ms between the two beats
TWIN, THIRD, BEST = 0.3, 0.15, 0.85                     # least likeness of the second beat, greatest of a third one, least share of the best likeness at any other gap
STEP, EVEN, ROW = (1.4, 3.1), 0.12, 12                  # s from click to click, greatest change from step to step, least clicks of a row
MOST = 1500                                             # double pulses in a piece; above it only the loudest are looked at
NIGHT, DAY = -6.0, 6.0                                  # degrees: height of the sun in the middle of the piece
SHARE, CHANCE, USABLE, ENOUGH = 1 / 6, 0.01, 15, 15     # least share of the pieces of a night, greatest chance of such a night from false rows, least pieces of a night, least nights
DEAF = 10.0                                             # dB over the middle background of the recorder: not usable
FOUND = 0.8                                             # least share of planted callers found at the recorder without known double clicks
YES, NO, BY_DAY = 0.9, 0.5, 0.2                         # share of nights for yes and for no; greatest share of day pieces beside that of night pieces
LIFTED = {"VAC2019-510": "20200630T164000Z"}            # amendment 2: later recordings were not made at the floor
API = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o"
BUCKET = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
VAC20, VAC18 = "adeon/audio/vac/adeon_vac_amar510.1-2-3-4.16/audio/AMAR510.", "adeon/audio/vac/adeon_vac_amar506.1/audio/AMAR506.1."
ELSEWHERE = {"BLE2018-508": "ble/adeon_ble_amar508.1/audio/AMAR508.1.", "HAT2018-381": "hat/adeon_hat_amar381.1/audio/AMAR381.1.",
             "SAV2018-505": "sav/adeon_sav_amar505.1/audio/AMAR505.1.", "WIL2018-379": "wil/adeon_wil_amar379.1/audio/AMAR379.1."}
FIELDS = "set recorder recording sun background pulses double row interval gap".split()


def start(rec):
    return datetime.datetime.strptime(rec, "%Y%m%dT%H%M%SZ")


def sun(rec):
    """Height of the sun at 37.2 N, 74.5 W in the middle of the piece, to about half a degree"""
    n = (start(rec) + datetime.timedelta(seconds=PIECE / 2) - datetime.datetime(2000, 1, 1, 12)).total_seconds() / 86400
    g = np.radians(357.528 + 0.9856003 * n); way = np.radians(280.46 + 0.9856474 * n + 1.915 * np.sin(g) + 0.02 * np.sin(2 * g)); tilt = np.radians(23.439)
    up = np.arcsin(np.sin(tilt) * np.sin(way)); hour = np.radians((280.46062 + 360.98564737 * n - 74.5) % 360) - np.arctan2(np.cos(tilt) * np.sin(way), np.cos(way)); lat = np.radians(37.2)
    return float(np.degrees(np.arcsin(np.sin(lat) * np.sin(up) + np.cos(lat) * np.cos(up) * np.cos(hour))))


def night_of(rec):
    """A night belongs to the day on which it begins"""
    return (start(rec) - datetime.timedelta(hours=17)).strftime("%Y-%m-%d")


# ---------------------------------------------------------------- the rule
def heard(x, rate):
    """The first piece of one hydrophone, filtered, its smoothed envelope and the background of each second"""
    x = x[:PIECE * rate]
    if rate != FS: x = resample_poly(x, FS, rate) if rate % FS else resample_poly(x, 1, rate // FS)
    y = sosfiltfilt(butter(4, BAND, "band", fs=FS, output="sos"), x).astype("f4"); e = np.convolve(abs(hilbert(y)), np.ones(12) / 12, "same")
    n = len(e) // FS; back = np.median(e[:n * FS].reshape(n, FS), 1); back = np.minimum(back, 3 * np.median(back)); return y, e, np.r_[np.repeat(back, FS), np.full(len(e) - n * FS, back[-1])] + 1e-12


def double_pulses(y, e, back):
    """Time and gap of every loud pulse with one like it 3.6 to 5.2 ms away and no third one, and the number of all loud pulses"""
    at, _ = find_peaks(e / back, height=10 ** (LOUD / 20), distance=int(APART * FS)); at = at[(at > 200) & (at < len(y) - 400)]
    if not len(at): return np.zeros((0, 2)), 0
    w = np.stack([y[i - 80:i + 140] for i in at]) * np.r_[np.hanning(16)[:8], np.ones(196), np.hanning(32)[16:]]
    q = np.fft.irfft(abs(np.fft.rfft(w, 1024, axis=1)) ** 2, axis=1)[:, :120]; q /= q[:, :1] + 1e-20; j = 27 + abs(hilbert(q, axis=1))[:, 27:44].argmax(1)
    like = np.array([v[k - 2:k + 3].max() for v, k in zip(q, j)]); third = np.array([v[2 * k - 3:2 * k + 4].max() for v, k in zip(q, j)]); ms = 1000 * j / FS
    ok = (like > TWIN) & (third < THIRD) & (like >= BEST * q[:, 12:72].max(1)) & (ms > GAP[0]) & (ms < GAP[1]); found = np.stack([at / FS, ms], 1)[ok]
    if len(found) > MOST: found = found[np.sort(np.argsort(-(e / back)[at[ok]], kind="stable")[:MOST])]
    return found, len(at)


@njit(cache=True)
def rows(t, low, high, even):
    """The longest row by our first program, now used only by the forecast (../virginia-warmth/forecast-plan.md, measure, point 7). It does not remember
    whether a distance was taken as one step or as two, and it takes the 12% from the later step. The plan of this folder asks for more, see row_by_plan"""
    n = len(t); length = np.zeros((n, n), np.int16); best, end, step = 0, -1, 0.0
    for j in range(n):
        for i in range(j - 1, -1, -1):
            d = t[j] - t[i]
            if d > 2 * high: break
            for m in (1, 2):
                s = d / m
                if s < low or s > high: continue
                b = 2
                for h in range(i - 1, -1, -1):
                    g = t[i] - t[h]
                    if g > 2 * high: break
                    if length[h, i] == 0: continue
                    for k in (1, 2):
                        if low <= g / k <= high and abs(g / k / s - 1) < even and not (m == 2 and k == 2) and length[h, i] + 1 > b: b = length[h, i] + 1
                if b > length[i, j]: length[i, j] = b
                if b > best: best, end, step = b, j, s
    return best, end, step


@njit(cache=True)
def row_by_plan(t, low, high, even):
    """The longest row of pulses, each step within `even` of the one before: its clicks, the last one and the step there. length[i, j, m] is the longest row that ends
    with the pulses i and j and m steps between them, so a distance keeps its meaning. One pulse may be missing between two others (m = 2), but not twice running"""
    n = len(t); length = np.zeros((n, n, 3), np.int16); best, end, step = 0, -1, 0.0
    for j in range(n):
        for i in range(j - 1, -1, -1):
            d = t[j] - t[i]
            if d > 2 * high: break
            for m in (1, 2):
                s = d / m
                if s < low or s > high: continue
                b = 2
                for h in range(i - 1, -1, -1):
                    g = t[i] - t[h]
                    if g > 2 * high: break
                    for k in (1, 2):
                        if length[h, i, k] and not (m == 2 and k == 2) and abs(s - g / k) <= even * g / k and length[h, i, k] + 1 > b: b = length[h, i, k] + 1
                length[i, j, m] = b
                if b > best: best, end, step = b, j, s
    return best, end, step


def listen(x, rate):
    y, e, back = heard(x, rate); d, loud = double_pulses(y, e, back); n, _, step = row_by_plan(d[:, 0], *STEP, EVEN) if len(d) > 1 else (0, 0, 0.0)
    return dict(background=20 * np.log10(np.median(back)), pulses=loud, double=len(d), row=n, interval=step, gap=float(np.median(d[:, 1])) if len(d) else 0.0)


# ---------------------------------------------------------------- what is known already
def first_piece(file):
    """Hydrophone 1 of the first piece, samples a second and the length of the whole recording in s"""
    with soundfile.SoundFile(file) as f: return f.read(PIECE * f.samplerate, dtype="float32", always_2d=True)[:, 0], f.samplerate, f.frames / f.samplerate


def known_one(path):
    x, rate, _ = first_piece(path); return *path.stem.split(".")[:2], listen(x, rate)["row"]


def known(sound, trains, measured):
    with ProcessPoolExecutor(4) as pool: got = list(pool.map(known_one, sorted(pathlib.Path(sound).glob("*.flac")), chunksize=8))
    key = lambda r: (r["recorder"], r["recording"]); opened = lambda p: gzip.open(p, "rt") if str(p).endswith(".gz") else open(p)
    slow = {key(r) for r in csv.DictReader(opened(trains)) if 1.4 <= float(r["interval"]) < 3.2}
    double = {key(r) for f in ("virginia", "listed", "fresh") for r in csv.DictReader(open(pathlib.Path(measured) / f"{f}-measured.csv")) if r["role"] != "usual" and float(r["twin"]) > 0.2 and float(r["third"]) < 0.1}
    group = collections.defaultdict(list); month = collections.defaultdict(list)
    for n, rec, row in got:
        if n[:3] != "VAC": group[f"other places with hunting sperm whales, {'Northeast Channel' if n[:2] == '20' else n[:3]}"].append(row); continue
        h = sun(rec); part = "night" if h < NIGHT else "day" if h > DAY else "twilight"; what = "double click of #3654" if (n, rec) in double else "slow train, no double click by #3654 or not measured" if (n, rec) in slow else f"no slow train in the table, {part}"
        group[f"Virginia Canyons, {what}"].append(row)
        if what.startswith("no slow") and part != "twilight": month[n, rec[:4] + "-" + rec[4:6], part].append(row)
    print(f"{len(got)} recordings opened for #3654, their first {PIECE} s, hydrophone 1 below 4 kHz. Pieces with a row of {ROW} or more")
    for k, v in sorted(group.items()): print(f"  {k}: {sum(x >= ROW for x in v)} of {len(v)}")
    print("Virginia Canyons, recordings without a slow train in the table, by month")
    for k, v in sorted(month.items()): print(f"  {' '.join(k)}: {sum(x >= ROW for x in v)} of {len(v)}")


def jersey(*paths):
    names = {"4f9975bc9ac58295cc096ddec57a2f190ac37b00a7de0854ebcc7f6690a53653": "by day", "de3ea8f9a0adf97dd87b2c65c7bfc2c9ace4a0c93b2ff67d0f608b6c6cf8ddbb": "by night", "567b04aaf23e8c2f9d1d586754c19f77089fcc5aa459a4afbb4b2bcd9e6844c5": "example"}
    for p in paths:
        x, rate = soundfile.read(p, dtype="float32", always_2d=True); g = math.gcd(int(rate), FS); x = resample_poly(x[:, 0], FS // g, int(rate) // g)
        cut = [listen(x[i:i + PIECE * FS], FS) for i in range(0, max(len(x) - PIECE * FS // 2, 1), PIECE * FS)]; print(f"{names[hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()]}: longest row in each piece of {PIECE} s {[c['row'] for c in cut]}, double pulses {[c['double'] for c in cut]} of {[c['pulses'] for c in cut]} loud ones")


# ---------------------------------------------------------------- made-up callers
def caller(rng, n, clicks, loud, e, back):
    """Clicks of two beats 4.3 ms apart, the second 1.4 dB weaker, every 1.75 s with 4% of scatter, `loud` dB over the background with 2 dB of scatter"""
    t = np.arange(-24, 72) / FS; beat = lambda s: np.exp(-((t - s) / 0.0006) ** 2) * np.cos(2 * np.pi * 1800 * (t - s)); one = beat(0) + 10 ** (-1.4 / 20) * beat(0.0043)
    top = np.convolve(abs(hilbert(np.r_[np.zeros(100), one, np.zeros(100)])), np.ones(12) / 12, "same").max(); out = np.zeros(n, "f4"); at = rng.uniform(1, n / FS - 1.9 * clicks - 1)
    for _ in range(clicks):
        i = int(at * FS)
        if i + 72 < n: out[i - 24:i + 72] += one / top * back[i] * 10 ** ((loud + rng.normal(0, 2)) / 20)
        at += 1.75 * (1 + rng.normal(0, 0.04))
    return out


def planted_piece(x, rate, seed):
    y, e, back = heard(x, rate); rng = np.random.default_rng(seed); out = {(0, 0): row_by_plan(double_pulses(y, e, back)[0][:, 0], *STEP, EVEN)[0] >= ROW}
    for clicks in (24, 60):
        for loud in (12, 15, 18, 21, 24):
            z = y + caller(rng, len(y), clicks, loud, e, back); f = np.convolve(abs(hilbert(z)), np.ones(12) / 12, "same"); d = double_pulses(z, f, back)[0]; out[clicks, loud] = len(d) > 1 and row_by_plan(d[:, 0], *STEP, EVEN)[0] >= ROW
    return out


def planted_one(job):
    path, seed = job; x, rate, _ = first_piece(path); return planted_piece(x, rate, seed)


def say_planted(got):
    got = [g for g in got if not g[0, 0]]; print(f"callers planted in {len(got)} pieces without a row: found")
    for clicks in (24, 60): print(f"  {clicks} clicks: " + ", ".join(f"{loud} dB over the background {np.mean([g[clicks, loud] for g in got]):.0%}" for loud in (12, 15, 18, 21, 24)))


def power(sound=None):
    print(f"chance that a night of 24 pieces counts, with a row in at least {math.ceil(24 * SHARE)} of them")
    print("  " + ", ".join(f"rows in {p:.1%} of pieces: {binom.sf(math.ceil(24 * SHARE) - 1, 24, p):.1%}" for p in (0.005, 0.01, 0.022, 0.035, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5)))
    if sound:
        day = [p for p in sorted(pathlib.Path(sound).glob("VAC*.flac")) if sun(p.stem.split(".")[1]) > DAY]
        with ProcessPoolExecutor(4) as pool: say_planted(list(pool.map(planted_one, [(p, i) for i, p in enumerate(day)], chunksize=4)))


# ---------------------------------------------------------------- the recordings
def listing(prefix):
    out, page = [], None
    while True:
        u = f"{API}?maxResults=1000&fields=items(name,size,md5Hash),nextPageToken&prefix={urllib.parse.quote(prefix)}" + (f"&pageToken={page}" if page else "")
        d = json.load(urllib.request.urlopen(u, timeout=60)); out += [(i["name"], int(i["size"]), i["md5Hash"]) for i in d.get("items", []) if i["name"].endswith(".flac")]; page = d.get("nextPageToken")
        if not page: return out


def choose():
    rec = lambda name: re.search(r"(20\d{6}T\d{6}Z)", name.split("/")[-1])[1]; out = []
    def take(name, recorder, files, want, every=0):
        """All recordings of the night or the day, or the first one of each `every`-th hour UTC"""
        seen = set()
        for f in sorted(files, key=lambda f: rec(f[0])):
            r = rec(f[0]); h = sun(r); first = r[:11] not in seen; seen.add(r[:11])
            if (h < NIGHT if want == "night" else h > DAY) and (not every or first and int(r[9:11]) % every == 0): out.append((name, recorder, r, *f))
    of = lambda prefix, months: [f for m in months for f in listing(prefix + m)]
    june20, july20 = of(VAC20, ["202006"]), of(VAC20, ["202007"]); june18, summer18, autumn18 = of(VAC18, ["201806"]), of(VAC18, ["201807", "201808", "20180901"]), of(VAC18, ["201809"])
    nights = lambda files, a, b: [f for f in files if a <= night_of(rec(f[0])) <= b]
    take("gate", "VAC2019-510", june20, "day", 2); take("gate", "VAC2018-506", [f for f in june18 if rec(f[0]) >= "20180621"] + autumn18, "day", 2)
    rng = np.random.default_rng(20261227)
    for n, prefix in ELSEWHERE.items():
        have = {rec(f[0]): f for f in listing("adeon/audio/" + prefix)}; heard_ = sorted(r["recording"] for r in csv.DictReader(gzip.open(MINUTES / f"recordings/{n}.csv.gz", "rt")) if r["recording"] in have)
        out.extend(("gate", n, r, *have[r]) for r in sorted(rng.choice(heard_, 100, replace=False)))
    take("night", "VAC2019-510", nights(july20, "2020-07-01", "2020-07-31"), "night"); take("day", "VAC2019-510", july20, "day", 3)
    take("night", "VAC2018-506", nights(summer18, "2018-07-01", "2018-08-31"), "night"); take("day", "VAC2018-506", [f for f in summer18 if rec(f[0]) < "20180901"], "day", 3)
    take("june", "VAC2019-510", nights(june20 + july20, "2020-06-01", "2020-06-30"), "night", 2)
    with gzip.GzipFile(HERE / "recordings.csv.gz", "w", mtime=0) as f: f.write("".join(",".join(map(str, r)) + "\n" for r in [("set", "recorder", "recording", "file", "bytes", "md5"), *out]).encode())
    count = collections.defaultdict(lambda: [0, 0, set()])
    for s, n, r, _, size, _ in out: c = count[s, n]; c[0] += 1; c[1] += size; c[2].add(night_of(r) if s in ("night", "june") else r[:8])
    for (s, n), (k, size, d) in count.items(): print(f"{s:6s} {n}: {k} recordings of {len(d)} {'nights' if s in ('night', 'june') else 'days'}, {size / 1e9:.1f} GB")


def hear_one(r):
    for again in range(4):
        try: b = urllib.request.urlopen(BUCKET + urllib.parse.quote(r["file"]), timeout=120).read()
        except OSError: continue
        if base64.b64encode(hashlib.md5(b).digest()).decode() == r["md5"]: break
    else: return dict(r, problem="not the file of the list")
    x, rate, seconds = first_piece(io.BytesIO(b))
    if seconds < 0.99 * PIECE: return dict(r, problem="too short")
    out = dict(r, sun=sun(r["recording"]), **listen(x, rate))
    if r["set"] == "gate" and r["recorder"] == "VAC2018-506": out["planted"] = planted_piece(x, rate, int(r["recording"][4:8] + r["recording"][9:13]))
    return out


def hear(which, out, jobs=4):
    want = [r for r in csv.DictReader(gzip.open(HERE / "recordings.csv.gz", "rt")) if r["set"] == which]; folder = pathlib.Path(out); folder.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(int(jobs)) as pool: got = list(pool.map(hear_one, want, chunksize=4))
    bad = [r for r in got if "problem" in r]; print(f"{which}: {len(got) - len(bad)} heard, {len(bad)} not", *[(r["recorder"], r["recording"], r["problem"]) for r in bad[:20]])
    with open(folder / f"{which}.csv", "w") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(FIELDS); w.writerows([f"{r[k]:.4g}" if isinstance(r[k], float) else r[k] for k in FIELDS] for r in got if "problem" not in r)
    if any("planted" in r for r in got): (folder / "planted.json").write_text(json.dumps([{f"{a} {b}": bool(v) for (a, b), v in r["planted"].items()} for r in got if "planted" in r]))


# ---------------------------------------------------------------- gate and score
def read(out, which):
    """The pieces of a set, without those made after the recorder was lifted from the floor"""
    return [r for r in rows_of(out, which) if r["recording"] < LIFTED.get(r["recorder"], "3")]


def rows_of(out, which):
    return [{k: v if k in ("set", "recorder", "recording") else float(v) for k, v in r.items()} for r in csv.DictReader(open(pathlib.Path(out) / f"{which}.csv"))]


def upper(k, n):
    """Upper end of the 95% interval of a share (Clopper and Pearson)"""
    return beta.ppf(0.975, k + 1, n - k) if k < n else 1.0


def limits(out):
    """For each recorder the background above which it is deaf, and the false share to reckon with: the larger of its own by day and that of the other places"""
    g = read(out, "gate"); quiet = {n: np.median([r["background"] for r in g if r["recorder"] == n]) + DEAF for n in ("VAC2019-510", "VAC2018-506")}
    count = lambda x: (sum(r["row"] >= ROW for r in x), len(x)); away = count([r for r in g if r["recorder"] in ELSEWHERE]); own = {n: count([r for r in g if r["recorder"] == n and r["background"] <= quiet[n]]) for n in quiet}
    return quiet, away, own, {n: max(upper(*away), upper(*own[n])) for n in quiet}


def least(n, false):
    """Pieces with a row that a night of n pieces needs"""
    return max(math.ceil(n * SHARE), next(k for k in range(n + 2) if binom.sf(k - 1, n, false) < CHANCE))


def planted_found(out):
    """What the rule finds of the callers planted in VAC2018-506, in pieces without a row, and its share for 60 clicks 18 dB over the background"""
    got = [{tuple(map(int, k.split())): v for k, v in g.items()} for g in json.loads((pathlib.Path(out) / "planted.json").read_text())]; return got, float(np.mean([g[60, 18] for g in got if not g[0, 0]]))


def gate(out):
    quiet, away, own, false = limits(out); print(f"other places with hunting whales, 8 kHz: a row in {away[0]} of {away[1]} pieces")
    for n in quiet: print(f"{n} by day outside July and August: a row in {own[n][0]} of {own[n][1]} usable pieces. False share to reckon with {false[n]:.1%}, so a night of 24 pieces needs {least(24, false[n])}" + ("" if least(24, false[n]) <= 8 else ": MORE THAN A THIRD, NO VERDICT"))
    got, share = planted_found(out); print("VAC2018-506,", end=" "); say_planted(got); print(f"GATE for VAC2018-506: 60 clicks 18 dB over the background found in {share:.0%}, asked for {FOUND:.0%}:", "open" if share >= FOUND else "SHUT, NO VERDICT")


def score(out):
    quiet, _, _, false = limits(out); night, day = read(out, "night"), read(out, "day")
    for n in quiet:
        if n in LIFTED and not any(r["recorder"] == n for r in night): print(f"\n{n}: lifted from the floor before the first of these nights\n  BY THE PLAN, {n}: NO VERDICT, amendment 2"); continue
        a, b = ([r for r in x if r["recorder"] == n and r["background"] <= quiet[n]] for x in (night, day)); by = collections.defaultdict(list)
        for r in a: by[night_of(r["recording"])].append(r["row"] >= ROW)
        use = {k: v for k, v in sorted(by.items()) if len(v) >= USABLE}; sounds = {k: sum(v) >= least(len(v), false[n]) for k, v in use.items()}; share = np.mean(list(sounds.values())) if use else np.nan
        p, q = np.mean([r["row"] >= ROW for r in a]), np.mean([r["row"] >= ROW for r in b]); print(f"\n{n}: {len(by)} nights, {len(use)} with {USABLE} usable pieces or more. The double click sounds in {sum(sounds.values())} of them, {share:.0%}")
        print(f"  a row in {p:.0%} of {len(a)} pieces by night and in {q:.1%} of {len(b)} by day. Nights without: {', '.join(k for k, v in sounds.items() if not v) or 'none'}")
        said = "NO VERDICT, too few nights" if len(use) < ENOUGH else "NO VERDICT, too many false rows" if least(24, false[n]) > 8 else "NO VERDICT, planted callers are missed" if n == "VAC2018-506" and planted_found(out)[1] < FOUND else "YES, EVERY NIGHT OR NEARLY, AND NOT BY DAY" if share >= YES and q <= BY_DAY * p else "NO, NOT ON MOST NIGHTS" if share < NO else "BETWEEN, NEITHER YES NOR NO"
        print(f"  BY THE PLAN, {n}: {said}")
        for m in sorted({k[:7] for k in use}): v = [x for k, w in use.items() if k[:7] == m for x in w]; print(f"  {m}: {sum(s for k, s in sounds.items() if k[:7] == m)} of {sum(k[:7] == m for k in use)} nights, a row in {np.mean(v):.0%} of the pieces")
        print(f"  beside it: nights with a row in half of the pieces or more {sum(np.mean(v) >= 0.5 for v in use.values())}, in any piece {sum(any(v) for v in use.values())}")
        found = [r for r in a if r["row"] >= ROW]
        if found: print(f"  the rows by night: every {'/'.join(f'{v:.2f}' for v in np.percentile([r['interval'] for r in found], (10, 50, 90)))} s, gap {'/'.join(f'{v:.2f}' for v in np.percentile([r['gap'] for r in found], (10, 50, 90)))} ms (10/50/90%)")
        hours = collections.defaultdict(list)
        for r in a: hours[r["recording"][9:11]].append(r["row"] >= ROW)
        print("  by hour UTC: " + " ".join(f"{h}:{np.mean(v):.0%}" for h, v in sorted(hours.items())))
    print("\nBeside it, no verdict: VAC2019-510 in June 2020 by night, one piece in two hours, by the same rule"); by = collections.defaultdict(list)
    for r in read(out, "june"):
        if r["background"] <= quiet["VAC2019-510"]: by[(int(night_of(r["recording"])[8:]) - 1) // 5].append(r["row"] >= ROW)
    print("  " + ", ".join(f"{5 * k + 1} to {5 * k + 5} June: {sum(v)} of {len(v)}" for k, v in sorted(by.items())))


if __name__ == "__main__":
    steps = {"known": known, "jersey": jersey, "power": power, "choose": choose, "hear": hear, "gate": gate, "score": score}
    if len(sys.argv) < 2 or sys.argv[1] not in steps: sys.exit(__doc__)
    steps[sys.argv[1]](*sys.argv[2:])
