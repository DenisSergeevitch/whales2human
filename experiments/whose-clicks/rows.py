"""Rows of 5 to 14 clicks from one direction, cut out of recordings with and without a sperm whale

  python3 rows.py list PRESENCE.zip FILES.json CLOSED.csv LIST.csv.gz   which recordings
  python3 rows.py cut LIST.csv.gz OUT JOBS                              cuts the rows out, one small file for each recording. Can be started again
  python3 rows.py given ROWS.csv FILES.json[,MORE.json] OUT JOBS        the same for rows whose clicks are known: columns recorder, recording, times

PRESENCE.zip is that of whale-minutes/days.py, FILES.json is made by whale-minutes/listen.py files. CLOSED.csv names recordings that nobody here may open.

One rule finds the rows in every recording: a click at random, and the next 4 to 13 clicks from its direction in the ten seconds after it. In a recording with a sperm whale a row counts only if it comes
from where that whale was. Rows that look like codas are cut as well, by rule 2 of coda-listeners (#3099), and kept apart."""

import bisect
import collections
import contextlib
import csv
import datetime
import gzip
import hashlib
import io
import json
import multiprocessing
import os
import pathlib
import re
import sys
import tempfile
import zipfile

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(k, "1")
HERE = pathlib.Path(__file__).resolve().parent
TABLES = HERE.parent / "whale-minutes"
sys.path.insert(0, str(TABLES))

import days
import listen
import numpy as np
import tables
from listen import lander, length
from numba import njit
from scipy import signal

OPEN = ("JAX", "SAV", "WIL", "CHB")  # here the network learns. At the other places it is only tested
DAYS, MANY, ENOUGH = 80, 6, 240  # days for each recorder and side, recordings a day with a whale at open places, recordings without one for each recorder
ROWS, SILENT = 12, 24  # rows and moments without a click for each recording
CLICKS, SOON, SAME, THERE = (5, 14), 10.0, np.cos(np.radians(8)), np.cos(np.radians(5))  # clicks in a row, s, one direction, where the whale was
BEFORE, AFTER = 32, 224  # samples of a click
EDGE = 110, 400  # samples at both ends of a recording in which the pulse test takes no click
APART, HOUR = datetime.timedelta(days=3), datetime.timedelta(hours=1)
TWO = "20191028T143956Z"  # from here on two recorders lay side by side at Blake Escarpment, only the second one counts
SOS = signal.butter(4, 1500, "high", fs=16000, output="sos")
HEAD = ["side", "like", "whale", "clicks", "begin", "loud", "bearing", "height", "khz", "low", "ms", "peak", "clear"]


def stamp(s):
    return datetime.datetime.strptime(s, "%Y%m%dT%H%M%SZ")


# ---------------------------------------------------------------- which recordings?


def marks(path):
    """place -> hour -> who was marked, by JASCO's programs or listeners. The names of the columns differ a little from sheet to sheet"""
    data, out = pathlib.Path(path).read_bytes(), collections.defaultdict(dict)
    if hashlib.md5(data).hexdigest() != days.MD5:
        sys.exit("not the file of whale-minutes/days.py")
    kinds = {"sperm": "SpermWhale", "pilot": "Pilot(?:Killer)?WhaleWhistle", "dolphin": "Dolphin(?:Click|Whistle)"}
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for name in z.namelist():
            place = name.rsplit("_", 1)[-1][:-4]
            if not name.endswith(".csv") or len(place) != 3:
                continue
            sheet = csv.DictReader(io.TextIOWrapper(z.open(name), encoding="utf-8", errors="replace"))
            columns = {k: [c for c in sheet.fieldnames if re.match(f"(?:Validated|Automated){v}", c)] for k, v in kinds.items()}
            clock = next(c for c in sheet.fieldnames if c.startswith("Time") and "UTC" in c)
            for r in sheet:
                try:
                    t = datetime.datetime.strptime(r[clock], "%Y-%m-%d %H:%M")
                except ValueError:
                    continue
                out[place].setdefault(t, set()).update(k for k, some in columns.items() if any(r[c] == "1" for c in some))
    return out


def free(t, hours, heard, found):
    """No sperm whale within three days: none marked, none followed at this place, and the marks cover these days"""
    a, b = t - APART - HOUR, t + APART + HOUR
    covered = bisect.bisect_right(hours, b) - bisect.bisect_left(hours, a) >= 0.95 * (b - a) / HOUR
    return covered and all(bisect.bisect_left(some, a) == bisect.bisect_right(some, b) for some in (heard, found))


def make_list(presence, files, closed, out):
    import inputs

    known, every = json.loads(pathlib.Path(files).read_text()), collections.defaultdict(set)
    for r, n, *_ in known["take"] + known["leave"]:
        every[r].add(n)
    with open(closed) as f:
        shut = {(r["recorder"], r["recording"]) for r in csv.DictReader(f)}
    with (listen.SOURCE / "inputs.csv").open() as f:
        folders = {r["recorder"]: r["folder"].split("|") for r in csv.DictReader(f)}
    pulses, found = {}, collections.defaultdict(set)
    for recorder in listen.recorders():
        with gzip.open(TABLES / "whales" / f"{recorder}.csv.gz", "rt") as f:
            pulses[recorder] = {w["recording"] for w in csv.DictReader(f) if w["pulses"]}
        found[recorder[:3]] |= {stamp(r) for r in pulses[recorder]}
    who, rng, rows = marks(presence), np.random.default_rng(0), []
    for recorder, about in listen.recorders().items():
        place = recorder[:3]
        if about["samples_per_s"] == "8000" or place not in who:
            continue
        hours, heard = sorted(who[place]), sorted(t for t, w in who[place].items() if "sperm" in w)
        sides = {"sperm": collections.defaultdict(list), "others": collections.defaultdict(list)}
        for n in sorted(every[recorder]):
            r = n.split(".")[1]
            t = stamp(r)
            i = bisect.bisect_right(hours, t) - 1
            if (recorder, r) in shut or (recorder == "BLE2018-384" and r >= TWO) or i < 0 or t - hours[i] >= HOUR:
                continue
            if r in pulses[recorder]:
                sides["sperm"][r[:8]].append(n)
            elif who[place][hours[i]] & {"pilot", "dolphin"} and free(t, hours, heard, sorted(found[place])):
                sides["others"][r[:8]].append(n)
        chosen = []
        for side, some in sides.items():
            taken = rng.permutation(sorted(some))[:DAYS]
            for d in taken:  # without a sperm whale most recordings hold no row at all, so more of them
                many = min(8, -(-ENOUGH // len(taken))) if side == "others" else MANY if place in OPEN else 1
                chosen += [(side, str(n)) for n in rng.permutation(some[d])[:many]]
        there = collections.defaultdict(list)
        for folder in folders[recorder]:
            for n, p in inputs.listing(folder).items():
                there[n].extend(p)
        for side, n in sorted(chosen):
            one = {}  # one file for each folder, FLAC before WAV, as in listen.py
            for f in sorted(there[n], key=lambda f: (not f[0].endswith(".flac"), len(f[0]))):
                one.setdefault(f[0].split("/")[3], f)
            rows += [(side, recorder, n, *f) for f in sorted(one.values())]
        print(recorder, {k: f"{len(v)} days" for k, v in sides.items()}, "taken", dict(collections.Counter(s for s, _ in chosen)), flush=True)
    with gzip.open(out, "wt", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["side", "recorder", "recording", "file", "md5", "bytes"])
        w.writerows(rows)
    print(len({r[1:3] for r in rows}), "recordings,", round(sum(r[-1] for r in rows) / 1e9, 1), "GB")


# ---------------------------------------------------------------- the rows


def clear(y, times):
    """The test for pulses of whale-minutes and coda-listeners on the clicks of one row: spacing in ms, height, and whether it is clear"""
    c = length.cepstra(y, times)
    s, height, ok = length.spacing(np.stack([c[0::2].mean(0), c[1::2].mean(0)]).astype(float))
    return float(s), float(height), float(ok)


def in_a_row(t, u, rng, good):
    """Click numbers of up to ROWS rows. No click stands in two of them"""
    out, used = [], np.zeros(len(t), bool)
    for i in rng.permutation(len(t)):
        if len(out) == ROWS:
            break
        n = rng.integers(CLICKS[0], CLICKS[1] + 1)
        j = np.flatnonzero((t >= t[i]) & (t <= t[i] + SOON) & (u @ u[i] > SAME) & ~used)[:n]
        if not used[i] and len(j) >= CLICKS[0] and good(j):
            used[j] = True
            out.append(j)
    return out


@njit(cache=False)
def groups(t, level, u):
    """Clicks from one direction (4.5 degrees) with half a second of silence before and after them, as in coda-listeners/listeners.py: lists of row numbers"""
    out = []
    same = np.cos(np.radians(4.5))
    for i in range(len(t)):
        j, last, own = i - 1, t[i], [i]
        while j >= 0 and t[i] - t[j] <= 0.5 and not (u[j] @ u[i] > same and level[j] > level[i] - 8):
            j -= 1
        if j >= 0 and t[i] - t[j] <= 0.5:
            continue
        j = i + 1
        while j < len(t) and t[j] - last <= 0.5 and len(own) <= CLICKS[1]:
            if u[j] @ u[i] > same and level[j] > level[i] - 8 and t[j] - last > 0.025:
                own.append(j)
                last = t[j]
            j += 1
        if CLICKS[0] <= len(own) <= CLICKS[1]:
            out.append(own)
    return out


def like_codas(t, level, u, up):
    """Rule 2 of coda-listeners/listeners.py (#3099): an even row of clicks from one direction, 60 to 200 ms apart at first, without its echoes"""
    out, first = [], []
    for own in groups(t, level, np.ascontiguousarray(u)):
        gap = np.diff(t[own])
        if 0.06 < gap[:3].mean() < 0.2 and np.median(np.abs(np.diff(np.log(gap)))) < 0.15 and np.median(level[own]) >= 15 and level[own].std() < 4:
            way = np.median(u[own], 0)
            way = way - (way @ up) * up
            way /= np.linalg.norm(way) + 1e-9
            if not any(0 < t[own[0]] - s < 0.8 and w @ way > np.cos(np.radians(10)) for s, w in first):
                first.append((t[own[0]], way))
                out.append(np.array(own))
    return out


def one(job):
    recorder, name, parts, side, target, given = job
    target = pathlib.Path(target)
    if target.exists():
        return ""
    try:
        recording = name.split(".")[1]
        rng, cal = np.random.default_rng([int(recording[:8]), int(recording[9:15])]), listen.array(recorder, recording)
        x, rate = listen.sound(parts)
        if rate != 16000:
            return f"{recorder} {name} {rate} samples a second"
        c, u, rows = np.zeros((0, 10)), np.zeros((0, 3)), []
        if given is None:
            silent, noise = lander.quiet(x, lander.SOS)
            d = np.zeros((0, 10)) if silent else lander.usable(lander.detect(x, sos=lander.SOS)[0])
            d = d.astype("f4")
            if len(d):
                c, u = lander.directions(d, cal, 0)
            i = np.round(c[:, 0].astype(float) * rate)
            ok = (i > EDGE[0]) & (i < x.shape[1] - EDGE[1])
            c, u = c[ok], u[ok].astype(float)
        t = c[:, 0].astype(float)
        if given is not None:
            rows = [(0, -1, np.array(g)) for g in given]
        elif len(t) >= CLICKS[0]:
            whales = []
            if side == "sperm":
                with gzip.open(TABLES / "whales" / f"{recorder}.csv.gz", "rt") as f:
                    known = [w for w in csv.DictReader(f) if w["recording"] == recording and w["pulses"]]
                followed = tables.alone(listen.whales(d, cal, len(noise)))
                for w in known:
                    when, way, clicks = followed[int(w["whale"])]
                    if len(clicks) != int(w["clicks"]):
                        return f"{recorder} {name} whale {w['whale']}: {len(clicks)} clicks, the table has {w['clicks']}"
                    whales.append((int(w["whale"]), when, way))

            def whose(j):
                """Which whale was in the direction of these clicks at that moment? -1: none"""
                way, at = np.median(u[j], 0), np.median(t[j])
                near = [(float(g[np.argmin(np.abs(s - at))] @ way / np.linalg.norm(way)), w) for w, s, g in whales if s[0] - 30 <= at <= s[-1] + 30]
                return max(near)[1] if near and max(near)[0] > THERE else -1

            good = (lambda j: whose(j) >= 0) if side == "sperm" else (lambda _: True)
            rows = [(0, whose(j), t[j]) for j in in_a_row(t, u, rng, good)]
            like = [j for j in like_codas(t, c[:, 1].astype(float), u, cal["up"]) if good(j)]
            rows += [(1, whose(like[k]), t[like[k]]) for k in sorted(rng.permutation(len(like))[:ROWS])]
        high = np.stack([signal.sosfiltfilt(SOS, h) for h in x]).astype("f4")
        y = np.stack([signal.sosfiltfilt(length.SOS, h) for h in x]).astype("f4") if rows else None
        cut, of, when, table = [], [], [], []
        for like, whale, times in rows:
            k = np.round(times * rate).astype(int)
            times, k = times[(k > EDGE[0]) & (k < x.shape[1] - EDGE[1])], k[(k > EDGE[0]) & (k < x.shape[1] - EDGE[1])]
            if len(k) < CLICKS[0]:
                continue
            about = np.zeros(10)
            az = el = np.nan
            if len(t):
                near = np.searchsorted(t, times - 1e-6)
                way, about = np.median(u[near], 0), np.median(c[near], 0)
                (az,), (el,) = lander.azel((way / np.linalg.norm(way))[None], cal["up"])
            table.append((side == "sperm", like, whale, len(k), times[0], about[1], az, el, about[8], about[9], *clear(y, times)))
            cut += [high[:, i - BEFORE : i + AFTER] for i in k]
            of += [len(table) - 1] * len(k)
            when += list(times)
        quiet = []
        for i in rng.integers(EDGE[0], x.shape[1] - EDGE[1], 400):
            if len(quiet) == SILENT:
                break
            if given is None and (not len(t) or np.abs(t - i / rate).min() > 0.03):
                quiet.append(high[:, i - BEFORE : i + AFTER])
        store = {}
        for key, v in (("x", cut), ("noise", quiet)):
            v = np.stack(v) if v else np.zeros((0, 4, BEFORE + AFTER), "f4")
            top = np.abs(v).max((1, 2), keepdims=True, initial=1e-12)
            store |= {key: np.round(v / top * 32000).astype("i2"), f"{key}_db": (20 * np.log10(top[:, 0, 0])).astype("f4")}
        with tempfile.TemporaryDirectory(dir=target.parent) as own:  # two runs beside each other cannot write into one file
            part = pathlib.Path(own) / target.name
            np.savez_compressed(part, **store, row=np.array(of, "i2"), time=np.array(when, "f8"), rows=np.array(table, "f8").reshape(-1, len(HEAD)))
            with contextlib.suppress(FileExistsError):  # a result that is there stays
                os.link(part, target)
        return ""
    except Exception as e:  # one broken download must not end the others
        return f"{recorder} {name} {e!r}"[:300]


def work(jobs, processes):
    for j in jobs:
        pathlib.Path(j[4]).parent.mkdir(parents=True, exist_ok=True)
    todo = [j for j in jobs if not pathlib.Path(j[4]).exists()]
    print(len(todo), "of", len(jobs), "recordings", flush=True)
    with multiprocessing.Pool(int(processes)) as pool:
        for n, bad in enumerate(pool.imap_unordered(one, todo, chunksize=1), 1):
            if bad or n % 200 == 0:
                print(n, bad, flush=True)
    print("CUT DONE,", sum(not pathlib.Path(j[4]).exists() for j in jobs), "missing", flush=True)


def cut(jobs, out, processes):
    some = collections.defaultdict(list)
    with gzip.open(jobs, "rt") as f:
        for r in csv.DictReader(f):
            some[r["side"], r["recorder"], r["recording"]].append((r["file"], r["md5"], int(r["bytes"])))
    keys = sorted(some)
    order = [keys[i] for i in np.random.default_rng(1).permutation(len(keys))]  # so that a part of them already has all recorders
    work([(r, n, some[s, r, n], s, f"{out}/{s}/{r}/{n}.npz", None) for s, r, n in order], processes)


def given(rows, files, out, processes):
    parts, by = {}, collections.defaultdict(list)
    for name in files.split(","):
        known = json.loads(pathlib.Path(name).read_text())
        parts |= {(r, n.split(".")[1]): (n, p) for r, n, p in (known["take"] if isinstance(known, dict) else known)}
    with gzip.open(rows, "rt") if str(rows).endswith(".gz") else open(rows) as f:
        for r in csv.DictReader(f):
            by[r["recorder"], r["recording"]].append([float(v) for v in r["times"].split()])
    work([(r, parts[r, s][0], parts[r, s][1], "given", f"{out}/given/{r}/{parts[r, s][0]}.npz", g) for (r, s), g in sorted(by.items())], processes)


if __name__ == "__main__":
    steps = {"list": (make_list, 4), "cut": (cut, 3), "given": (given, 4)}
    step, *rest = sys.argv[1:] or [""]
    steps[step][0](*rest) if step in steps and len(rest) == steps[step][1] else sys.exit(__doc__)
