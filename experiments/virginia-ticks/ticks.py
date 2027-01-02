#!/usr/bin/env python3
"""Who clicks every 1.5 to 3 s at Virginia Canyons: sperm whales, other animals or a machine? Every rule stands in words in plan.md.

  ticks.py pick SET CLICKS OUT          the slow trains of a set and their usual trains, OUT/SET.csv. Reads the click tables of T-2986 only
  ticks.py sound SET OUT SOUND          download the recordings of OUT/SET.csv and check their MD5
  ticks.py measure SET CLICKS OUT SOUND pulses, beat, half beats and copies of every train, OUT/SET-measured.csv
  ticks.py power OUT                    what the test can find, from the controls alone
  ticks.py score OUT                    the planned score
  ticks.py tables OUT                   when and from where all slow trains came, against the usual ones
  ticks.py stay OUT                     amendment 2, test A: do the callers stay where they are?
  ticks.py twins OUT                    amendment 3, test C: is it one kind of double click?

SET: north (Northeast Channel, development), pilot (days with pilot whales, control), sperm (days with sperm whales, control), virginia (the test),
listed (slow trains in the recordings that T-3642 listed, told beside the test)."""
import base64
import bisect
import collections
import csv
import datetime
import gzip
import hashlib
import json
import os
import pathlib
import re
import sys
import urllib.parse
import urllib.request
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v, "1")
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
MINUTES = HERE.parent / "whale-minutes"
sys.path[:0] = [str(HERE.parent / "adeon"), str(HERE.parent / "start-stop")]
BUCKET = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
FOLDER = {"VAC2018-510": "adeon/audio/vac/amar510.1-2-3-4.16/audio/", "VAC2019-510": "adeon/audio/vac/adeon_vac_amar510.1-2-3-4.16/audio/",
          "2023": "aeon/audio/aeon1-nec/aeon_aeon1-nec_amar700.1-2-3-4.16000/audio/", "2024": "aeon/audio/aeon1-nec/aeon_aeon1-nec_amar370.1-2-3-4.16000/audio/",
          "BLE2018-384": "adeon/audio/ble/adeon_ble_amar384.1-2-3-4.16/audio/", "BLE2019-705": "adeon/audio/ble/adeon_ble_amar705.1-2-3-4.16/audio/",
          "SAV2018-509": "adeon/audio/sav/adeon_sav_amar509.1-2-3-4.16/audio/", "SAV2019-679": "adeon/audio/sav/adeon_sav_amar679.1-2-3-4.16/audio/"}
SETS = {"virginia": ("VAC2018-510", "VAC2019-510"), "listed": ("VAC2018-510", "VAC2019-510"), "north": ("2023", "2024"), "pilot": tuple(n for n in FOLDER if n[:3] in ("BLE", "SAV")), "sperm": tuple(n for n in FOLDER if n[:3] in ("BLE", "SAV"))}

BIN, WIDE, FEW, LEAST_APART, JUMP, HIGH, CLOSE, EDGE = 30.0, 2.5, 10, 5.0, 4.0, 60.0, 0.3, 1e-6   # the tracker of T-3642
SLOW, USUAL, LONG = (1.5, 3.0), (0.35, 1.4), 6.0       # s: median interval of a slow and of a usual train; longer gaps are pauses
ASKED = 2.0                                            # s: the question is about trains up to here, those above are told apart
CLICKS, EVEN = 40, 0.5                                 # least clicks of a train, least share of even pairs of intervals
MATES, DAYS, LEVEL = 2, 30, 3.0                        # usual trains for each slow one, at most so many days and dB apart
DRAWN, DRAWN_ABOVE = 80, 40                            # days drawn at Virginia Canyons, one slow train each, up to ASKED and above
MACHINE, CLOCK = 0.5, 5.0                              # a machine: intervals differ by less than so many %, or clicks keep an even beat to so many ms
LOST = 2.0                                             # dB: something louder than this stands halfway between the clicks, so every second click was lost
ECHO, LAG = 0.5, (6.0, 0.02)                           # copies: least share of clicks at one delay; longest delay and its width, s
BANDS = {"high": (1500, 1800, 7400), "wide": (300, 600, 7400)}      # Hz: filter from, spectrum from and to
LATER, SAME, NEAR_DAYS = (15, 70), 5.0, 15              # test A: minutes to the later recording, degrees, days from which chance is taken
TWIN, THIRD = 0.2, 0.1                                 # amendment 3: least likeness of the second beat to the first, greatest of a third one
DRAWS = 4000
FS = 16000


def turn(a, b):
    return (a - b + 180) % 360 - 180


# ---------------------------------------------------------------- trains, from the click tables
def directions(b):
    """Directions from which at least FEW clicks came in one half minute, busiest first: bearing, clicks (as a mask)"""
    out, free = [], np.ones(len(b), bool)
    while free.sum() >= FEW:
        x = np.sort(b[free]); y = np.r_[x, x + 360]
        n = np.searchsorted(y, x + 2 * WIDE + EDGE, "right") - np.arange(len(x)); i = int(np.argmax(n))
        if n[i] < FEW: break
        middle = float(np.median(y[i:i + n[i]])); near = free & (abs(turn(b, middle)) <= WIDE + EDGE)
        if near.sum() < FEW: break
        middle += float(np.median(turn(b[near], middle)))
        out.append((turn(middle, 0.0), near)); free &= abs(turn(b, middle)) > LEAST_APART + EDGE
    return out


def follow(t, b, bins):
    """Tracks: {half minute: bearing} and the numbers of their clicks"""
    tracks = []
    for k in range(bins):
        m = np.flatnonzero((t >= k * BIN) & (t < (k + 1) * BIN)); found = directions(b[m]); pairs = []
        for i, tr in enumerate(tracks):
            if k - tr["last"] <= 2: pairs += [(round(abs(turn(f[0], tr["way"][tr["last"]])), 6), i, j) for j, f in enumerate(found)]
        used, taken = set(), set()
        for d, i, j in sorted(pairs):
            if d <= JUMP * (k - tracks[i]["last"]) and i not in used and j not in taken:
                used.add(i); taken.add(j); tracks[i]["way"][k] = found[j][0]; tracks[i]["last"] = k; tracks[i]["n"].append(m[found[j][1]])
        tracks += [dict(way={k: f[0]}, last=k, n=[m[f[1]]]) for j, f in enumerate(found) if j not in taken]
    return tracks


def beat(t, loud):
    """Of clicks less than CLOSE apart only the loudest counts"""
    keep = []
    for i in np.lexsort((t, -loud)):
        j = bisect.bisect_left(keep, (t[i],))
        if (j == 0 or t[i] - keep[j - 1][0] >= CLOSE) and (j == len(keep) or keep[j][0] - t[i] >= CLOSE): keep.insert(j, (t[i], i))
    return np.array([x[1] for x in keep])


def steps(g):
    """Median interval, the share of neighbouring intervals that differ by less than a fifth, by how much an interval differs from the one before in % of the median (T-2564)"""
    q = g[g < LONG]
    if len(q) < 30: return np.nan, 0.0, np.nan
    u = float(np.median(q)); near = (q[1:], q[:-1]); ok = (g > 0.7 * u) & (g < 1.3 * u); k = ok[1:] & ok[:-1]
    both = (g[1:] < LONG) & (g[:-1] < LONG); share = float(np.mean(abs(g[1:][both] / g[:-1][both] - 1) < 0.2)) if both.any() else 0.0
    return u, share, float(100 * np.median(abs(np.diff(g))[k]) / u) if k.sum() >= 10 else np.nan


def tables(clicks, name):
    """Recordings of one recorder whose clicks fit the array: name, length, clicks"""
    import pyarrow.parquet as pq
    path = pathlib.Path(clicks) / f"{name}.parquet"
    if hashlib.sha256(path.read_bytes()).hexdigest() != {r["file"]: r["sha256"] for r in csv.DictReader(open(HERE / "inputs.csv"))}[path.name]: raise SystemExit(f"{path.name}: not the file in inputs.csv")
    fit = {r["recording"]: float(r["seconds"]) for r in csv.DictReader(gzip.open(MINUTES / f"recordings/{name}.csv.gz", "rt")) if r["fit"] and float(r["fit"]) >= 70}
    d = pq.read_table(path, columns=["recording", "second", "bearing", "height", "loud", "khz"]); r = d["recording"].combine_chunks(); names = r.dictionary.to_pylist(); r = r.indices.to_numpy()
    c = {k: d[k].to_numpy().astype(float) for k in ("second", "bearing", "height", "loud", "khz")}
    good = np.isfinite(c["bearing"]) & (c["height"] <= HIGH); r = r[good]; c = {k: v[good] for k, v in c.items()}; c["bearing"] = np.round(c["bearing"], 1)
    order = np.lexsort((c["second"], r)); r = r[order]; c = {k: v[order] for k, v in c.items()}
    for i in np.unique(r):
        if names[i] in fit:
            a, z = np.searchsorted(r, i), np.searchsorted(r, i, "right"); yield names[i], fit[names[i]], {k: v[a:z] for k, v in c.items()}


def trains(end, c):
    for tr in follow(c["second"], c["bearing"], int(end // BIN)):
        if len(tr["way"]) < 3: continue
        n = np.sort(np.concatenate(tr["n"])); n = n[beat(c["second"][n], c["loud"][n])]; t = c["second"][n]; u, share, uneven = steps(np.diff(t))
        if len(n) >= CLICKS and share >= EVEN:
            yield dict(first=min(tr["way"]), last=max(tr["way"]), bearing=round(tr["way"][max(tr["way"])], 3), interval=u, share=share, uneven=uneven, clicks=len(n),
                       loud=float(np.median(c["loud"][n])), khz=float(np.median(c["khz"][n])), height=float(np.median(c["height"][n]))), t


def closed(name):
    """Files and dates that others keep closed (T-1545, #1863)"""
    held = {r["path"].split(".")[-2] for r in csv.DictReader(open(HERE.parent / "adeon-coupling-files.csv")) if r["split"] == "held" and name.startswith(r["site"]) and name.endswith(r["path"].split("AMAR")[-1][:3])}
    return held, {r["day"] for r in csv.DictReader(open(HERE / "closed-days.csv"))} if name in ("2023", "2024") else set()


def days(name, which):
    """Days of the hourly list of JASCO: pilot whales marked and no sperm whale, or sperm whales in half of the hours or more and no pilot whale"""
    out = set()
    for r in csv.DictReader(open(MINUTES / "days.csv")):
        if r["recorder"] == name and r["jasco_pilot"] and r["jasco_sperm"]:
            p, s = float(r["jasco_pilot"]), float(r["jasco_sperm"])
            if (which == "pilot" and p > 0 and s == 0) or (which == "sperm" and p == 0 and s >= 0.5): out.add(r["day"])
    return out


def when(rec):
    return datetime.datetime.strptime(rec, "%Y%m%dT%H%M%SZ").timestamp() / 86400


def all_trains(a):
    which, clicks, name = a; held, shut = closed(name); only = days(name, which) if which in ("pilot", "sperm") else None
    return [dict(x, recorder=name, recording=rec) for rec, end, c in tables(clicks, name) if rec not in held and rec[:8] not in shut and (only is None or rec[:8] in only) for x, _ in trains(end, c)]


FIELDS = "role mate recorder recording first last bearing interval share uneven clicks loud khz height".split()


def show(v):
    return "" if isinstance(v, float) and v != v else f"{v:.3f}".rstrip("0").rstrip(".") if isinstance(v, float) else v


def write(path, fields, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(fields); w.writerows([[show(r.get(k, "")) for k in fields] for r in rows])


def pick(which, clicks, out):
    with ProcessPoolExecutor(4) as pool: rows = [x for r in pool.map(all_trains, [(which, clicks, n) for n in SETS[which]]) for x in r]
    rng = np.random.default_rng(1)
    if which in ("pilot", "sperm"):                                       # days of pilot whales: three recordings a day at most. Of the days of sperm whales 20, one recording each
        by = collections.defaultdict(set)
        for x in rows: by[x["recorder"], x["recording"][:8]].add(x["recording"])
        some = [by[k] for k in sorted(by)]; at = sorted(by)
        if which == "sperm": i = sorted(rng.choice(len(at), min(20, len(at)), False)); at, some = [at[k] for k in i], [some[k] for k in i]
        chosen = {(k[0], str(r)) for k, v in zip(at, some) for r in rng.choice(sorted(v), min(len(v), 3 if which == "pilot" else 1), False)}
        rows = [dict(x, role=which, mate=i) for i, x in enumerate(r for r in rows if (r["recorder"], r["recording"]) in chosen)]
    elif which == "listed":
        listed = {tuple(l.split(",")) for l in open(HERE / "listed.csv").read().split()}
        rows = [dict(x, role="listed", mate=i) for i, x in enumerate(r for r in rows if (r["recorder"], r["recording"]) in listed and SLOW[0] <= r["interval"] < SLOW[1])]
    else:
        slow = [x for x in rows if SLOW[0] <= x["interval"] < SLOW[1]]; usual = [x for x in rows if USUAL[0] <= x["interval"] <= USUAL[1]]; used, mates = set(), []
        if which == "north":                                              # 25 days, one slow train each
            by = collections.defaultdict(list)
            for x in slow: by[x["recorder"], x["recording"][:8]].append(x)
            slow = [by[at][rng.integers(len(by[at]))] for at in [sorted(by)[i] for i in sorted(rng.choice(len(by), 25, False))]]
        if which == "virginia":
            write(pathlib.Path(out) / "virginia-all.csv", FIELDS[2:], rows); print("all slow trains:", len(slow), "on", len({(x["recorder"], x["recording"][:8]) for x in slow}), "days"); drawn = []
            for some, n in (([x for x in slow if x["interval"] <= ASKED], DRAWN), ([x for x in slow if x["interval"] > ASKED], DRAWN_ABOVE)):
                by = collections.defaultdict(list)
                for x in some: by[x["recorder"], x["recording"][:8]].append(x)
                drawn += [by[at][rng.integers(len(by[at]))] for at in [sorted(by)[i] for i in sorted(rng.choice(len(by), min(n, len(by)), False))]]
            slow = drawn
        for i, s in enumerate(slow):
            s.update(role="slow", mate=i)
            near = sorted((abs(when(u["recording"]) - when(s["recording"])), abs(u["loud"] - s["loud"]), j) for j, u in enumerate(usual)
                          if j not in used and u["recorder"] == s["recorder"] and u["clicks"] >= s["clicks"] and abs(u["loud"] - s["loud"]) <= LEVEL)
            for d, _, j in near[:1 if which == "north" else MATES]:
                if d <= DAYS: used.add(j); mates.append(dict(usual[j], role="usual", mate=i))
        u = [x["interval"] for x in rows]; edges = [0, .35, .6, .8, 1, 1.2, 1.4, 1.5, 1.6, 1.8, 2, 2.25, 2.5, 3, 4, 6]
        print("even trains by median interval:", " ".join(f"{a}-{b}: {n}" for a, b, n in zip(edges, edges[1:], np.histogram(u, edges)[0])))
        rows = slow + mates
    write(pathlib.Path(out) / f"{which}.csv", FIELDS, rows)
    for role in dict.fromkeys(r["role"] for r in rows):
        x = [r for r in rows if r["role"] == role]; print(which, role, len(x), "trains", len({(r["recorder"], r["recording"]) for r in x}), "recordings", len({(r["recorder"], r["recording"][:8]) for r in x}), "days")


def read(path):
    return [{k: (v if k in ("role", "recorder", "recording") else float(v) if v else np.nan) for k, v in r.items()} for r in csv.DictReader(open(path))]


# ---------------------------------------------------------------- sound
def listing(folder):
    page, out = "", {}
    while page is not None:
        q = dict(prefix=folder, fields="nextPageToken,items(name,md5Hash,size)", maxResults=1000, **({"pageToken": page} if page else {}))
        r = json.load(urllib.request.urlopen("https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?" + urllib.parse.urlencode(q), timeout=60))
        for i in r.get("items", []):
            m = re.search(r"(\d{8}T\d{6}Z)", i["name"])
            if m: out[m[1]] = i["name"], i["md5Hash"], int(i["size"])
        page = r.get("nextPageToken")
    return out


def sound(which, out, folder):
    fetch(which, {(r["recorder"], r["recording"]) for r in read(pathlib.Path(out) / f"{which}.csv")}, folder)


def fetch(which, want, folder):
    folder = pathlib.Path(folder); folder.mkdir(exist_ok=True)
    want = [w for w in sorted(want) if not (folder / f"{w[0]}.{w[1]}.flac").exists()]
    with ThreadPoolExecutor(8) as pool:
        names = sorted({w[0] for w in want}); lists = dict(zip(names, pool.map(lambda n: listing(FOLDER[n]), names)))
        def one(w):
            name, md5, _ = lists[w[0]][w[1]]
            for k in range(4):
                try: b = urllib.request.urlopen(BUCKET + urllib.parse.quote(name), timeout=120).read()
                except OSError: continue
                if base64.b64encode(hashlib.md5(b).digest()).decode() == md5: (folder / f"{w[0]}.{w[1]}.flac").write_bytes(b); return len(b)
            print("PROBLEM", w); return 0
        n = list(pool.map(one, want))
    if want: print(which, len(want), "recordings fetched,", round(sum(n) / 1e9, 2), "GB")


def filtered(x, low):
    from scipy.signal import butter, sosfiltfilt
    return sosfiltfilt(butter(4, [low, 7600], "band", fs=FS, output="sos"), x, axis=1).astype("f4")


def pulses(ys, t):
    """The rule of T-1978 (length.py) in two bands: spacing of the pulses in ms, height of the peak, clear or not. The high band goes first, the wide one only helps where the high one is not clear"""
    import length
    fq = np.fft.rfftfreq(1024, 1 / FS); out = []
    for name, (_, low, high) in BANDS.items():
        y = ys[name]; m = (fq > low) & (fq < high); k = np.round(t * FS).astype(int); k = k[(k > 110) & (k < y.shape[1] - 400)]; k = k[np.linspace(0, len(k) - 1, min(len(k), 600)).astype(int)]
        f = np.log(abs(np.fft.rfft(np.stack([y[:, i - 64:i + 352] for i in k]), 1024, axis=2)[:, :, m]) ** 2 + 1e-12); f = (f - f.mean(2, keepdims=True)) * np.hanning(m.sum())
        c = abs(np.fft.fft(f, 4096, axis=2)[:, :, length.KEEP]); out.append(length.spacing(np.stack([c[0::2].mean(0), c[1::2].mean(0)])))
    return next((v for v in out if v[2]), out[0])


def twin(y, t, lead=32):
    """Amendment 3. Mean autocorrelation of the clicks with its sign: likeness of a second beat after 1.9 to 9 ms, its delay in ms (highest point of the envelope within 0.5 ms), likeness of a third one at twice the delay. The window begins `lead` samples before the time of the click"""
    from scipy.signal import hilbert
    k = np.round(t * FS).astype(int); k = k[(k > 200) & (k < y.shape[1] - 600)]; edge = np.r_[np.hanning(32)[:16], np.ones(lead + 272), np.hanning(64)[32:]]
    q = np.fft.irfft(abs(np.fft.rfft(np.stack([y[:, i - lead:i + 320] for i in k]) * edge, 8192, axis=2)) ** 2, axis=2)[:, :, :400]; m = (q / q[:, :, :1]).mean((0, 1)); i = 30 + int(m[30:145].argmax()); e = abs(hilbert(m)); j = max(i - 8, 1) + int(e[max(i - 8, 1):i + 9].argmax())
    return float(m[i]), 1000 * j / FS, float(m[2 * i - 4:2 * i + 5].max())


def halfway(y, t, u):
    """By how many dB the loudest moment halfway between two clicks, seen from the direction of the train, exceeds that at three and seven tenths of the gap"""
    k = np.round(t * FS).astype(int); k = k[(k > 200) & (k < y.shape[1] - 400)]
    w = np.stack([y[:, i - 24:i + 40] for i in k]); f = np.fft.rfft(w, 256, axis=2); lags = [0]
    for h in (1, 2, 3):
        c = np.fft.irfft((f[:, h] * np.conj(f[:, 0])).sum(0), 256); lags.append(int(np.r_[c[-12:], c[:13]].argmax()) - 12)
    n = y.shape[1]; s = sum(np.roll(y[h], -lags[h]) for h in range(4)); e = np.convolve(s * s, np.ones(8) / 8, "same"); out = []
    for a, b in zip(k, k[1:]):
        if 0.7 * u < (b - a) / FS < 1.3 * u:
            r = int(0.1 * (b - a)); top = [10 * np.log10(e[int(a + q * (b - a)) - r:int(a + q * (b - a)) + r].max() + 1e-20) for q in (0.3, 0.5, 0.7)]; out.append(top[1] - (top[0] + top[2]) / 2)
    return float(np.median(out)) if out else np.nan


def even_beat(t, u):
    """Spread (ms) of the clicks around an even beat, in the longest run without a gap that is not one beat"""
    g = np.diff(t); cut = np.flatnonzero(~((g > 0.7 * u) & (g < 1.3 * u))); a, z = max(zip(np.r_[0, cut + 1], np.r_[cut, len(g)]), key=lambda v: v[1] - v[0]); x = t[a:z + 1]
    if len(x) < 10: return np.nan
    i = np.arange(len(x)); return float(1000 * np.std(x - np.polyval(np.polyfit(i, x, 1), i)))


def copies(a, b):
    """Greatest share of the clicks of the rarer train that have a click of the other at one delay"""
    a, b = (a, b) if len(a) <= len(b) else (b, a); best = 0
    d = np.sort((b[None] - a[:, None]).ravel()); d = d[abs(d) <= LAG[0]]
    if len(d): best = (np.searchsorted(d, d + LAG[1], "right") - np.arange(len(d))).max()
    return min(1.0, best / len(a))


def measured(a):
    import soundfile
    folder, rows, end, c = a; name, rec = rows[0]["recorder"], rows[0]["recording"]; x, rate = soundfile.read(pathlib.Path(folder) / f"{name}.{rec}.flac", dtype="float32", always_2d=True)
    if rate != FS or x.shape[1] != 4: raise SystemExit(f"{name} {rec}: {rate} Hz, {x.shape[1]} channels")
    ys = {k: filtered(x.T, v[0]) for k, v in BANDS.items()}; y = ys["high"]; have = {(v["first"], v["last"], v["bearing"]): t for v, t in trains(end, c)}; out = []
    for r in rows:
        t = have[int(r["first"]), int(r["last"]), r["bearing"]]; n = int(r["use"]); s = t[np.linspace(0, len(t) - 1, n).astype(int)] if n < len(t) else t
        same, apart, third = twin(y, t); ms, high, ok = pulses(ys, s); half = [pulses(ys, q)[0] for q in (t[:len(t) // 2], t[len(t) // 2:])]; u = r["interval"]
        g = np.diff(t); med = [float(np.median(q)) for k in range(int(r["first"]), int(r["last"]) + 1) for q in [g[(t[1:] >= k * BIN) & (t[1:] < (k + 1) * BIN) & (g < LONG)]] if len(q) >= 5]
        out.append(dict(r, spacing=ms, peak=high, clear=int(ok), spacing_first=half[0], spacing_second=half[1], halfway=halfway(y, t, u), halved=halfway(y, t[::2], 2 * u), spread_ms=even_beat(t, u),
                        fastest=min(med, default=np.nan), early=float(np.median(g[:len(g) // 2])), late=float(np.median(g[len(g) // 2:])), twin=same, twin_ms=apart, third=third, copy=max([copies(t, q) for k, q in have.items() if k != (int(r["first"]), int(r["last"]), r["bearing"])], default=0.0)))
    return out


MORE = FIELDS + "use spacing peak clear spacing_first spacing_second halfway halved spread_ms fastest early late copy twin twin_ms third".split()


def measure(which, clicks, out, folder):
    rows = read(pathlib.Path(out) / f"{which}.csv"); of = {r["mate"]: r["clicks"] for r in rows if r["role"] == "slow"}; by = collections.defaultdict(list)
    for r in rows: r["use"] = min(r["clicks"], of.get(r["mate"], r["clicks"]) if r["role"] == "usual" else r["clicks"]); by[r["recorder"], r["recording"]].append(r)
    jobs = [(folder, by[name, rec], end, c) for name in sorted({k[0] for k in by}) for rec, end, c in tables(clicks, name) if (name, rec) in by]
    with ProcessPoolExecutor(4) as pool: done = [x for r in pool.map(measured, jobs) for x in r]
    write(pathlib.Path(out) / f"{which}-measured.csv", MORE, sorted(done, key=lambda r: (r["role"], r["mate"], r["recorder"], r["recording"], r["first"])))
    for role in dict.fromkeys(r["role"] for r in done) if which != "virginia" else ():
        x = [r for r in done if r["role"] == role]; tell(f"{which}, {role}", x)


# ---------------------------------------------------------------- reading
def machine(r):
    return r["uneven"] < MACHINE or r["spread_ms"] < CLOCK


def double(r):
    return r["twin"] > TWIN and r["third"] < THIRD


def tell(name, x):
    if not x: return print(f"{name}: none")
    ok = [r["spacing"] for r in x if r["clear"]]; q = lambda k, p=(10, 50, 90): "/".join(f"{v:.2f}" for v in np.nanpercentile([r[k] for r in x], p))
    print(f"{name}: clear pulses in {len(ok)} of {len(x)} ({len(ok) / len(x):.0%}), {len({(r['recorder'], r['recording'][:8]) for r in x})} days. Spacing " + ("/".join(f"{v:.2f}" for v in np.percentile(ok, (10, 50, 90))) if ok else "none") +
          f" ms, 5.2 ms or more in {sum(v >= 5.2 for v in ok)}. Uneven {q('uneven')}%, off an even beat {q('spread_ms')} ms, machines: {sum(map(machine, x))}. "
          f"Halfway {q('halfway')} dB, above {LOST:g} dB in {sum(r['halfway'] > LOST for r in x)}; with every second click taken out {q('halved')} dB, above in {sum(r['halved'] > LOST for r in x)}. Halves of the train agree within 0.15 ms in {sum(abs(r['spacing_first'] - r['spacing_second']) < 0.15 for r in x if r['clear'])} of the clear ones")


def part(slow, usual, other, rng=None):
    """Share of the slow trains that are sperm whales: 0 if their pulses are clear as rarely as on days of pilot whales, 1 if as often as those of usual trains. Days are drawn whole"""
    def group(rows, key):
        by = collections.defaultdict(lambda: [0, 0])
        for r in rows: by[key(r)][0] += r["clear"]; by[key(r)][1] += 1
        return np.array(list(by.values()), float), list(by)
    day = {r["mate"]: (r["recorder"], r["recording"][:8]) for r in slow}; s, names = group(slow, lambda r: day[r["mate"]]); u0, un = group(usual, lambda r: day[r["mate"]]); o, _ = group(other, lambda r: (r["recorder"], r["recording"][:8]))
    u = np.zeros_like(s)
    for v, k in zip(u0, un): u[names.index(k)] = v
    one = lambda s, u, o: (s[..., 0].sum(-1) / s[..., 1].sum(-1), u[..., 0].sum(-1) / np.maximum(u[..., 1].sum(-1), 1), o[..., 0].sum(-1) / o[..., 1].sum(-1))
    a, b, c = one(s, u, o); rng = rng or np.random.default_rng(2); i = rng.integers(len(s), size=(DRAWS, len(s))); j = rng.integers(len(o), size=(DRAWS, len(o))); A, B, C = one(s[i], u[i], o[j])
    with np.errstate(divide="ignore", invalid="ignore"): m = np.where(B > C, (A - C) / (B - C), np.nan)
    ends = np.nanpercentile(m, (2.5, 97.5)) if np.isnan(m).mean() <= 0.025 else (np.nan, np.nan)      # usual trains no clearer than the days of pilot whales: nothing can be said
    return a, b, c, (a - c) / (b - c) if b > c else np.nan, *ends, np.percentile(A, (2.5, 97.5))


def verdict(low, high):
    return "SPERM WHALES MAKE MOST OF THEM" if low > 0.5 else "MOST ARE MADE BY SOMEBODY ELSE" if high < 0.5 else "UNDECIDED"


def larger(slow, usual, rng):
    """Mean logarithm of the pulse spacing, slow less usual trains, clear ones only. Days are drawn whole"""
    day = {r["mate"]: (r["recorder"], r["recording"][:8]) for r in slow}; names = sorted(set(day.values())); M = np.zeros((len(names), 4))
    for rows, k in ((slow, 0), (usual, 2)):
        for r in rows:
            if r["clear"]: M[names.index(day[r["mate"]])][[k, k + 1]] += (np.log(r["spacing"]), 1)
    f = lambda q: q[..., 0] / np.where(q[..., 1] > 0, q[..., 1], np.nan) - q[..., 2] / np.where(q[..., 3] > 0, q[..., 3], np.nan)
    return float(f(M.sum(0))), *np.nanpercentile(f(M[rng.integers(len(M), size=(DRAWS, len(M)))].sum(1)), (2.5, 97.5))


def single(rows):
    """A train that repeats another one of its recording at one delay counts once, the louder one stays"""
    keep = []
    for r in sorted(rows, key=lambda r: -r["loud"]):
        if r["copy"] < ECHO or not any(k["recorder"] == r["recorder"] and k["recording"] == r["recording"] and k["copy"] >= ECHO for k in keep): keep.append(r)
    return keep


def score(out):
    out = pathlib.Path(out); rows = read(out / "virginia-measured.csv"); other = read(out / "pilot-measured.csv"); every = [r for r in rows if r["role"] == "slow"]; one = single(every); tell("days of pilot whales", other)
    print(f"copies left out: {len(every) - len(one)}")
    for name, slow in ((f"PLANNED, {SLOW[0]} to {ASKED} s", [r for r in one if r["interval"] <= ASKED]), (f"beside it, {ASKED} to {SLOW[1]} s", [r for r in one if r["interval"] > ASKED])):
        mates = {r["mate"] for r in slow}; usual = [r for r in rows if r["role"] == "usual" and r["mate"] in mates]; print(f"\n{name}"); tell("slow trains", slow); tell("usual trains", usual)
        if slow: print(f"a half minute at the usual pace, under {USUAL[1]} s, in {sum(r['fastest'] < USUAL[1] for r in slow)} of {len(slow)} slow trains; faster in the second half of the train: {sum(r['late'] < r['early'] for r in slow)}")
        if not slow or not usual: print("QUESTION 1: UNDECIDED, no trains"); continue
        a, b, c, m, low, high, ci = part(slow, usual, other)
        print(f"clear pulses: slow {a:.1%} ({ci[0]:.1%} to {ci[1]:.1%}), usual {b:.1%}, days of pilot whales {c:.1%}\nshare of sperm whales {m:.2f} ({low:.2f} to {high:.2f})\nQUESTION 1: {'A MACHINE MAKES MOST OF THEM' if sum(map(machine, slow)) > len(slow) / 2 else verdict(low, high)}")
        d, l, h = larger(slow, usual, np.random.default_rng(3)); print(f"QUESTION 2: spacing of slow trains {np.expm1(d):+.1%} ({np.expm1(l):+.1%} to {np.expm1(h):+.1%}): " + ("LARGER WHALES" if l > 0 else "SMALLER WHALES" if h < 0 else "UNDECIDED"))
        big = collections.Counter((r["recorder"], r["recording"][:8]) for r in slow).most_common(1)[0]; rest = [r for r in slow if (r["recorder"], r["recording"][:8]) != big[0]]; keep = {r["mate"] for r in rest}
        if rest: _, _, _, m, low, high, _ = part(rest, [r for r in usual if r["mate"] in keep], other); print(f"without {big[0][1]}, {big[1]} trains: {m:.2f} ({low:.2f} to {high:.2f})")
        false = np.linspace(0, 1, 201); hold = [f for f in false if b > f and (ci[0] - f) / (b - f) > 0.5]; print(f"the slow trains stay above half up to a false rate of {max(hold):.0%}" if hold else "no false rate puts them above half")


def tables_(out):
    """Told beside the score, from the click tables only"""
    rows = read(pathlib.Path(out) / "virginia-all.csv"); slow = [r for r in rows if SLOW[0] <= r["interval"] < SLOW[1]]; usual = [r for r in rows if USUAL[0] <= r["interval"] <= USUAL[1]]
    share = lambda x, f, keys: " ".join(f"{k}:{n / len(x):.0%}" for k in keys for n in [sum(f(r) == k for r in x)])
    for rec in SETS["virginia"]:
        for name, x in (("slow", [r for r in slow if r["recorder"] == rec]), ("usual", [r for r in usual if r["recorder"] == rec])):
            q = lambda k: "/".join(f"{v:.1f}" for v in np.percentile([r[k] for r in x], (10, 50, 90))); days = collections.Counter(r["recording"][:8] for r in x)
            print(f"{rec} {name}: {len(x)} trains, {len(days)} days, most on one day {max(days.values())}\n  month  " + share(x, lambda r: r["recording"][:6], sorted({r["recording"][:6] for r in rows if r["recorder"] == rec})) + "\n  hour   " + share(x, lambda r: int(r["recording"][9:11]) // 3 * 3, range(0, 24, 3)) +
                  "\n  minute " + share(x, lambda r: int(r["recording"][11:13]) // 20 * 20, (0, 20, 40)) + "\n  from   " + share(x, lambda r: int(r["bearing"] % 360 // 45 * 45), range(0, 360, 45)) + f"\n  height {q('height')}  loud {q('loud')} dB  kHz {q('khz')}  uneven {q('uneven')}%  clicks {q('clicks')}  half minutes {np.mean([r['last'] - r['first'] + 1 for r in x]):.1f}")
    by = collections.defaultdict(list)
    for r in usual: by[r["recorder"], r["recording"]].append(r["bearing"])
    with_usual = [r for r in slow if by[r["recorder"], r["recording"]]]; near = lambda way: np.mean([any(abs(turn(b, r["bearing"] + way)) <= 8 for b in by[r["recorder"], r["recording"]]) for r in with_usual])
    print(f"a usual train in the same recording: {len(with_usual)} of {len(slow)} slow trains. From within 8 degrees: {near(0):.1%}, from as near to a direction 90, 180, 270 degrees away: " + ", ".join(f"{near(w):.1%}" for w in (90, 180, 270)))
    two = collections.Counter((r["recorder"], r["recording"]) for r in slow); print("slow trains in one recording:", dict(sorted(collections.Counter(two.values()).items())))


def stay(out):
    rows = read(pathlib.Path(out) / "virginia-all.csv"); per = {}
    for name, (low, high) in (("slow", SLOW), ("usual", USUAL)):
        by = collections.defaultdict(list)
        for r in rows:
            if low <= r["interval"] < high or r["interval"] == high == USUAL[1]:
                t = datetime.datetime.strptime(r["recording"], "%Y%m%dT%H%M%SZ"); by[r["recorder"]].append((t.toordinal(), t.hour * 60 + t.minute + t.second / 60, r["bearing"], r["recording"]))
        for rec, v in by.items():
            v = np.array([x[:3] for x in v]); full = v[:, 0] * 1440 + v[:, 1]
            for d, m, b in v:
                ahead = full - (d * 1440 + m); later = v[(ahead >= LATER[0]) & (ahead <= LATER[1])]
                if not len(later): continue
                hit = np.any(abs(turn(later[:, 2], b)) <= SAME); clock = abs((v[:, 1] - m + 720) % 1440 - 720) <= LATER[1]; other = []
                for day in np.unique(v[(v[:, 0] != d) & (abs(v[:, 0] - d) <= NEAR_DAYS) & clock, 0]): other.append(np.any(abs(turn(v[(v[:, 0] == day) & clock, 2], b)) <= SAME))
                if other: per.setdefault((rec, d), {}).setdefault(name, []).append((hit, np.mean(other)))
    keys = sorted(per); M = np.array([[f(per[k].get(n, [])) for n in ("slow", "usual") for f in (lambda x: sum(a for a, _ in x), lambda x: sum(b for _, b in x), len)] for k in keys], float); i = np.random.default_rng(4).integers(len(M), size=(DRAWS, len(M))); D = M[i].sum(1); T = M.sum(0)
    part_ = lambda q, k: (q[..., k] - q[..., k + 1]) / q[..., k + 2]; ci = lambda v: "{:+.2f} to {:+.2f}".format(*np.percentile(v, (2.5, 97.5)))
    for n, k in (("slow", 0), ("usual", 3)): print(f"{n}: {T[k + 2]:.0f} trains with a later one on {int((M[:, k + 2] > 0).sum())} days, same direction {T[k] / T[k + 2]:.1%}, by chance {T[k + 1] / T[k + 2]:.1%}, stay {part_(T, k):+.2f} ({ci(part_(D, k))})")
    diff = part_(D, 0) - part_(D, 3); a, b = np.percentile(part_(D, 0), 2.5), np.percentile(diff, (2.5, 97.5)); print(f"slow less usual {part_(T, 0) - part_(T, 3):+.2f} ({ci(diff)})")
    print("TEST A:", "IT SITS STILL" if a > 0.25 and b[0] > 0 else "IT MOVES LIKE THE WHALES" if b[0] <= 0 <= b[1] and a <= 0.25 else "OPEN")


def twins(out):
    """Amendment 3, test C"""
    out = pathlib.Path(out); rows = [r for r in read(out / "virginia-measured.csv")]; slow = [r for r in rows if r["role"] == "slow" and r["interval"] <= ASKED]; groups = {"slow, 1.5 to 2 s": slow, "slow, 2 to 3 s": [r for r in rows if r["role"] == "slow" and r["interval"] > ASKED], "usual": [r for r in rows if r["role"] == "usual"]}
    if (out / "listed-measured.csv").exists(): groups["listed by T-3642"] = read(out / "listed-measured.csv")
    for n in ("north", "sperm", "pilot"): groups[f"control: {n}"] = read(out / f"{n}-measured.csv")
    for name, x in groups.items():
        d = [r for r in x if double(r)]; ms = [r["twin_ms"] for r in d]
        print(f"{name}: double {len(d)} of {len(x)} ({len(d) / len(x):.0%}) on {len({(r['recorder'], r['recording'][:8]) for r in d})} days" + (f", 10/50/90% of the delay {'/'.join(f'{v:.2f}' for v in np.percentile(ms, (10, 50, 90)))} ms" if d else "") + f". Clear pulses in {sum(r['clear'] for r in d):.0f} of the double, {sum(r['clear'] for r in x if not double(r)):.0f} of {len(x) - len(d)} others")
    by = collections.defaultdict(list)
    for r in slow: by[r["recorder"], r["recording"][:8]].append(double(r))
    v = np.array([np.mean(x) for x in by.values()]); low, high = np.percentile(v[np.random.default_rng(5).integers(len(v), size=(DRAWS, len(v)))].mean(1), (2.5, 97.5)); d = [r for r in slow if double(r)]; a, b = np.percentile([r["twin_ms"] for r in d], (10, 90)) if d else (0, 9)
    both = all(any(r["recorder"] == n for r in d) for n in SETS["virginia"]); print(f"share of double trains, 1.5 to 2 s: {v.mean():.2f} ({low:.2f} to {high:.2f})\nTEST C:", "ONE KIND OF DOUBLE CLICK MAKES MOST OF THEM" if low > 0.5 and b - a < 1 and both else "MOST ARE NO DOUBLE CLICKS" if high < 0.5 else "OPEN")


def power(out):
    """Trains are drawn from the controls: sperm whales from the slow trains of the Northeast Channel, others from the days of pilot whales"""
    out = pathlib.Path(out); north = read(out / "north-measured.csv"); s = [r["clear"] for r in north if r["role"] == "slow"]; u = [r["clear"] for r in north if r["role"] == "usual"]; other = read(out / "pilot-measured.csv"); o = [r["clear"] for r in other]; rng = np.random.default_rng(7)
    global DRAWS; DRAWS = 500; print("slow trains, two on a day | share of sperm whales | read as sperm whales, somebody else, undecided")
    for n in (10, 20, 40, 80):
        for q in (0, 0.25, 0.5, 0.75, 1):
            c = collections.Counter()
            for _ in range(200):
                same = rng.random(n // 2) < q; S = [dict(recorder="", recording=f"{i // 2:08d}", mate=i, clear=rng.choice(s if same[i // 2] else o)) for i in range(n)]; U = [dict(mate=i // 2, clear=rng.choice(u)) for i in range(2 * n)]
                *_, low, high, _ = part(S, U, other, rng); c[verdict(low, high)[:4]] += 1
            print(f"{n:3d} {q:.2f}  {c['SPER'] / 2:.0f}% {c['MOST'] / 2:.0f}% {c['UNDE'] / 2:.0f}%", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]; steps_ = dict(pick=(pick, 4), sound=(sound, 4), measure=(measure, 5), power=(power, 2), score=(score, 2), tables=(tables_, 2), stay=(stay, 2), twins=(twins, 2))
    if not a or a[0] not in steps_ or len(a) != steps_[a[0]][1]: sys.exit(__doc__)
    steps_[a[0]][0](*a[1:])
