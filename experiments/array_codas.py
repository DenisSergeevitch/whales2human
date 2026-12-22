"""Usage: python3 -I experiments/array_codas.py DATA_DIR [--fetch | --calibrate | --test] [--only STEM ...] [--procs N]

Codas in NOAA's towed-array recording of 18 and 19 July 2017 off Hawaii (S08), each with the direction it came from.
The instrument of far-groups-plan.md. DATA_DIR/S08C holds one six-hydrophone FLAC at 50 kHz per recorded minute.

--fetch downloads the minutes listed in far-groups.sha256, checks them and writes the 50 kHz files (80 GB passes through,
7 GB stays), --calibrate prints the wiring, --test runs the self-tests, and no flag writes far-groups-codas.csv to --out.
Needs numpy, scipy and the flac command.
"""

import argparse
import csv
import functools
import hashlib
import multiprocessing
import subprocess
import urllib.request
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, find_peaks, resample_poly, sosfiltfilt

BUCKET = "https://storage.googleapis.com/noaa-pifsc-bioacoustic/"
FS, MINUTE = 50000, 60  # Hz after decimation, s per file
BAND, LEVEL = (2500, 15000), 6.0  # Hz; click energy over the local noise median
HALF = 40  # samples; half of the 1.6 ms waveform that is matched between hydrophones
R_FRONT, R_REAR, AGREE = 0.6, 0.5, 1.0  # correlations, and ms between the measured and the predicted rear delay
MERGE, SAME = 0.025, 0.12  # s and ms: repeats of one click; clicks of one run
GAP, FAST, SLOW, ALONE = 0.45, 0.06, 0.33, 1.5  # s, s, s, times the largest gap
SHORT, LONG, STEADY = (12, 2.5), (25, 4.0), (0.75, 1 / 0.75, 0.7)  # clicks and s; a coda beyond SHORT needs steady gaps
HIGH = 0.3  # share of energy above 12 kHz that marks another species
STRAY = (0.5, 10.0)  # ms around a run's direction, and s before it, where clicks outside codas and bursts are counted
MARGIN = 1.5  # s of the neighbouring files read with each file

DAY, MIDNIGHT = "19 July", datetime(2017, 7, 19)
# Per recording: two neighbouring hydrophones, one of the other array (all counted from 0), and the ratio of the long
# delay to the delay across the pair, measured on loud clicks (--calibrate). The others only serve to compare spectra.
WIRING = {
    DAY: ((3, 4), 2, -37.96),
    "1706-53": ((3, 4), 1, -38.27),
    "1706-121": ((3, 4), 2, -37.60),
    "1706-291": ((0, 1), 4, 45.44),
}


def wiring(stem):
    return WIRING[manifest()[stem][1]]


def when(stem):
    return datetime.strptime("".join(stem.split("_")[1:3]), "%Y%m%d%H%M%S")


# ---------------------------------------------------------------- files


@functools.cache
def manifest():
    """{stem: (SHA-256 of NOAA's file, recording, its name in the bucket)}."""
    rows = [x.split(maxsplit=2) for x in Path(__file__).with_name("far-groups.sha256").read_text().splitlines() if x]
    return {Path(name).stem: (sha, recording, name) for sha, name, recording in rows}


def fetch(job):
    data, stem, sha, name = job
    out = data / "S08C" / f"{stem}.flac"
    if out.exists():
        return
    raw = urllib.request.urlopen(BUCKET + name).read()
    if hashlib.sha256(raw).hexdigest() != sha:
        raise SystemExit(f"SHA-256 mismatch for {name}")
    x = samples(raw).astype(np.float32)
    y = np.stack([resample_poly(c, 1, 10) for c in x])
    y = np.clip(np.rint(y), -32768, 32767).astype("<i2").T
    flags = ["--force-raw-format", "--endian=little", "--sign=signed", "--channels=6", "--bps=16"]
    subprocess.run(
        ["flac", "-s", "-3", *flags, f"--sample-rate={FS}", "-o", str(out), "-"], input=y.tobytes(), check=True
    )


def samples(source):
    """Hydrophones by samples, 16 bit, from FLAC bytes or a path."""
    flags = ["-d", "-c", "-s", "--force-raw-format", "--endian=little", "--sign=signed"]
    given = {"input": source} if isinstance(source, bytes) else {}
    file = ["-"] if given else [str(source)]
    raw = subprocess.run(["flac", *flags, *file], capture_output=True, check=True, **given).stdout
    return np.frombuffer(raw, "<i2").reshape(-1, 6).T


def segments(stems):
    """Runs of files that follow each other without a gap."""
    out = []
    for s in sorted(stems, key=when):
        if out and abs((when(s) - when(out[-1][-1])).total_seconds() - MINUTE) < 2:
            out[-1].append(s)
        else:
            out.append([s])
    return out


def audio(data, stem, before=None, after=None):
    """The minute with MARGIN s of its neighbours (zeros where there is none)."""
    n, parts = int(MARGIN * FS), []
    for s, cut in ((before, np.s_[:, -n:]), (stem, np.s_[:]), (after, np.s_[:, :n])):
        parts.append(np.zeros((6, n), "<i2") if s is None else samples(data / "S08C" / f"{s}.flac")[cut])
    return np.concatenate(parts, 1).astype(np.float32)


# ---------------------------------------------------------------- clicks with a direction


def match(ref, y):
    """Where and how well ref matches y: normalised correlation, with the peak interpolated between samples."""
    total = np.cumsum(np.concatenate([[0.0], y.astype(np.float64) ** 2]))
    r = np.correlate(y, ref, "valid") / np.sqrt((total[len(ref) :] - total[: -len(ref)]) * float(ref @ ref) + 1e-9)
    k = int(r.argmax())
    if 0 < k < len(r) - 1 and (bend := r[k - 1] - 2 * r[k] + r[k + 1]) < 0:
        return k + 0.5 * (r[k - 1] - r[k + 1]) / bend, float(r[k])
    return float(k), float(r[k])


def bandpass(x):
    return sosfiltfilt(butter(4, BAND, "bandpass", fs=FS, output="sos"), x, axis=1).astype(np.float32)


def energy(y, pair):
    """Energy of the pair over 0.5 ms as a multiple of the local noise, that noise, and its level per half second (dB)."""
    e = uniform_filter1d((y[list(pair)] ** 2).mean(0), 25)
    half = FS // 2
    n = len(e) // half
    level = np.maximum(np.median(e[: n * half].reshape(n, half), axis=1), 1e-9)
    noise = np.interp(np.arange(len(e)), (np.arange(n) + 0.5) * half, level)
    return e / noise, noise, 10 * np.log10(level)


def high_share(x, p):
    s = x[max(0, p - 80) : p + 80]
    power = np.abs(np.fft.rfft(s * np.hanning(len(s)))) ** 2
    f = np.fft.rfftfreq(len(s), 1 / FS)
    return power[f > 12000].sum() / max(power[f > 2000].sum(), 1e-9)


def clicks(x, wire):
    """Rows of time (s), level (dB over noise), delay (ms, far minus pair) and share of energy above 12 kHz; and the
    noise level per half second (dB)."""
    (a, b), c, ratio = wire
    y = bandpass(x)
    snr, _, level = energy(y, (a, b))
    peaks, _ = find_peaks(snr, height=LEVEL, distance=int(0.006 * FS))
    pad, agree, out = int(0.034 * FS), int(AGREE * FS / 1000), []
    for p in peaks:
        if p - HALF - pad < 0 or p + HALF + pad >= y.shape[1]:
            continue
        ref = y[a, p - HALF : p + HALF]
        k, r = match(ref, y[b, p - HALF - 38 : p + HALF + 38])
        if r < R_FRONT:
            continue
        guess = round(ratio * (k - 38))
        lo, hi = p - HALF + guess - agree, p + HALF + guess + agree
        if lo < 0 or hi > y.shape[1]:
            continue
        k, r = match(ref, y[c, lo:hi])
        if r >= R_REAR:
            out.append((p / FS, 10 * np.log10(snr[p]), (guess - agree + k) / FS * 1000, high_share(x[a], p)))
    kept = []
    for q in out:  # echoes and later pulses of a click come from the same direction at once
        old = next((k for k in reversed(kept) if q[0] - k[0] < MERGE and abs(q[2] - k[2]) < 0.3), None)
        if old is None:
            kept.append(q)
        elif q[1] > old[1] + 3:
            kept[kept.index(old)] = q
    return np.array(sorted(kept)).reshape(-1, 4), level


# ---------------------------------------------------------------- runs of clicks from one direction


def runs(c):
    """Click indices grouped into runs: one direction, gaps of at most GAP."""
    running, done = [], []
    for i, (t, _, delay, _) in enumerate(c):
        still = []
        for r in running:
            (still if t - c[r[-1], 0] <= GAP else done).append(r)
        running = still
        off = [abs(np.median(c[r[-4:], 2]) - delay) for r in running]
        if off and min(off) <= SAME:
            running[int(np.argmin(off))].append(i)
        else:
            running.append([i])
    return done + running


def steady(gaps):
    """Do most successive gaps stay within a third of each other, as in one whale's long coda?"""
    ratio = gaps[1:] / gaps[:-1]
    return np.mean((ratio > STEADY[0]) & (ratio < STEADY[1])) >= STEADY[2]


def kind(c, r, delays):
    """What a run of three or more clicks is; delays are all clicks sorted by delay, as (delays, times)."""
    t = c[r, 0]
    gaps, middle = np.diff(t), np.median(np.diff(t))
    lo, hi = np.searchsorted(delays[0], np.median(c[r, 2]) + np.array([-0.15, 0.15]))
    near = np.sort(delays[1][lo:hi])
    before, after = near[near < t[0] - 1e-6], near[near > t[-1] + 1e-6]
    alone = min(t[0] - before[-1] if len(before) else np.inf, after[0] - t[-1] if len(after) else np.inf)
    if np.median(c[r, 3]) > HIGH:
        return "other species"
    if middle < FAST:
        return "burst"
    if middle > SLOW:
        return "slow"
    size = (len(r), t[-1] - t[0])
    if any(a > b for a, b in zip(size, SHORT)) and (any(a > b for a, b in zip(size, LONG)) or not steady(gaps)):
        return "long"
    if alone < ALONE * gaps.max():
        return "near clicks"
    return "coda" if len(r) > 3 else "three"


def table(c):
    """Rows of start, end, clicks, delay, level, kind, stray clicks and gaps for every run of three or more clicks.

    Stray clicks are those outside codas and bursts from the run's direction, from STRAY[1] s before it until it ends.
    """
    order = np.argsort(c[:, 2])
    delays, found, loose = (c[order, 2], c[order, 0]), [], np.ones(len(c), bool)
    for r in runs(c):
        if len(r) > 2:
            what = kind(c, r, delays)
            found.append((r, what))
            loose[r] = what not in ("coda", "three", "burst")
    loose, out = c[loose], []
    for r, what in found:
        t, delay = c[r, 0], np.median(c[r, 2])
        near = loose[np.searchsorted(loose[:, 0], t[0] - STRAY[1]) : np.searchsorted(loose[:, 0], t[-1], "right")]
        stray = (np.abs(near[:, 2] - delay) <= STRAY[0]).sum() - (0 if what in ("coda", "three", "burst") else len(r))
        out.append((t[0], t[-1], len(r), delay, np.median(c[r, 1]), what, stray, np.diff(t)))
    return sorted(out, key=lambda q: q[:2])


# ---------------------------------------------------------------- whole recordings


def neighbours(stems):
    return [
        (s, x[i - 1] if i else None, x[i + 1] if i + 1 < len(x) else None)
        for x in segments(stems)
        for i, s in enumerate(x)
    ]


def one_minute(job):
    """The clicks and noise of one minute, kept in DATA_DIR/S08C-clicks under a name that depends on every setting."""
    data, stem, before, after = job
    settings = (wiring(stem), BAND, LEVEL, HALF, R_FRONT, R_REAR, AGREE, MERGE, MARGIN, before, after)
    kept = data / "S08C-clicks" / f"{stem}-{hashlib.sha256(repr(settings).encode()).hexdigest()[:12]}.npz"
    if kept.exists():
        with np.load(kept) as z:
            return z["c"], z["level"]
    c, level = clicks(audio(data, stem, before, after), wiring(stem))
    c[:, 0] -= MARGIN
    skip = round(2 * MARGIN)
    c, level = c[(c[:, 0] >= 0) & (c[:, 0] < MINUTE)], level[skip : skip + 2 * MINUTE]
    kept.parent.mkdir(exist_ok=True)
    np.savez_compressed(kept, c=c, level=level)
    return c, level


def write_table(data, stems, procs, out):
    """far-groups-codas.csv: every run of the day, timed in seconds from 19 July 2017, 00:00 UTC."""
    stems = [s for s in stems if manifest()[s][1] == DAY]
    with (
        (out / "far-groups-codas.csv").open("w", newline="") as f,
        multiprocessing.get_context("fork").Pool(procs) as pool,
    ):
        rows = csv.writer(f, lineterminator="\n")
        rows.writerow(["start", "end", "clicks", "delay_ms", "level_db", "kind", "stray", "gaps_ms"])
        for part in segments(stems):
            found = pool.map(one_minute, [(data, *x) for x in neighbours(part)], chunksize=2)
            for i, (c, _) in enumerate(found):
                c[:, 0] += (when(part[0]) - MIDNIGHT).total_seconds() + MINUTE * i
            for t0, t1, n, delay, level, what, stray, gaps in table(np.concatenate([c for c, _ in found])):
                shown = (f"{t0:.4f}", f"{t1:.4f}", n, f"{delay:.3f}", f"{level:.1f}", what, stray)
                rows.writerow([*shown, " ".join(f"{1000 * g:.1f}" for g in gaps)])


# ---------------------------------------------------------------- wiring


PAIRS = tuple(
    (pair, far) for pair, rest in (((0, 1), 3), ((1, 2), 3), ((3, 4), 0), ((4, 5), 0)) for far in range(rest, rest + 3)
)


def loud(job):
    """Per pair and far hydrophone: lag across the pair, long delay and both correlations of a minute's loud clicks."""
    data, stem = job
    y = bandpass(audio(data, stem))[:, int(MARGIN * FS) : -int(MARGIN * FS)]
    out = {}
    for (a, b), far in PAIRS:
        e = uniform_filter1d((y[[a, b]] ** 2).mean(0), 25)
        peaks, _ = find_peaks(e, height=40 * np.median(e), distance=1000)
        peaks = peaks[(peaks > 2000) & (peaks < len(e) - 2000)]
        rows = []
        for p in peaks[np.argsort(e[peaks])[::-1][:60]]:
            ref = y[a, p - HALF : p + HALF]
            k, r = match(ref, y[b, p - HALF - 38 : p + HALF + 38])
            if r > 0.9 and abs(k - 38) > 8:
                long, r = match(ref, y[far, p - HALF - 1700 : p + HALF + 1700])
                if r > 0.85:
                    rows.append((k - 38, long - 1700))
        out[(a, b), far] = rows
    return np.sqrt((y**2).mean(1)), out


def calibrate(data, stems, procs):
    """Per recording: noise per hydrophone, and the three combinations that match the most loud clicks."""
    groups = defaultdict(list)
    for s in stems:
        groups[manifest()[s][1]].append(s)
    with multiprocessing.get_context("fork").Pool(procs) as pool:
        for encounter, some in sorted(groups.items()):
            found = pool.map(loud, [(data, s) for s in some], chunksize=1)
            noise = " ".join(f"{v:.0f}" for v in np.median([f[0] for f in found], 0))
            print(f"{encounter}: minutes {len(some)}, median RMS per hydrophone {noise}")
            shown = []
            for key in PAIRS:
                q = np.array([row for f in found for row in f[1][key]]).reshape(-1, 2)
                if len(q) > 9:
                    ratio = np.median(q[:, 1] / q[:, 0])
                    off = np.abs(q[:, 1] - ratio * q[:, 0]) * 1000 / FS
                    shown.append(((off < AGREE).sum(), len(q), key, ratio, np.median(off)))
            for good, n, ((a, b), far), ratio, middle in sorted(shown, reverse=True)[:3]:
                print(
                    f"  pair {a + 1}-{b + 1} with {far + 1}: ratio {ratio:+.2f}, {good} of {n} matched clicks agree "
                    f"within {AGREE:.0f} ms, median difference {middle:.2f} ms"
                )


# ---------------------------------------------------------------- planted codas

RHYTHMS = (  # ms, typical gap patterns measured on development minutes
    (77, 109, 143, 170, 196, 257),
    (240, 253, 230),
    (265, 239, 206, 194, 183, 179),
    (238, 195, 207, 216, 182),
    (143, 170, 196, 257),
    (128, 131, 133),
)


def template(data, stem):
    """The waveform of the loudest well-matched click of a minute, unfiltered, from the first front hydrophone."""
    x = audio(data, stem)
    y = bandpass(x)
    (a, b), _, _ = wiring(stem)
    snr = energy(y, (a, b))[0]
    peaks, _ = find_peaks(snr, height=100, distance=1000)
    for p in peaks[np.argsort(snr[peaks])[::-1]]:
        if (
            300 < p < x.shape[1] - 300
            and match(y[a, p - HALF : p + HALF], y[b, p - HALF - 38 : p + HALF + 38])[1] > 0.95
        ):
            w = x[a, p - 60 : p + 100] * np.hanning(160) ** 0.25
            return w - w.mean()
    return None


def plant(x, wire, wave, rng, times):
    """Add one coda per time at a random direction and level. Returns [(first click, last click, clicks, delay, level)]."""
    (a, b), c, ratio = wire
    y = bandpass(x)
    noise = energy(y, (a, b))[1]
    pad = np.zeros((6, 4000), np.float32)
    pad[:, 2000 : 2000 + len(wave)] = wave
    unit = uniform_filter1d(bandpass(pad)[a] ** 2, 25).max()
    out = []
    for t in times:
        gaps = np.array(RHYTHMS[rng.integers(len(RHYTHMS))]) / 1000
        level, delay = rng.uniform(9, 22), rng.uniform(-0.85, 0.85) * 1000 / 1500 * abs(ratio)
        at = t + np.concatenate([[0], np.cumsum(gaps)])
        for u in at:
            size = np.sqrt(noise[min(int(u * FS), len(noise) - 1)] * 10 ** (level / 10) / unit)
            for ch, ms in ((a, 0.0), (b, delay / ratio), (c, delay)):
                k = round((u + ms / 1000) * FS) - 60
                x[ch, k : k + len(wave)] += size * wave
        out.append((at[0], at[-1], len(at), delay, level))
    return out


def recovered(rows, true):
    """'coda' if found whole, 'part' if the run differs, None if no run of three clicks came back."""
    t0, t1, n, delay, _ = true
    same = [r for r in rows if r[0] < t1 + 0.05 and r[1] > t0 - 0.05 and abs(r[3] - delay) < 0.3]
    if any(r[5] == "coda" and abs(r[0] - t0) < 0.02 and abs(r[1] - t1) < 0.02 and r[2] == n for r in same):
        return "coda"
    return "part" if same else None


# ---------------------------------------------------------------- self-tests


def self_test():
    rng = np.random.default_rng(1)
    wire = ((0, 1), 3, 40.0)
    n = int(12 * FS)
    x = rng.normal(0, 20, (6, n)).astype(np.float32)
    f = np.arange(160) / FS
    wave = (np.sin(2 * np.pi * 6000 * f) * np.exp(-(((f - 0.0012) / 0.0002) ** 2))).astype(np.float32)
    true = plant(x, wire, wave, rng, [2.0, 5.0, 8.0])
    rows = table(clicks(x, wire)[0])
    codas = [r for r in rows if r[5] == "coda"]
    assert sum(recovered(rows, t) == "coda" for t in true if t[4] > 12) == sum(t[4] > 12 for t in true)
    for t in true:
        for r in codas:
            if abs(r[0] - t[0]) < 0.02:
                assert abs(r[3] - t[3]) < 0.05 and r[2] == t[2]
    c = np.array(
        [
            (0.0, 20, 5.0, 0.0),
            (0.2, 20, 5.05, 0.0),
            (0.21, 20, 7.0, 0.0),
            (0.4, 20, 4.95, 0.0),
            (0.6, 20, 5.0, 0.0),
            (3, 20, 5, 0),
        ]
    )
    assert [(r[2], r[5]) for r in table(c)] == [(4, "coda")]
    c[-1, 0] = 0.85  # a later click from the same direction, closer than 1.5 gaps but in the same run
    assert [(r[2], r[5]) for r in table(c)] == [(5, "coda")]
    c[-1, 0] = 0.6 + 0.46  # not in the run, yet too near to call it a coda on its own
    assert [(r[2], r[5]) for r in table(c)] == [(4, "coda")]
    c[:, 3] = 0.6
    assert table(c)[0][5] == "other species"
    s = ["1706_20170719_002946_861", "1706_20170719_003046_862", "1706_20170719_003546_862"]
    assert segments(s) == [s[:2], s[2:]]
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--fetch", action="store_true")
    mode.add_argument("--calibrate", action="store_true")
    mode.add_argument("--test", action="store_true")
    ap.add_argument("--only", nargs="+", metavar="STEM", help="part of the file names, such as 20170719_0029")
    ap.add_argument("--procs", type=int, default=1)
    ap.add_argument("--out", type=Path, default=Path(), help="folder for the table")
    args = ap.parse_args()
    if args.test:
        return self_test()
    listed = manifest()
    stems = [s for s in listed if not args.only or any(o in s for o in args.only)]
    if args.fetch:
        (args.data / "S08C").mkdir(exist_ok=True)
        jobs = [(args.data, s, listed[s][0], listed[s][2]) for s in stems]
        with multiprocessing.get_context("fork").Pool(args.procs) as pool:
            pool.map(fetch, jobs, chunksize=1)
    elif args.calibrate:
        calibrate(args.data, stems, args.procs)
    else:
        write_table(args.data, stems, args.procs, args.out)


if __name__ == "__main__":
    main()
