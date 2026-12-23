"""Usage: python3 -s -E experiments/adeon_codas.py WORK_DIR [--frame | --scan S | --plant | --report S | --power | --test]

Codas with a direction in ADEON's four-channel bottom recordings (SADEON, 16 kHz). Plan: adeon-codas-plan.md.
Changed after review on 22 December 2026, after the held-out score: encounters that also have a development date
are no longer scored ("shared"), and a run needs its quiet time inside the searched part of the file.

--frame picks the hours from the public presence worksheets (SADEONP), splits the weeks and writes hours.csv,
files.csv and adeon-codas-files.csv (names, sizes and MD5 of the files we open). --scan streams the files of one split, checks their MD5 and keeps clicks and short clips, never the audio.
If a file fails, --scan ends with an error and --report refuses the split until every listed file is there. Scan again to fill the gaps.
--plant hides codas in development files of Blake Escarpment and looks for them, --report counts codas, voices and pairs,
--power simulates the timing question, --test runs self-tests on made-up clicks.
Clicks and directions: adeon-onsets/acoustic.py (T-1152). Generic runs of clicks: array_codas.py (T-1090).
Needs numpy, scipy and soundfile.
"""

import argparse
import base64
import csv
import hashlib
import io
import json
import sys
import tempfile
import time
import urllib.parse
import urllib.request
import zipfile
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

import numpy as np
import soundfile as sf

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent / "adeon-onsets")]
import acoustic  # noqa: E402
import array_codas  # noqa: E402
from inventory import API, BUCKET, FIG, IDS, root  # noqa: E402

SHEETS = "468ddafe40ceea8dbdb20c94afcf1bf998b71e360183671fa82860efe82f6e59"
# Deployments whose array geometry passed a published calibration (T-1060, T-1152); those in AUTO also give the hours
# in which only the archive's own detector reported sperm whales, because its stated precision there is 0.63 or more.
USABLE = {("BLE", 3), ("BLE", 4), ("SAV", 3), ("SAV", 4), ("CHB", 3), ("HAT", 3), ("JAX", 4), ("VAC", 3), ("WIL", 4)}
AUTO = {("BLE", 3), ("BLE", 4), ("JAX", 4), ("VAC", 3)}
SEED, DEV = 20261222, 1 / 3  # share of the ISO weeks used for development, all recorders together
FS = acoustic.FS
ARM, RMS, CC = (4.6, 5.9), 0.2, 0.45  # samples, samples, correlation: a plane wave across the four channels
SAME = 8.0  # degrees between clicks of one run
MERGE = 0.025  # s; later clicks this close from one direction are repeats
ECHO = (0.012, 2.5, 0.007)  # s: delays of a copy (two trips to the surface take 2.3 s), and how constant they are
# A coda here is an even run of clicks whose last gap is long. The rule was chosen on the development weeks.
FIRST, EVEN, GROW, LONGEST = (0.08, 0.20), 0.08, (0.93, 1.9), 0.45  # s; share; next gap over last gap; s
END, LEAST, MOST, SWING, SPREAD = 1.2, 6, 12, 8.0, 3.0  # last gap over the first three; clicks; dB; dB (SD)
BEFORE, AFTER = 0.3, 0.45  # s without a click from the same direction
START = 5.0  # s; acoustic.detect reports no click before this
APART = 20.0  # degrees of azimuth between two voices
WINDOWS = (10, 60)  # s between the starts of two codas that count as a pair
HELD, PINNED = ("held", "shared"), "adeon-codas-files.csv"  # parts opened by --scan held; list of files with MD5
MAIN, SKIP = "BLE", {"VAC"}  # the recorder pair that is scored; held-out weeks of VAC stay unopened (plan)
NEXT, TURNS, CASES = 5.0, 4999, (5, 3, 3)  # s; rotations; files with two voices, codas per voice, encounters needed
PLANTS, LEVELS = 60, (15.0, 35.0)  # files; dB of a planted click over the noise


def get(url, tries=5):
    for k in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as f:
                return f.read()
        except OSError:
            if k == tries - 1:
                raise
            time.sleep(2**k)


# ---------------------------------------------------------------- which hours


def positive():
    """{(site, deployment, hour): 'validated', 'next to validated' or 'detector'} from the worksheets."""
    blob = get(FIG)
    if hashlib.sha256(blob).hexdigest() != SHEETS:
        raise SystemExit("the presence worksheets have changed")
    z, out = zipfile.ZipFile(io.BytesIO(blob)), {}
    for name in sorted(z.namelist()):
        key = (Path(name).stem.split("_")[-1], int(c) if (c := Path(name).name[5:6]).isdigit() else 0)
        if not name.endswith(".csv") or key not in USABLE:
            continue
        for r in csv.DictReader(io.StringIO(z.read(name).decode("latin1"))):
            hour = datetime.strptime(r["Time(UTC)"], "%Y-%m-%d %H:%M")
            auto = next(v for k, v in r.items() if k and k.startswith("AutomatedSpermWhale"))
            if r["ValidatedSpermWhale"] == "1":
                out[(*key, hour)] = "validated"
                for side in (-1, 1):
                    out.setdefault((*key, hour + timedelta(hours=side)), "next to validated")
            elif auto not in ("", "0") and key in AUTO:
                if out.get((*key, hour)) != "validated":
                    out[(*key, hour)] = "detector"
    return out


def listing(key):
    """[(start, name, size, MD5)] of every four-channel file of a deployment."""
    prefix, token, out = f"{root(*key)}audio/AMAR{IDS[key[0]][key[1] - 3]}.", "", []
    while token is not None:
        q = {"prefix": prefix, "fields": "items(name,size,md5Hash),nextPageToken", "pageToken": token}
        page = json.loads(get(API + urllib.parse.urlencode(q)))
        for x in page.get("items", []):
            if x["name"].endswith(".flac"):
                start = datetime.strptime(x["name"].split(".")[-2], "%Y%m%dT%H%M%SZ")
                out.append((start, x["name"], int(x["size"]), x["md5Hash"]))
        token = page.get("nextPageToken")
    return sorted(out)


def week(day):
    return "{}-W{:02d}".format(*day.isocalendar()[:2])


def mixed(split):
    """Encounters of one site that have both development and held-out dates. split: {date: part}"""
    met, parts = encounters(split), defaultdict(set)
    for day, part in split.items():
        parts[met[day]].add(part)
    return {e for e, p in parts.items() if {"dev", "held"} <= p}


def unshare(split):
    """Held-out dates of an encounter that also has a development date become "shared". They are not scored."""
    met, bad = encounters(split), mixed(split)
    return {d: "shared" if part == "held" and met[d] in bad else part for d, part in split.items()}


def by_site(hours):
    """{site: {date: part}} from the rows of hours.csv, all marked dates, with or without files."""
    out = defaultdict(dict)
    for r in hours:
        out[r["site"]][r["hour"][:10]] = r["split"]
    return out


def frame(work):
    """The split is drawn over all weeks of the archive, then hours and files follow from the worksheets."""
    hours = positive()
    first, last = min(h for *_, h in hours).date(), max(h for *_, h in hours).date()
    days = [first + timedelta(d) for d in range((last - first).days + 1)]
    weeks = sorted({week(d) for d in days})
    chosen = np.random.default_rng(SEED).permutation(len(weeks))[: round(DEV * len(weeks))]
    dev = {weeks[i] for i in chosen}

    def split(day):
        if week(day) in dev:
            return "dev"
        near = any(week(day + timedelta(s)) in dev for s in (-1, 1))
        return "buffer" if near else "held"

    marked = defaultdict(dict)
    for site, _, hour in hours:
        marked[site][f"{hour:%Y-%m-%d}"] = split(hour.date())
    marked = {site: unshare(v) for site, v in marked.items()}
    files = []
    with (work / "hours.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["site", "dep", "hour", "why", "split", "files"])
        for key in sorted(USABLE):
            have = listing(key)
            starts = np.array([x[0] for x in have], "datetime64[s]")
            for (*k, hour), why in sorted(hours.items(), key=lambda q: q[0]):
                if tuple(k) != key:
                    continue
                lo, hi = np.searchsorted(
                    starts, np.array([hour - timedelta(minutes=1), hour + timedelta(minutes=59)], "datetime64[s]")
                )
                part = marked[key[0]][f"{hour:%Y-%m-%d}"]
                out.writerow([*key, f"{hour:%Y-%m-%dT%H:%M}", why, part, hi - lo])
                files += [[*key, f"{hour:%Y-%m-%dT%H:%M}", part, *x[1:]] for x in have[lo:hi]]
    with (work / "files.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["site", "dep", "hour", "split", "path", "size", "md5"])
        out.writerows(files)
    with (work / PINNED).open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["site", "dep", "split", "file", "size", "md5"])
        opened = [r for r in files if r[3] == "dev" or (r[3] in HELD and r[0] not in SKIP)]
        out.writerows([*r[:2], r[3], Path(r[4]).name, *r[5:]] for r in opened)
    total = defaultdict(lambda: [0, 0])
    for site, dep, _, part, _, size, _ in files:
        for k in ((part, site, dep), (part, "all", "")):
            total[k][0] += 1
            total[k][1] += size
    print(f"weeks {len(weeks)}, development {len(dev)}: {' '.join(sorted(dev))}")
    for k, (n, size) in sorted(total.items(), key=str):
        print(*k, n, "files", round(size / 1e9, 1), "GB")


# ---------------------------------------------------------------- clicks, runs, codas


def clicks(x):
    """Rows of time (s), level (dB over the noise), middle over high band (dB), low over middle (dB), direction."""
    d = acoustic.detect(x)
    d = d[(d[:, 4] > ARM[0]) & (d[:, 4] < ARM[1]) & (d[:, 5] <= RMS) & (d[:, 6] >= CC)]
    u = d[:, 1:4] / d[:, 4:5]
    rows = np.column_stack([d[:, 0] / FS, 20 * np.log10(d[:, 7]), d[:, 8], d[:, 9], u])
    keep, kept = [], []
    for i, r in enumerate(rows):  # later pulses and near reflections of a click come from its direction at once
        kept = [j for j in kept if r[0] - rows[j, 0] < MERGE]
        if not any(angle(r[4:], rows[j, 4:]) <= SAME for j in kept):
            keep.append(i)
            kept.append(i)
    return rows[keep]


def angle(a, b):
    return np.degrees(np.arccos(np.clip(np.sum(np.asarray(a) * b, axis=-1), -1, 1)))


def middle(u):
    m = np.median(u, axis=0)
    return m / np.linalg.norm(m)


def runs(c):
    """array_codas.runs with a direction in space in place of one delay."""
    running, done = [], []
    for i in range(len(c)):
        still = []
        for r in running:
            (still if c[i, 0] - c[r[-1], 0] <= array_codas.GAP else done).append(r)
        running = still
        off = [angle(middle(c[r[-4:], 4:]), c[i, 4:]) for r in running]
        if off and min(off) <= SAME:
            running[int(np.argmin(off))].append(i)
        else:
            running.append([i])
    return done + running


def copy_of(c, r):
    """The delay at which most clicks of a run repeat earlier clicks from elsewhere, or None."""
    t = c[r, 0]
    lo, hi = np.searchsorted(c[:, 0], [t[0] - ECHO[1], t[-1]])
    other = np.setdiff1d(np.arange(lo, hi), r)
    if len(other) < 3:
        return None
    lags = (t[:, None] - c[other, 0][None]).ravel()
    lags = np.sort(lags[(lags >= ECHO[0]) & (lags <= ECHO[1])])
    if not len(lags):
        return None
    count = np.searchsorted(lags, lags + ECHO[2], "right") - np.arange(len(lags))
    k = int(np.argmax(count))
    return float(np.median(lags[k : k + count[k]])) if count[k] >= max(3, 0.75 * len(r)) else None


def table(c):
    """One dict per run of three or more clicks."""
    out = []
    for r in runs(c):
        if len(r) < 3:
            continue
        u, t = middle(c[r, 4:]), c[r, 0]
        lo, hi = np.searchsorted(c[:, 0], [t[0] - 3, t[-1] + 3])
        near = c[lo:hi]
        # kind() compares delays within 0.15 of the run's own, so SAME degrees become 0.15
        flat = np.column_stack([near[:, 0], near[:, 1], angle(near[:, 4:], u) * 0.15 / SAME, np.zeros(len(near))])
        order = np.argsort(flat[:, 2])
        what = array_codas.kind(flat, np.array(r) - lo, (flat[order, 2], flat[order, 0]))
        out.append(
            dict(
                t0=t[0], t1=t[-1], n=len(r), kind=what, u=u, level=np.median(c[r, 1]), ratio=np.median(c[r, 2]),
                rumble=np.median(c[r, 3]), gaps=np.diff(t), echo=copy_of(c, r) if what in ("coda", "three") else None,
                spread=np.median(angle(c[r, 4:], u)),
            )
        )  # fmt: skip
    return sorted(out, key=lambda q: q["t0"])


def quiet(c, r, m):
    """Seconds to the nearest click from direction m before and after the run r (at most 9)."""
    t = c[r, 0]
    lo, hi = np.searchsorted(c[:, 0], [t[0] - 9, t[-1] + 9])
    near = c[lo:hi, 0][angle(c[lo:hi, 4:], m) <= SAME]
    before, after = near[near < t[0] - 1e-6], near[near > t[-1] + 1e-6]
    return (t[0] - before[-1] if len(before) else 9.0), (after[0] - t[-1] if len(after) else 9.0)


def searched(seconds):
    """Start and end (s) of the part of a file in which acoustic.detect can report a click."""
    return START, (round(seconds * FS) - acoustic.LOOK) // acoustic.FRAME * acoustic.FRAME / FS


def codas(c, span):
    """One dict per coda: at least LEAST successive clicks of one direction, evenly spaced and slowing at the end.
    span: the searched part of the file on the clock of c. The quiet time around a coda must lie inside it."""
    t, level, u, found, out, used = c[:, 0], c[:, 1], c[:, 4:], [], [], set()
    for i in range(len(c)):
        js = np.arange(i + 1, np.searchsorted(t, t[i] + LONGEST * MOST))
        run, best = [i], None
        for j in js[u[js] @ u[i] >= np.cos(np.radians(SAME))]:
            g = np.diff(t[run])
            if len(g) < 3:
                lo, hi = FIRST if not len(g) else (g.mean() * (1 - EVEN), g.mean() * (1 + EVEN))
            else:
                lo, hi = g[-1] * GROW[0], min(g[-1] * GROW[1], LONGEST)
            if not lo <= t[j] - t[run[-1]] <= hi or abs(level[j] - level[run[-1]]) > SWING or len(run) == MOST:
                break
            run.append(int(j))
            g = np.diff(t[run])
            if len(run) >= LEAST and g[-1] >= END * g[:3].mean():
                best = list(run)
        if best and FIRST[0] <= np.diff(t[best])[:3].mean() <= FIRST[1]:
            found.append(best)
    for r in sorted(found, key=len, reverse=True):
        m = middle(u[r])
        before, after = quiet(c, r, m)
        if t[r[0]] - BEFORE < span[0] or t[r[-1]] + AFTER > span[1]:
            continue
        if used & set(r) or level[r].std() >= SPREAD or before <= BEFORE or after <= AFTER:
            continue
        used |= set(r)
        lag = copy_of(c, r)
        out.append(dict(t0=t[r[0]], t1=t[r[-1]], n=len(r), gaps=np.diff(t[r]), u=m, level=np.median(level[r]), echo=lag))
    return sorted(out, key=lambda q: q["t0"])


def azimuth(u):
    return np.degrees(np.arctan2(u[1], u[0]))


def backwards(c, seconds):
    """The same clicks in reversed time: same rates, directions and echoes, but codas now start slowly."""
    b = c[::-1].copy()
    b[:, 0] = seconds - b[:, 0]
    return b


def both_ways(c, seconds):
    """Codas of a file and codas of the same clicks in reversed time, each with its quiet time covered."""
    lo, hi = searched(seconds)
    return codas(c, (lo, hi)), codas(backwards(c, seconds), (seconds - hi, seconds - lo))


def pairs(q):
    """(earlier, later) codas of one file whose azimuths differ by APART or more, copies left out."""
    q = [x for x in q if x["echo"] is None]
    off = lambda a, b: abs((azimuth(a["u"]) - azimuth(b["u"]) + 180) % 360 - 180)  # noqa: E731
    return [(a, b) for i, a in enumerate(q) for b in q[i + 1 :] if off(a, b) >= APART]


# ---------------------------------------------------------------- streaming


def audio(r):
    raw = get(BUCKET + urllib.parse.quote(r["path"]))
    if base64.b64encode(hashlib.md5(raw).digest()).decode() != r["md5"]:
        raise ValueError(f"MD5 mismatch for {r['path']}")
    x, fs = sf.read(io.BytesIO(raw), dtype="float32", always_2d=True)
    if fs != FS or x.shape[1] != 4:
        raise ValueError(f"unexpected format in {r['path']}")
    return x


def intact(work, r):
    """Whether the click table of a file is there and was made from the recording in our list."""
    try:
        with np.load(work / "clicks" / (Path(r["path"]).stem + ".npz")) as z:
            return str(z["md5"]) == r["md5"]
    except (OSError, EOFError, KeyError, ValueError, zipfile.BadZipFile):
        return False


def scan_one(job):
    work, r = job
    out = work / "clicks" / (Path(r["path"]).stem + ".npz")
    if intact(work, r):
        return Path(r["path"]).name, None
    x = audio(r)
    c = clicks(x)
    found = codas(c, searched(len(x) / FS))
    for q in found:
        a, b = max(0, int((q["t0"] - 2) * FS)), int((q["t1"] + 2) * FS)
        name = f"{out.stem}_{q['t0']:07.2f}.flac"
        sf.write(work / "clips" / name, x[a:b, 0], FS, subtype="PCM_24")
    part = out.with_suffix(".part.npz")  # a scan cut off while writing leaves no table
    np.savez_compressed(part, c=c.astype("f8"), seconds=len(x) / FS, md5=r["md5"])
    part.replace(out)
    return Path(r["path"]).name, (len(c), len(found))


def rows(work, split):
    """Files of a split, only if they are the files we opened. "held" includes the shared encounters."""
    parts = HELD if split == "held" else (split,)
    with (work / "files.csv").open(newline="") as f:
        out = [r for r in csv.DictReader(f) if r["split"] in parts and (split == "dev" or r["site"] not in SKIP)]
    with Path(__file__).with_name(PINNED).open(newline="") as f:
        ours = {r["file"]: (r["split"], r["size"], r["md5"]) for r in csv.DictReader(f) if r["split"] in parts}
    if ours != {Path(r["path"]).name: (r["split"], r["size"], r["md5"]) for r in out}:
        raise SystemExit(f"files.csv differs from {PINNED}")
    return out


def scanned(work, split):
    """The files of a split, only if every one has its click table: a number from some of them is not the result."""
    jobs = [(work, r) for r in rows(work, split)]
    bad = [Path(r["path"]).name for _, r in jobs if not intact(work, r)]
    if bad:
        raise SystemExit(f"{len(bad)} of {len(jobs)} {split} files are not scanned (first: {bad[0]}); run --scan {split} again")
    return jobs


def scan(work, split, procs):
    for d in ("clicks", "clips"):
        (work / d).mkdir(exist_ok=True)
    jobs = [(work, r) for r in rows(work, split)]
    # a fixed random order, so that a cut-off scan is still a fair sample of the split
    jobs = [jobs[i] for i in np.random.default_rng(SEED).permutation(len(jobs))]
    failed = 0
    with ProcessPoolExecutor(procs) as pool:
        futures = [pool.submit(scan_one, j) for j in jobs]
        for f in futures:
            try:
                print(*f.result(), flush=True)
            except Exception as e:
                failed += 1
                print("FAILED", repr(e)[:200], flush=True)
    print("done", len(jobs), "failed", failed, flush=True)
    scanned(work, split)


# ---------------------------------------------------------------- planted codas

RHYTHMS = (  # ms, codas heard on development days
    (135, 136, 137, 137, 149, 226, 377),
    (132, 132, 132, 129, 132, 149, 199, 275),
    (163, 165, 161, 162, 185, 247, 378),
    (117, 122, 119, 120, 123, 133, 168, 318),
    (142, 148, 148, 153, 169, 224),
)


def wave():
    """A made-up click: 1.2 ms, centred near 4 kHz, with one weaker pulse 2.5 ms later."""
    f = (np.arange(96) - 24) / FS
    one = lambda s: np.sin(2 * np.pi * 4000 * (f - s)) * np.exp(-(((f - s) / 0.00025) ** 2))  # noqa: E731
    return one(0) + 0.3 * one(0.0025)


def add(x, floor, t, u, level):
    """Add the click at t (s) from direction u, level dB over the noise as acoustic.detect measures it."""
    late = -(acoustic.DIFF[:3, [1, 3, 0]] @ u) * 5.26  # samples after channel 1, for channels 2 to 4
    spec, f = np.fft.rfft(wave(), 192), np.fft.rfftfreq(192)
    k = int(t * FS)
    for ch, d in enumerate([0.0, *late]):
        x[k : k + 192, ch] += np.fft.irfft(spec * np.exp(-2j * np.pi * f * d), 192) * floor * 10 ** (level / 20)


def plant_one(job):
    """Every 40 s a coda, and a second one from another direction 0 to 10 s after its start."""
    r, seed = job
    x, rng, true = audio(r), np.random.default_rng([SEED, seed]), []
    h = acoustic.sosfilt(acoustic.butter(3, [1900, 7400], fs=FS, btype="bandpass", output="sos"), x[:, 0])
    span = searched(len(x) / FS)
    before = codas(clicks(x), span)
    for t in np.arange(10, len(x) / FS - 25, 40):
        floor = np.median(np.abs(h[int(t * FS) : int((t + 10) * FS)])) / 0.67449
        turn, lag = rng.uniform(-180, 180), rng.uniform(0, 10)
        for start, az in ((t, turn), (t + lag, turn + rng.uniform(30, 330))):
            el, level = np.radians(rng.uniform(5, 45)), rng.uniform(*LEVELS)
            u = np.array([np.cos(el) * np.cos(np.radians(az)), np.cos(el) * np.sin(np.radians(az)), np.sin(el)])
            gaps = np.array(RHYTHMS[rng.integers(len(RHYTHMS))]) / 1000
            for s in start + np.r_[0, np.cumsum(gaps)]:
                add(x, floor, s, u, level + rng.normal(0, 1))
            true.append((start, len(gaps) + 1, u, level, lag))
    c = clicks(x)
    found = [q for q in codas(c, span) if q["echo"] is None]
    dense = np.histogram(c[:, 0], np.arange(0, len(x) / FS + 10, 10))[0]
    hit = [any(abs(q["t0"] - t) < 0.5 and angle(q["u"], u) < 10 for q in found) for t, _, u, _, _ in true]
    return [(h, lv, lag, dense[int(t // 10)] / 10) for h, (t, _, _, lv, lag) in zip(hit, true)], len(before)


def plant(work, procs):
    jobs = [r for r in rows(work, "dev") if r["site"] == "BLE"]
    some = np.random.default_rng(SEED).permutation(len(jobs))[:PLANTS]
    with ProcessPoolExecutor(procs) as pool:
        got = list(pool.map(plant_one, [(jobs[i], int(i)) for i in some]))
    p = np.array([q for g, _ in got for q in g], float)
    print(f"{len(some)} files, {len(p)} codas planted, {p[:, 0].mean():.3f} found")
    for name, col, edges in (
        ("level dB", 1, (15, 20, 25, 30, 35)),
        ("clicks per s around", 3, (0, 1, 3, 10, 20, 99)),
    ):
        for lo, hi in zip(edges, edges[1:]):
            q = p[(p[:, col] >= lo) & (p[:, col] < hi), 0]
            print(f"  {name} {lo}-{hi}: {q.mean() if len(q) else np.nan:.2f} of {len(q)}")
    both = p.reshape(-1, 2, 4)
    for lo, hi in ((0, 1), (1, 2), (2, 4), (4, 7), (7, 10)):
        q = both[(both[:, 0, 2] >= lo) & (both[:, 0, 2] < hi), :, 0].all(1)
        print(f"  both codas found when {lo}-{hi} s apart: {q.mean():.2f} of {len(q)}")


# ---------------------------------------------------------------- counts


def report_one(job):
    work, r = job
    with np.load(work / "clicks" / (Path(r["path"]).stem + ".npz")) as z:
        c, s = z["c"], float(z["seconds"])
    generic = sum(q["kind"] == "coda" for q in table(c))
    return r, s, len(c), generic, *both_ways(c, s)


def report(work, split, procs, out):
    """Counts per recorder, one line per coda in OUT/adeon-codas-SPLIT.csv, and every pair of two directions."""
    jobs = scanned(work, split)
    with (work / "hours.csv").open(newline="") as f:
        if any(mixed(v) for v in by_site(csv.DictReader(f)).values()):
            raise SystemExit("an encounter has development and held-out dates")
    print(f"{split}: {len(jobs)} files, 0 not scanned")
    with ProcessPoolExecutor(procs) as pool:
        got = list(pool.map(report_one, jobs, chunksize=4))
    print("recorder split files hours clicks generic-runs codas copies reversed-codas pairs<10s pairs<60s reversed-pairs<60s")
    sums, days = defaultdict(lambda: np.zeros(10)), defaultdict(lambda: np.zeros(3))
    with (out / f"adeon-codas-{split}.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["file", "start_s", "clicks", "azimuth", "elevation", "level_db", "echo_s", "gaps_ms", "split"])
        for r, s, n, generic, fwd, rev in got:
            near = [sum(b["t0"] - a["t0"] < k for a, b in pairs(q)) for q, k in zip((fwd, fwd, rev), (*WINDOWS, 60))]
            own = [q for q in fwd if q["echo"] is None]
            back = sum(q["echo"] is None for q in rev)
            row = [1, s / 3600, n, generic, len(own), len(fwd) - len(own), back, *near]
            sums[r["site"], r["dep"], r["split"]] += row
            days[r["site"], r["hour"][:10], r["split"]] += [s / 3600, len(own), back]
            for q in fwd:
                echo = "" if q["echo"] is None else f"{q['echo']:.3f}"
                shown = f"{azimuth(q['u']):.0f}", f"{np.degrees(np.arcsin(q['u'][2])):.0f}", f"{q['level']:.0f}", echo
                gaps = " ".join(f"{1000 * g:.0f}" for g in q["gaps"])
                w.writerow([Path(r["path"]).stem, f"{q['t0']:.2f}", q["n"], *shown, gaps, r["split"]])
            for a, b in pairs(fwd):
                if b["t0"] - a["t0"] < WINDOWS[1]:
                    print("  pair", Path(r["path"]).stem, *(f"{q['t0']:.1f}s n{q['n']} {azimuth(q['u']):.0f}deg" for q in (a, b)))
    for k, v in sorted(sums.items()):
        print(*k, int(v[0]), round(v[1], 1), *v[2:].astype(int))
    for k, v in sorted(days.items()):
        if v[1] or v[2]:
            print("day", *k, f"{v[0]:.1f} h, {int(v[1])} codas, {int(v[2])} reversed")
    main = [(r, fwd, rev) for r, _, _, _, fwd, rev in got if r["site"] == MAIN]
    if split == "held":
        print("\nSCORED: encounters without a development date")
        decide([q for q in main if q[0]["split"] == "held"])
        print("\nFOR COMPARISON: with the shared encounters, the set scored before the review")
    decide(main)


# ---------------------------------------------------------------- the two decisions


def encounters(days):
    """Dates at most two days apart are one encounter, whichever recorder heard it. {date: first date}"""
    out, first, last = {}, None, None
    for day in sorted(days):
        d = datetime.fromisoformat(day)
        first = day if last is None or (d - last).days > 2 else first
        out[day], last = first, d
    return out


def flip(x):
    """One-sided sign-flip p over encounters: codas against codas in reversed time (all signs up to 14 encounters)."""
    x = np.array([v for v in x if v], float)
    if not len(x):
        return 1.0
    if len(x) <= 14:
        signs = 1 - 2 * ((np.arange(2 ** len(x))[:, None] >> np.arange(len(x))) & 1)
        return float((signs @ x >= x.sum()).mean())
    signs = np.random.default_rng(SEED).choice([-1, 1], (9999, len(x)))
    return float((1 + (signs @ x >= x.sum()).sum()) / 10000)


def followed(a, b):
    """Number of A codas after which a B coda starts within NEXT s; the last axis holds the codas."""
    d = b[..., None, :] - a[..., :, None]
    return ((d > 0) & (d <= NEXT)).any(-1).sum(-1)


def voices(q):
    """Start times of the two directions with the most codas, if they are APART and have enough codas each."""
    q, groups = [x for x in q if x["echo"] is None], []
    for x in q:
        near = [g for g in groups if abs((azimuth(g[-1]["u"]) - azimuth(x["u"]) + 180) % 360 - 180) < APART]
        near[0].append(x) if near else groups.append([x])
    groups = [np.array([x["t0"] for x in g]) for g in groups if len(g) >= CASES[1]]
    return sorted(groups, key=len, reverse=True)[:2] if len(groups) > 1 else None


def timing(files):
    """Codas followed by the other voice, both ways round, really and with B rotated once per draw inside each file's bout."""
    rng, real, null = np.random.default_rng(SEED), 0, np.zeros(TURNS)
    for a, b in files:
        lo, hi = min(a[0], b[0]), max(a[-1], b[-1]) + 1
        moved = np.sort(lo + (b[None] - lo + rng.uniform(0, hi - lo, (TURNS, 1))) % (hi - lo), axis=1)
        real += followed(a, b) + followed(b, a)
        null += followed(a[None], moved) + followed(moved, a[None])
    return real, null


def decide(got):
    """got: (file row, codas, codas in reversed time) of the main recorders."""
    met = encounters({r["hour"][:10] for r, _, _ in got})
    count = defaultdict(lambda: [0, 0, 0])
    for r, fwd, rev in got:
        e = count[met[r["hour"][:10]]]
        e[0] += sum(q["echo"] is None for q in fwd)
        e[1] += sum(q["echo"] is None for q in rev)
        e[2] += any(b["t0"] - a["t0"] < WINDOWS[1] for a, b in pairs(fwd))
    print("encounters (first date: codas, reversed, files with a pair)", {k: v for k, v in count.items() if any(v)})
    total = np.array(list(count.values())).sum(0)
    p = flip([a - b for a, b, _ in count.values()])
    print(f"{MAIN}: {len(count)} encounters, codas {total[0]}, reversed {total[1]}, sign-flip p = {p:.4f}")
    top = max(count, key=lambda e: count[e][0])
    rest = [a - b for e, (a, b, _) in count.items() if e != top]
    print(f"largest encounter {top}: {count[top][0]} codas; without it p = {flip(rest):.4f}")
    print(f"files with two directions within {WINDOWS[1]} s: {total[2]} of {len(got)}")
    cases = [(met[r["hour"][:10]], v) for r, fwd, _ in got if (v := voices(fwd))]
    seen = len({e for e, _ in cases})
    print(f"timing: {len(cases)} files on {seen} encounters have two voices with {CASES[1]} codas each")
    if len(cases) < CASES[0] or seen < CASES[2]:
        return print("timing: too few cases, not scored")
    real, null = timing([v for _, v in cases])
    print(f"timing: {real} followed within {NEXT:.0f} s, {null.mean():.1f} by chance, p = {(1 + (null >= real).sum()) / (TURNS + 1):.4f}")


# Codas and reversed codas per development encounter at BLE (adeon-codas-plan.md), zeros included.
DEV_COUNTS = [(18, 0), (1, 0), (0, 1), (19, 2), (29, 3), (1, 0), (2, 0), (1, 0)] + 31 * [(0, 0)]


def power(sims=2000, moves=199):
    """1. Held-out sets drawn from the development encounters, with fewer codas: how often would p be below .05?
    2. Files with two voices of five codas in one 60 s bout; an answering B starts 1 to 5 s after an A."""
    rng = np.random.default_rng(SEED)
    base = np.array(DEV_COUNTS)
    for n in (30, 63):
        shown = []
        for keep in (0, 0.25, 0.5, 0.75, 1):
            hits = 0
            for _ in range(sims):
                x = base[rng.integers(len(base), size=n)]
                noise = rng.poisson(base[:, 1].mean(), (2, n))
                hits += flip(rng.binomial(x[:, 0], keep) + noise[0] - noise[1]) < 0.05
            shown.append(f"{keep:.0%}: {hits / sims:.2f}")
        print(f"presence, {n} encounters, share of the development rate", *shown)
    print("timing, files", *(f"{f:.0%} answered" for f in (0, 0.25, 0.5, 0.75, 1)))
    for k in (1, 2, 3, 5, 8, 12, 20):
        shown = []
        for share in (0, 0.25, 0.5, 0.75, 1):
            hits = 0
            for _ in range(sims // 5):
                a, b = rng.uniform(0, 60, (2, k, 5))
                b = np.where(rng.random((k, 5)) < share, a + rng.uniform(1, 5, (k, 5)), b)
                turned = (b[None] + rng.uniform(10, 50, (moves, k, 1))) % 60
                real, null = followed(a, b).sum(), followed(a[None], turned).sum(1)
                hits += (1 + (null >= real).sum()) / (moves + 1) < 0.05
            shown.append(f"{hits / (sims // 5):.2f}")
        print(k, *shown)


def refusal(step, *args):
    try:
        step(*args)
    except SystemExit as e:
        return str(e.code)
    raise AssertionError(f"{step.__name__} accepted a partial scan")


def broken_download_test():
    """One of two listed recordings is missing at the source, a local folder: neither scan nor report may go on."""
    with tempfile.TemporaryDirectory() as folder:
        work = Path(folder)
        sf.write(work / "there.flac", np.random.default_rng(2).normal(0, 1e-3, (10 * FS, 4)), FS)
        md5 = base64.b64encode(hashlib.md5((work / "there.flac").read_bytes()).digest()).decode()
        listed = [{"path": p, "md5": md5} for p in ("there.flac", "gone.flac")]
        fake = {"BUCKET": work.as_uri() + "/", "rows": lambda *_: listed}
        with mock.patch.dict(globals(), fake), mock.patch.object(time, "sleep"):
            for step in ((scan, work, "dev", 1), (report, work, "dev", 1, work)):
                assert refusal(*step).startswith("1 of 2 dev files are not scanned (first: gone.flac)")
            listed.pop()
            scan(work, "dev", 1)  # with every file there it ends without an error
            listed[0]["md5"] = "another recording"
            assert refusal(report, work, "dev", 1, work).startswith("1 of 1")
            listed[0]["md5"] = md5
            table = work / "clicks" / "there.npz"
            table.write_bytes(table.read_bytes()[:-100])
            assert refusal(report, work, "dev", 1, work).startswith("1 of 1")
        assert not list(work.glob("*.csv"))


def self_test():
    def row(t, u, level=20):
        return [t, level, 20, 0, *u]

    a, b, far = np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
    span = searched(30)
    assert span == (5, 29.75)
    at = lambda t0, u: [row(t, u) for t in t0 + np.r_[0, np.cumsum(RHYTHMS[0])] / 1000]  # noqa: E731
    c = np.array(sorted(at(10, a) + at(14, b) + [row(t, far) for t in np.arange(0, 30, 0.7)]))
    q = codas(c, span)
    assert [(round(x["t0"], 3), x["n"]) for x in q] == [(10, 8), (14, 8)]
    c = np.array(sorted(at(10, a) + at(10.9, b)))  # the same clicks again 0.9 s later are a copy
    assert [x["echo"] is None for x in codas(c, span)] == [True, False] and not pairs(codas(c, span))
    c = np.array(sorted(at(10, a) + [row(t, b) for t in 13 + np.r_[0, np.cumsum(RHYTHMS[3])] / 1000]))
    assert len(pairs(both_ways(c, 30)[0])) == 1 and not both_ways(c, 30)[1]
    length = sum(RHYTHMS[0]) / 1000
    for t0, n in ((5.2, 0), (5.31, 1), (29.75 - length - 0.46, 1), (29.75 - length - 0.4, 0)):  # quiet time covered?
        c = np.array(at(t0, a))
        assert [len(q) for q in both_ways(c, 30)] == [n, 0]
    for t0, n in ((0.5, 0), (0.6, 1), (25 - length - 0.46, 1), (25 - length - 0.4, 0)):  # and in reversed time
        c = backwards(np.array(at(t0, a)), 30)
        assert [len(q) for q in both_ways(c, 30)] == [0, n]
    # 7 June is development, 8 June the one-day buffer; 9 and 11 June belong to the same encounter
    june = {"2020-06-07": "dev", "2020-06-08": "buffer", "2020-06-09": "held", "2020-06-11": "held", "2020-06-15": "held"}
    assert mixed(june) == {"2020-06-07"} and not mixed(unshare(june))
    assert [d for d, p in unshare(june).items() if p == "shared"] == ["2020-06-09", "2020-06-11"]
    with Path(__file__).with_name("adeon-codas-hours.csv").open(newline="") as f:
        sites = by_site(csv.DictReader(f))
    assert len(sites) == 7 and not any(mixed(v) for v in sites.values())  # the published split
    assert flip([3, 2, 1]) == 1 / 8 and flip([0, 0]) == 1
    assert encounters({"2019-01-01", "2019-01-03", "2019-01-06"})["2019-01-03"] == "2019-01-01"
    both = np.array(sorted(x for k in range(3) for x in at(10 + 9 * k, a) + at(13 + 9 * k, b)))
    assert [len(v) for v in voices([{**q, "echo": None} for q in codas(both, (0, 99))])] == [3, 3]
    assert followed(np.array([1.0, 20]), np.array([4.0, 30])) == 1
    real, null = timing(20 * [(np.array([10.0, 15, 20]), np.array([11.0, 16, 21]))])
    assert real == 100 and (null == 100).all()  # evenly spaced voices: every rotation follows as often
    assert not codas(np.array([row(t, a) for t in np.arange(0, 30, 0.15)]), span)
    x = np.random.default_rng(1).normal(0, 1e-3, (20 * FS, 4)).astype("f4")
    u = np.array([0.6, 0.5, np.sqrt(1 - 0.61)])
    for t in 8 + np.r_[0, np.cumsum(RHYTHMS[1])] / 1000:
        add(x, 7e-4, t, u, 30)
    q = codas(clicks(x), searched(20))
    assert len(q) == 1 and q[0]["n"] == 9 and angle(q[0]["u"], u) < 3
    broken_download_test()
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("work", type=Path)
    ap.add_argument("--frame", action="store_true")
    ap.add_argument("--scan", choices=["dev", "held"])
    ap.add_argument("--procs", type=int, default=1)
    ap.add_argument("--plant", action="store_true")
    ap.add_argument("--report", choices=["dev", "held"])
    ap.add_argument("--power", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--out", type=Path, default=Path())
    a = ap.parse_args()
    if a.test:
        self_test()
    if a.power:
        power()
    a.work.mkdir(parents=True, exist_ok=True)
    if a.frame:
        frame(a.work)
    if a.scan:
        scan(a.work, a.scan, a.procs)
    if a.plant:
        plant(a.work, a.procs)
    if a.report:
        report(a.work, a.report, a.procs, a.out)


if __name__ == "__main__":
    main()
