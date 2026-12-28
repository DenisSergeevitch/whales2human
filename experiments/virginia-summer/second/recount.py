"""Second program for the plan "does the double click of Virginia Canyons sound every summer night?"

Written from the text of the plan alone, without the first program. Where the text leaves a choice, the comment
says CHOICE and notes.md quotes the sentence. Changed once, for amendment 1 of the plan, before any night was opened:
the planted beat, the double pulses moved in time, the nights of 25 to 30 pieces. Changed again for amendment 2,
before any table of the sets night, day and june was made: VAC2019-510 after its lifting. The rule is as it was.

    recount.py hear SET SOUNDFOLDER OUT      hears the pieces of one set, writes OUT/SET.csv
    recount.py gate OUT [SOUNDFOLDER]        reads OUT/gate.csv, plants callers, writes OUT/planted.csv and gate.txt
    recount.py score OUT                     reads night.csv, day.csv, june.csv, gate.csv, planted.csv; verdicts

The list of recordings: environment variable RECORDINGS, or --list PATH.
The sound for `gate`: the third argument, or environment variable SOUND. Processes: environment variable PROCS (2).
"""
import csv
import datetime as dt
import gzip
import os
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soundfile as sf
from numba import njit
from scipy import signal
from scipy.ndimage import uniform_filter1d
from scipy.stats import beta, binom

RATE = 8000
SECONDS = 297
LATITUDE, LONGITUDE = 37.2, -74.5
SUMMERS = ("VAC2018-506", "VAC2019-510")
VERDICT = "VAC2018-506"                           # amendment 2: the only recorder that gets a verdict
LIFTED = {"VAC2019-510": "20200630T164000Z"}      # amendment 2: from here on the recorder was not on the sea floor
OTHERS = ("BLE2018-508", "HAT2018-381", "SAV2018-505", "WIL2018-379")
GAP_UNSEEN = ("night", "day", "june")             # the gap of these sets is the outcome of another test: never written
COLUMNS = ["set", "recorder", "recording", "sun", "background", "pulses", "double", "row", "interval", "gap"]

# ---------------------------------------------------------------- the rule, numbers of the plan

LOUD_DB = 12.0             # a loud pulse is this far over the background
APART = 0.020              # s, from a higher peak
BEFORE, AFTER = 80, 140    # samples: 10 ms before, 17.5 ms after the peak
EDGE_IN, EDGE_OUT = 8, 16  # samples smoothed at the two edges
GAP_LOOK = (27, 43)        # samples, where the gap is looked for
GAP_MS = (3.6, 5.2)
LIKE, LIKE_SHARE = 0.30, 0.85
LIKE_LOOK = (12, 72)       # samples: 1.5 to 9 ms
THIRD = 0.15
STEP = (1.4, 3.1)          # s
SCATTER = 0.12
MOST = 1500                # double pulses looked at in a piece
ROW = 12                   # double pulses that make a row

BAND = signal.butter(4, [1200, 3700], "bandpass", fs=RATE, output="sos")


def sound_of(path):
    """Hydrophone 1, first 297 s, at 8 kHz."""
    with sf.SoundFile(path) as f:
        fs = f.samplerate
        x = f.read(SECONDS * fs, dtype="float64", always_2d=True)[:, 0]
    if fs != RATE:
        x = signal.resample(x, round(len(x) * RATE / fs))      # CHOICE: how it is "brought to 8 kHz"
    return x


def envelope_of(band):
    return uniform_filter1d(np.abs(signal.hilbert(band)), 12)


def background_of(env):
    """Background in every second (held for the whole second), and the one number of the piece."""
    whole = max(1, len(env) // RATE)
    seconds = np.median(env[:whole * RATE].reshape(whole, -1), axis=1) if len(env) >= RATE else np.array([np.median(env)])
    middle = float(np.median(seconds))
    held = np.minimum(seconds, 3 * middle)
    each = np.repeat(held, RATE)
    if len(each) < len(env):                                    # a last part of a second takes the last value
        each = np.r_[each, np.full(len(env) - len(each), held[-1])]
    return each[:len(env)], middle


def loud_pulses(env, each):
    """Peaks 12 dB over the background with no higher peak within 20 ms."""
    peaks, _ = signal.find_peaks(env)
    peaks = peaks[env[peaks] >= each[peaks] * 10 ** (LOUD_DB / 20)]
    reach = round(APART * RATE)
    keep = []
    for p in peaks:                                             # CHOICE: a peak yields to any higher one nearby
        a, b = max(0, p - reach + 1), min(len(env), p + reach)
        near = peaks[np.searchsorted(peaks, a):np.searchsorted(peaks, b)]
        h = env[near]
        if env[p] >= h.max() and not np.any((h == env[p]) & (near < p)):
            keep.append(p)
    return np.array(keep, dtype=int)


def _taper():
    w = np.ones(BEFORE + AFTER)
    w[:EDGE_IN] = 0.5 - 0.5 * np.cos(np.pi * (np.arange(EDGE_IN) + 0.5) / EDGE_IN)
    w[-EDGE_OUT:] = (0.5 - 0.5 * np.cos(np.pi * (np.arange(EDGE_OUT) + 0.5) / EDGE_OUT))[::-1]
    return w


TAPER = _taper()


def double_pulses(band, peaks):
    """Which peaks are double, and the gap of each in samples."""
    good = peaks[(peaks >= BEFORE) & (peaks + AFTER <= len(band))]
    if not len(good):
        return good, np.array([], dtype=int)
    cut = band[good[:, None] + np.arange(-BEFORE, AFTER)] * TAPER
    n = 1024
    power = np.abs(np.fft.rfft(cut, n)) ** 2
    ac = np.fft.irfft(power, n)
    ac /= ac[:, :1]                                             # CHOICE: likeness = share of the value at lag 0
    # the envelope of the autocorrelation, both sides of lag 0 taken into account (the array is circular)
    env = np.abs(np.fft.ifft(np.fft.fft(ac, axis=1) * np.r_[1, np.full(n // 2 - 1, 2), 1, np.zeros(n // 2 - 1)], axis=1))
    lo, hi = GAP_LOOK
    gap = lo + np.argmax(env[:, lo:hi + 1], axis=1)
    rows = np.arange(len(good))
    there = np.max([ac[rows, gap + d] for d in range(-2, 3)], axis=0)
    highest = ac[:, LIKE_LOOK[0]:LIKE_LOOK[1] + 1].max(axis=1)
    third = np.max([ac[rows, 2 * gap + d] for d in range(-3, 4)], axis=0)
    ms = gap * 1000 / RATE
    ok = (ms >= GAP_MS[0]) & (ms <= GAP_MS[1]) & (there > LIKE) & (there >= LIKE_SHARE * highest) & (third < THIRD)
    return good[ok], gap[ok]


@njit
def longest_row(t, lo, hi, scatter):
    """The longest row in the times t, found among all rows and not step by step.

    A state is "this pulse, the one before it, and whether one pulse is missing between them".
    Returns the numbers of the pulses of the row and the step of each pair (halved where one is missing).
    """
    n = len(t)
    first = np.zeros(n + 1, np.int64)
    count = 0
    for turn in range(2):
        if turn == 1:
            before = np.zeros(count, np.int64)
            missing = np.zeros(count, np.int64)
            step = np.zeros(count)
            length = np.zeros(count, np.int64)
            back = np.full(count, -1)
            count = 0
        for j in range(n):
            first[j] = count
            i = j - 1
            while i >= 0 and t[j] - t[i] <= 2 * hi:
                for m in range(2):
                    s = (t[j] - t[i]) / (m + 1)
                    if lo <= s <= hi:
                        if turn == 1:
                            before[count], missing[count], step[count], length[count] = i, m, s, 2
                            for k in range(first[i], first[i + 1]):
                                if m and missing[k]:
                                    continue
                                if abs(s - step[k]) <= scatter * step[k] and length[k] + 1 > length[count]:
                                    length[count] = length[k] + 1
                                    back[count] = k
                        count += 1
                i -= 1
            first[j + 1] = count
    if count == 0:
        return np.zeros(min(n, 1), np.int64), np.zeros(0)
    k = int(np.argmax(length))
    j = int(np.searchsorted(first, k, side="right")) - 1
    pulses, steps = [j], [step[k]]
    while True:
        pulses.append(before[k])
        if back[k] < 0:
            break
        k = back[k]
        steps.append(step[k])
    return np.array(pulses[::-1]), np.array(steps[::-1])


def rule(x, rng=None):
    """The whole rule on one piece of sound at 8 kHz. `moved` is the longest row after every double pulse has been
    moved by a random time of up to 2 s to either side, with the draws of rng."""
    band = signal.sosfiltfilt(BAND, x)
    env = envelope_of(band)
    each, middle = background_of(env)
    peaks = loud_pulses(env, each)
    doubles, gaps = double_pulses(band, peaks)
    looked, looked_gaps = doubles, gaps
    if len(doubles) > MOST:                                     # CHOICE: loudest = furthest over the background
        best = np.sort(np.argsort(-env[doubles] / each[doubles], kind="stable")[:MOST])
        looked, looked_gaps = doubles[best], gaps[best]
    row, steps = longest_row(looked / RATE, STEP[0], STEP[1], SCATTER)
    moved = np.sort(looked / RATE + rng.uniform(-2, 2, len(looked))) if rng is not None else looked / RATE
    return dict(moved=len(longest_row(moved, STEP[0], STEP[1], SCATTER)[0]),
                background=20 * np.log10(max(middle, 1e-12)), pulses=len(peaks), double=len(doubles), row=len(row),
                interval=float(np.median(steps)) if len(steps) else None,
                gap=float(np.median(looked_gaps[row])) * 1000 / RATE if len(row) else None)


# ---------------------------------------------------------------- the list, the sun, the tables

def start_of(recording):
    return dt.datetime.strptime(recording, "%Y%m%dT%H%M%SZ")


def sun_height(when):
    """Height of the middle of the sun over the horizon in degrees, no refraction (Astronomical Almanac, 0.01 deg)."""
    d = (when - dt.datetime(2000, 1, 1, 12)).total_seconds() / 86400
    g = np.radians((357.529 + 0.98560028 * d) % 360)
    q = (280.459 + 0.98564736 * d) % 360
    lam = np.radians(q + 1.915 * np.sin(g) + 0.020 * np.sin(2 * g))
    tilt = np.radians(23.439 - 0.00000036 * d)
    right = np.arctan2(np.cos(tilt) * np.sin(lam), np.cos(lam))
    decl = np.arcsin(np.sin(tilt) * np.sin(lam))
    sidereal = np.radians((280.46061837 + 360.98564736629 * d + LONGITUDE) % 360)
    lat = np.radians(LATITUDE)
    return float(np.degrees(np.arcsin(np.sin(lat) * np.sin(decl) + np.cos(lat) * np.cos(decl) * np.cos(sidereal - right))))


def sun_of(recording):
    return sun_height(start_of(recording) + dt.timedelta(seconds=SECONDS / 2))


def night_of(recording):
    return (start_of(recording) - dt.timedelta(hours=17)).date()


def recordings(name=None):
    path = os.environ["RECORDINGS"]
    with (gzip.open if path.endswith(".gz") else open)(path, "rt", newline="") as f:
        return [r for r in csv.DictReader(f) if name is None or r["set"] == name]


def say(value, digits):
    return "" if value is None else f"{value:.{digits}f}"


def save(path, columns, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, columns, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def table(path):
    with open(path, newline="") as f:
        out = list(csv.DictReader(f))
    for r in out:
        r["background"], r["row"], r["double"] = float(r["background"]), int(r["row"]), int(r["double"])
        r["interval"] = float(r["interval"]) if r["interval"] else None
        r["has"] = r["row"] >= ROW
    return out


def lifted(r):
    return r["recorder"] in LIFTED and r["recording"] >= LIFTED[r["recorder"]]


def on_the_floor(rows):
    return [r for r in rows if not lifted(r)]


def hear_one(path):
    seed = [int(part) for part in os.path.basename(path).split(".")[1].rstrip("Z").split("T")]
    r = rule(sound_of(path), np.random.default_rng(seed))
    return dict(moved=r["moved"], background=say(r["background"], 2), pulses=r["pulses"], double=r["double"], row=r["row"],
                interval=say(r["interval"], 3), gap=say(r["gap"], 3))


def ready(path):
    """There, and not being written this moment."""
    return os.path.exists(path) and time.time() - os.path.getmtime(path) > 30


def workers():
    return int(os.environ.get("PROCS", "2"))


def hear(name, folder, out):
    rows = recordings(name)
    if not rows:
        sys.exit(f"no set {name} in the list")
    for r in rows:
        r["path"] = os.path.join(folder, f"{r['recorder']}.{r['recording']}.flac")
        r["sun"] = say(sun_of(r["recording"]), 2)
    there = [r for r in rows if ready(r["path"])]
    if len(there) < len(rows) and name in GAP_UNSEEN:
        sys.exit(f"{name}: only {len(there)} of {len(rows)} files are there, nothing opened")
    os.makedirs(out, exist_ok=True)
    with ProcessPoolExecutor(workers()) as pool:
        for r, found in zip(there, pool.map(hear_one, [r["path"] for r in there], chunksize=4)):
            r.update(found)
    for r in there:
        if name in GAP_UNSEEN:
            del r["gap"]
    save(os.path.join(out, f"{name}.csv"), [c for c in COLUMNS if c != "gap" or name not in GAP_UNSEEN], there)
    save(os.path.join(out, f"{name}-moved.csv"), ["recorder", "recording", "double", "row", "moved"], there)
    print(f"{name}: {len(there)} of {len(rows)} pieces heard, {len(rows) - len(there)} files missing")
    print(f"{name}: {sum(r['row'] >= ROW for r in there)} pieces with a row")


# ---------------------------------------------------------------- the gate

def upper(k, n):
    """Upper end of the two-sided 95% interval of Clopper and Pearson."""
    return 1.0 if k >= n else float(beta.ppf(0.975, k + 1, n - k))


def needed(n, false):
    """Pieces with a row that make a night of n pieces sounding."""
    k = -(-n // 6)
    while k <= n and binom.sf(k - 1, n, false) >= 0.01:
        k += 1
    return k


def false_shares(gate):
    k = sum(r["has"] for r in gate if r["recorder"] in OTHERS)
    n = sum(r["recorder"] in OTHERS for r in gate)
    away = upper(k, n)
    return {c: max(upper(sum(r["has"] for r in gate if r["recorder"] == c),
                         sum(r["recorder"] == c for r in gate)), away) for c in SUMMERS}


LEVELS = (12, 15, 18, 21, 24)     # CHOICE: dB over the background, "12 to 24"
CLICKS = (24, 60)
PLANTED = "VAC2018-506"
PITCH = 1800        # Hz, amendment 1


def beat(at):
    """A knock that falls to 1/e in 0.6 ms to either side. CHOICE: Gaussian. `at` is the time from its middle, s."""
    return np.exp(-(at / 0.0006) ** 2) * np.cos(2 * np.pi * PITCH * at)


def click(at):
    return beat(at) + 10 ** (-1.4 / 20) * beat(at - 0.0043)


def plant(x, clicks, level, rng):
    """One caller into one piece."""
    alone = click((np.arange(4000) - 2000) / RATE)
    top = envelope_of(signal.sosfiltfilt(BAND, alone)).max()       # the level is that of the smoothed envelope
    steps = 1.75 * (1 + 0.04 * rng.standard_normal(clicks - 1))    # the scatter is in the steps
    at = np.r_[0, np.cumsum(steps)]
    at += rng.uniform(0.1, len(x) / RATE - 0.1 - at[-1])
    each, _ = background_of(envelope_of(signal.sosfiltfilt(BAND, x)))
    size = 10 ** ((level + 2 * rng.standard_normal(clicks)) / 20) / top
    y = x.copy()
    for t, a in zip(at, size):
        near = np.arange(int(t * RATE) - 80, int(t * RATE) + 120)
        near = near[(near >= 0) & (near < len(x))]
        y[near] += a * each[int(t * RATE)] * click(near / RATE - t)
    return y


def plant_one(job):
    path, recording = job
    x, found = sound_of(path), []
    for clicks in CLICKS:
        for level in LEVELS:
            rng = np.random.default_rng([int(recording[:8]), int(recording[9:15]), clicks, level])
            row = rule(plant(x, clicks, level, rng))["row"]
            found.append(dict(recorder=PLANTED, recording=recording, clicks=clicks, level=level, row=row))
    return found


def share_found(planted, clicks, level):
    cell = [int(r["row"]) >= ROW for r in planted if (int(r["clicks"]), int(r["level"])) == (clicks, level)]
    return (sum(cell), len(cell))


def gate_verdicts(gate, planted):
    """Why a recorder gets no verdict, or None."""
    false, why = false_shares(gate), {}
    for c in SUMMERS:
        why[c] = None
        if needed(24, false[c]) > 8:
            why[c] = f"a night of 24 pieces would need {needed(24, false[c])} with a row"
    if planted is None:
        why[PLANTED] = why[PLANTED] or "no table of planted callers"
    else:
        k, n = share_found(planted, 60, 18)
        if k < 0.8 * n or not n:
            why[PLANTED] = f"only {k} of {n} planted callers with 60 clicks at 18 dB were found"
    return false, why


def gate(out, folder):
    rows = on_the_floor(table(os.path.join(out, "gate.csv")))
    jobs = [(os.path.join(folder, f"{r['recorder']}.{r['recording']}.flac"), r["recording"])
            for r in rows if r["recorder"] == PLANTED and not r["has"]]
    with ProcessPoolExecutor(workers()) as pool:
        planted = [r for part in pool.map(plant_one, jobs) for r in part]
    save(os.path.join(out, "planted.csv"), ["recorder", "recording", "clicks", "level", "row"], planted)
    text = gate_text(rows, planted)
    with open(os.path.join(out, "gate.txt"), "w") as f:
        f.write(text)
    print(text, end="")


def gate_text(rows, planted):
    listed = defaultdict(int)
    for r in on_the_floor(recordings("gate")):
        listed[r["recorder"]] += 1
    say_ = ["Pieces with a row in the gate"]
    for c in SUMMERS + OTHERS + ("the four other places",):
        some = [r for r in rows if r["recorder"] == c or (c not in listed and r["recorder"] in OTHERS)]
        k, n = sum(r["has"] for r in some), len(some)
        full = listed.get(c, sum(listed[o] for o in OTHERS))
        say_.append(f"  {c:22s} {k:3d} of {n:3d} (list: {full}), upper end {100 * upper(k, n):.2f}%")
        say_ += [f"      {r['recorder']} {r['recording']} row {r['row']} of {r['double']} double" for r in some
                 if r["has"] and c in listed]
    false, why = gate_verdicts(rows, planted)
    say_.append("False share, and pieces with a row that make a night sounding")
    for c in SUMMERS:
        need = ", ".join(f"{needed(n, false[c])} of {n}" for n in (15, 20, 24, 25, 28))
        say_.append(f"  {c}  {100 * false[c]:.2f}%  {need}")
    say_.append(f"Planted callers found, {PLANTED}")
    for clicks in CLICKS:
        cells = [share_found(planted, clicks, level) for level in LEVELS]
        say_.append(f"  {clicks} clicks: " + ", ".join(f"{level} dB {k}/{n}" + (f" ({100 * k / n:.0f}%)" if n else "")
                                                       for level, (k, n) in zip(LEVELS, cells)))
    say_.append("In how many of the nights of the list a night counts, if a row stands in a share of the pieces")
    for c in SUMMERS:
        sizes = Counter(night_of(r["recording"]) for r in on_the_floor(recordings("night")) if r["recorder"] == c).values()
        if not sizes:
            continue
        say_.append(f"  {c}  nights of {min(sizes)} to {max(sizes)} pieces, " + ", ".join(
            f"{100 * p:.0f}%: {100 * np.mean([binom.sf(needed(n, false[c]) - 1, n, p) for n in sizes]):.0f}%" for p in (.1, .2, .3, .4)))
    say_.append("Verdict of the gate")
    for c in SUMMERS:
        middle = np.median([r["background"] for r in rows if r["recorder"] == c])
        say_.append(f"  {c}  " + ("NO VERDICT: " + why[c] if why[c] else "passes") +
                    f"; middle background {middle:.1f} dB, usable up to {middle + 10:.1f} dB" +
                    ("; no summer nights on the sea floor (amendment 2)" if c in LIFTED else ""))
    return "\n".join(say_) + "\n"


# ---------------------------------------------------------------- the reading

def judge(night, day, false, limit):
    """The verdict on one recorder. CHOICE: only usable pieces count, by night and by day."""
    nights = defaultdict(list)
    for r in night:
        nights[night_of(r["recording"])].append(r)
    book = {}
    for d in sorted(nights):
        good = [r for r in nights[d] if r["background"] <= limit]
        k = sum(r["has"] for r in good)
        book[d] = dict(pieces=len(nights[d]), usable=len(good), rows=k, need=needed(len(good), false) if good else 0,
                       counted=len(good) >= 15)
        book[d]["sounds"] = book[d]["counted"] and k >= book[d]["need"]
    counted = [b for b in book.values() if b["counted"]]
    sounding = sum(b["sounds"] for b in counted)
    pieces, rows = sum(b["usable"] for b in counted), sum(b["rows"] for b in counted)
    by_day = [r for r in day if r["background"] <= limit]
    day_rows = sum(r["has"] for r in by_day)
    if len(counted) < 15:
        verdict = "no verdict"
    elif 10 * sounding >= 9 * len(counted) and by_day and 5 * day_rows * pieces <= rows * len(by_day):
        verdict = "yes"
    elif 2 * sounding < len(counted):
        verdict = "no"
    else:
        verdict = "between"
    return dict(verdict=verdict, book=book, nights=len(counted), sounding=sounding, rows=rows, pieces=pieces,
                day_rows=day_rows, day_pieces=len(by_day))


def moved_of(out, name):
    path = os.path.join(out, f"{name}-moved.csv")
    if not os.path.exists(path):
        return {}
    with open(path, newline="") as f:
        return {(r["recorder"], r["recording"]): int(r["moved"]) for r in csv.DictReader(f)}


def percent(k, n):
    return f"{k} of {n}" + (f" ({100 * k / n:.0f}%)" if n else "")


def middle_of(values):
    values = [v for v in values if v is not None]
    return "none" if not values else f"{np.median(values):.2f} ({np.percentile(values, 10):.2f} to {np.percentile(values, 90):.2f})"


def score(out):
    everything = {n: table(os.path.join(out, f"{n}.csv")) for n in ("gate", "night", "day", "june")}
    gate_, night, day, june = (on_the_floor(everything[n]) for n in ("gate", "night", "day", "june"))
    path = os.path.join(out, "planted.csv")
    planted = list(csv.DictReader(open(path, newline=""))) if os.path.exists(path) else None
    false, why = gate_verdicts(gate_, planted)
    limits = {c: np.median([r["background"] for r in gate_ if r["recorder"] == c]) + 10 for c in SUMMERS}
    c, limit = VERDICT, limits[VERDICT]
    night, day = ([r for r in t if r["recorder"] == c] for t in (night, day))
    j = judge(night, day, false[c], limit)
    verdict = j["verdict"] if why[c] is None else "no verdict"
    lines = [f"{c}: {verdict.upper()}" + (f" (gate: {why[c]}). The nights alone: {j['verdict'].upper()}" if why[c] else "")]
    if verdict == "no":
        lines.append("  by amendment 1 this 'no' stands only if real clicks planted at 18 dB are found in 80%: not counted here")
    counted = [b for b in j["book"].values() if b["counted"]]
    lines += [f"  false share {100 * false[c]:.2f}%, usable up to {limit:.1f} dB",
              f"  sounds on {percent(j['sounding'], j['nights'])} usable nights, of {len(j['book'])} nights",
              f"  pieces with a row: by night {percent(j['rows'], j['pieces'])}, by day {percent(j['day_rows'], j['day_pieces'])}",
              "VAC2019-510: NO VERDICT (amendment 2: lifted from the sea floor on 30 June 2020)",
              "", f"Beside it, without a verdict: {c}"]
    months = defaultdict(list)
    for d, b in j["book"].items():
        months[(d.year, d.month)].append(b)
    for (y, m), some in sorted(months.items()):
        some = [b for b in some if b["counted"]]
        rows, usable = sum(b["rows"] for b in some), sum(b["usable"] for b in some)
        lines.append(f"  {y}-{m:02d}: {percent(sum(b['sounds'] for b in some), len(some))} usable nights, pieces {percent(rows, usable)}")
    good = [r for r in night if r["background"] <= limit]
    hours = defaultdict(list)
    for r in good + [r for r in day if r["background"] <= limit]:
        hours[int(r["recording"][9:11])].append(r["has"])
    lines.append("  by hour UTC: " + ", ".join(f"{h:02d} {sum(v)}/{len(v)}" for h, v in sorted(hours.items())))
    lines.append(f"  nights with a row in half of the pieces: {sum(2 * b['rows'] >= b['usable'] for b in counted)}, "
                 f"in any: {sum(b['rows'] > 0 for b in counted)}, of {len(counted)}")
    with_row = [r for r in good if r["has"]]
    lines.append(f"  pace of the rows, s: {middle_of([r['interval'] for r in with_row])}  (middle, 10 to 90%)")
    many, moved = [r["double"] for r in with_row], moved_of(out, "night")
    if many:
        lines.append(f"  double pulses in the pieces with a row: middle {np.median(many):.0f}, 10 to 90% {np.percentile(many, 10):.0f} "
                     f"to {np.percentile(many, 90):.0f}, more than 200 in {sum(m > 200 for m in many)} of {len(many)}")
    if many and moved:
        kept = sum(moved[r["recorder"], r["recording"]] >= ROW for r in with_row)
        lines.append(f"  a row stays when every double pulse is moved by up to 2 s: {percent(kept, len(with_row))}")
    lines += ["", "June 2020 at VAC2019-510 in steps of five days, by night"]
    fives = defaultdict(list)
    for r in june:
        if r["background"] <= limits[r["recorder"]]:
            fives[(night_of(r["recording"]).day - 1) // 5].append(r["has"])
    for f, v in sorted(fives.items()):
        lines.append(f"  nights of {5 * f + 1} to {5 * f + 5} June: pieces with a row {percent(sum(v), len(v))}")
    lines += ["", "Control: VAC2019-510 after the lifting, all pieces, quiet or not"]
    for n, rows in everything.items():
        some = [r for r in rows if lifted(r)]
        if some:
            lines.append(f"  {n}: pieces with a row {percent(sum(r['has'] for r in some), len(some))}, longest row "
                         f"{max(r['row'] for r in some)}, most double pulses {max(r['double'] for r in some)}, "
                         f"usable {sum(r['background'] <= limits[r['recorder']] for r in some)}")
            lines += [f"    {r['recording']} row {r['row']} of {r['double']} double pulses" for r in some if r["has"]][:20]
    lines += ["", f"Night by night, {c}: day on which it begins, pieces with a row / usable (all), needed; + sounds, - does not, x not usable"]
    for d, b in j["book"].items():
        lines.append(f"  {d} {b['rows']:2d}/{b['usable']:2d} ({b['pieces']}) {b['need']} "
                     + ("x" if not b["counted"] else "+" if b["sounds"] else "-"))
    lines += ["", "What it means by the plan", "  " + {
        "yes": "The caller keeps the season and the hours of the New Jersey chorus in that summer. More likely the same kind, not proved.",
        "no": "The double click does not sound on most nights of July and August there. It does not keep the season of the New Jersey chorus.",
        "between": "No reading is fixed, but if it is alike by night and by day it is no night chorus, or the rule finds something else.",
        "no verdict": "Nothing."}[verdict]]
    text = "\n".join(lines) + "\n"
    with open(os.path.join(out, "score.txt"), "w") as f:
        f.write(text)
    print(text, end="")
    return {c: verdict, "VAC2019-510": "no verdict"}


def main(a):
    if "--list" in a:
        i = a.index("--list")
        os.environ["RECORDINGS"] = a[i + 1]
        a = a[:i] + a[i + 2:]
    if a[:1] == ["hear"] and len(a) == 4:
        hear(*a[1:])
    elif a[:1] == ["gate"] and len(a) in (2, 3):
        gate(a[1], a[2] if len(a) == 3 else os.environ["SOUND"])
    elif a[:1] == ["score"] and len(a) == 2:
        score(a[1])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
