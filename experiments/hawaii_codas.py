"""Usage: python3 -I experiments/hawaii_codas.py DATA_DIR [--fetch] [--only ENCOUNTER ...] [--procs N] [--out DIR]

An open table of the sperm whale codas in NOAA's 2017 towed-array recordings off Hawaii (S08, HICEAS 2017), described in
hawaii-codas-card.md. The detector is array_codas.py of #1090, unchanged. The columns extend far-groups-codas.csv.

--fetch downloads the encounters' minutes, checks each against its published checksum, and keeps them at 50 kHz in
DATA_DIR/S08C. It also downloads the ship's track (S1090S) to DATA_DIR/samos. Without it, the script writes
hawaii-codas.csv (one row per coda) and hawaii-codas-minutes.csv (one row per recorded minute) to --out.
Needs numpy, scipy and the flac command.
"""

import argparse
import csv
import hashlib
import multiprocessing
import sys
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from scipy.io import netcdf_file

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import array_codas as ac  # noqa: E402
import far_groups as fg  # noqa: E402

SAMOS = "https://tds.coaps.fsu.edu/thredds/fileServer/samos/data/research/"
SHIP = {"1706": "WTEE", "1705": "WTEG"}  # Oscar Elton Sette, Reuben Lasker
STRAY, END, EDGE = 8, 0.4, 10.0  # loose clicks; ms from the largest delay; s to a gap in the recording
DOUBLE = 1.5  # s: a coda with the rhythm of a run that began up to this much earlier is probably its echo
ECHO = (0.025, 0.25, 0.001)  # s: shortest and longest lag of an echo inside a coda, and how steady it must be
CODA = ["encounter", "start", "end", "clicks", "delay_ms", "level_db", "kind", "stray", "gaps_ms"]
CODA += ["delay_sd_ms", "angle_deg", "noise_db", "sharp_db", "near", "likely", "flags", "whales"]
NEAR = (3.0, 1.0)  # s before and after a run, and ms around its direction, where other clicks are counted
SPLIT_123, SPLIT_287 = 93000, 73340  # s: 1 August 01:50, between detections 121 and 123; 18 September, detection 291 begins at 20:22:20
LIKELY = (-2.16, 0.336, -0.804, -0.818)  # constant, sharp_db, log(1 + near), log(1 + 100 delay_sd_ms); see the card
MINUTE = ["encounter", "start", "file", "seconds", "clicks", "clicks_other_species", "directions", "noise_db", "noise_db_max"]
MINUTE += ["speed_ms", "course", "heading", "array_heading", "array_turn"]


def encounters():
    """{encounter: its row, with the wiring in array_codas' form and its files as {name without extension: (hash, name)}}."""
    with (HERE / "hawaii-codas-encounters.csv").open(newline="") as f:
        out = {r["encounter"]: r | {"files": {}} for r in csv.DictReader(f)}
    for r in out.values():
        r["wire"] = (tuple(int(k) for k in r["pair"].split()), int(r["far"]), float(r["ratio"]))
        r["full"], r["ahead"] = float(r["delay_full_ms"]), int(r["ahead"])
    for name in ("far-groups.sha256", "beat-clicks.md5", "hawaii-codas.md5"):
        for line in (HERE / name).read_text().splitlines() if (HERE / name).exists() else ():
            digest, file, group = line.split(maxsplit=2)
            key = {"19 July": "2017-07-19"}.get(group, group)
            if key in out:
                out[key]["files"][Path(file).stem] = (digest, file)
    return out


def whales(name, t):
    """The plan's groups. "many": detections 53, 121, 291, 264 and 266. "few": 58 to 63, 123 and 287. Empty for the others,
    which nobody sorted."""
    few = {"2017-07-16": False, "2017-07-19": True, "2017-07-31": t > SPLIT_123, "2017-09-18": t < SPLIT_287, "2017-10-28": False}
    return "" if name not in few else "few" if few[name] else "many"


def midnight(name):
    return datetime.fromisoformat(name[:10])


def fetch(job):
    data, stem, digest, name = job
    out = data / "S08C" / f"{stem}.flac"
    if out.exists():
        return
    raw = urllib.request.urlopen(ac.BUCKET + name).read()
    if hashlib.new("md5" if len(digest) == 32 else "sha256", raw).hexdigest() != digest:
        raise ValueError(f"checksum mismatch for {name}")  # a SystemExit would kill the pool's worker and hang the pool
    # written at 50 kHz as array_codas.fetch does, which only knows its own list of files
    y = np.stack([ac.resample_poly(c, 1, 10) for c in ac.samples(raw).astype(np.float32)])
    y = np.clip(np.rint(y), -32768, 32767).astype("<i2").T
    flags = ["--force-raw-format", "--endian=little", "--sign=signed", "--channels=6", "--bps=16"]
    command = ["flac", "-s", "-3", *flags, f"--sample-rate={ac.FS}", "-o", str(out), "-"]
    ac.subprocess.run(command, input=y.tobytes(), check=True)


def track_files(e):
    """The ship's daily files that cover an encounter and the half hour before it."""
    w = [ac.when(s) for s in e["files"]]
    day, last, out = (min(w) - timedelta(minutes=30)).date(), (max(w) + timedelta(minutes=15)).date(), []
    while day <= last:
        out.append(f"{SHIP[e['cruise']]}/2017/{SHIP[e['cruise']]}_{day:%Y%m%d}v30001.nc")
        day += timedelta(days=1)
    return out


def ship(data, e, seconds):
    """Speed, course, heading, and heading and turn of the array at times in seconds after the encounter's midnight.

    The array is far_groups.Array: it follows the ship's path through the water. NaN where the ship's track is missing.
    """
    parts = []
    for name in track_files(e):
        path = data / "samos" / Path(name).name
        if path.exists():
            f = netcdf_file(path, "r", mmap=False)
            parts.append(np.column_stack([f.variables[k][:].astype(float) for k in ("time", "PL_SPD", "PL_CRS", "PL_HD")]))
        else:
            print(f"{e['encounter']}: {path.name} is missing, so some headings and turns stay empty", file=sys.stderr)
    if not parts:
        return np.full((5, len(seconds)), np.nan)
    first = min(ac.when(s) for s in e["files"]).replace(second=0)
    q = np.concatenate(parts)
    minute = q[:, 0] - (first - datetime(1980, 1, 1)).total_seconds() / 60  # minutes since the first recorded one
    at = seconds / 60 - (first - midnight(e["encounter"])).total_seconds() / 60
    use = (q[:, 1:] > -99).all(1) & (np.abs(q[:, 1:]) < 1000).all(1) & (minute >= -30) & (minute <= at.max() + 15)
    q, minute = q[use], minute[use]
    fg.CABLE = (float(e["cable_front_m"]), float(e["cable_rear_m"]))
    array = fg.Array((minute, q[:, 1], q[:, 2], q[:, 3]))
    turn = lambda k: np.degrees(np.interp(at, minute + 0.5, np.unwrap(np.radians(q[:, k])))) % 360  # noqa: E731
    out = np.array([np.interp(at, minute + 0.5, q[:, 1]), turn(2), turn(3), array.at(at)[1], array.turning(at)])
    out[:, np.abs(minute[:, None] + 0.5 - at).min(0) > 1] = np.nan
    return out


def echoed(gaps):
    """Does every second click follow the one before it at one steady short lag, as an echo of it would?"""
    lag, rest = gaps[::2], gaps[1::2]
    low, high, same = ECHO
    return bool(
        len(gaps) > 2 and len(gaps) % 2 and np.ptp(lag) < 2 * same and low < np.median(lag) < high
        and np.abs(rest / np.median(lag) - 1).min() > 0.2
    )  # fmt: skip


def copied(a, b, slack=0.002):
    """Is run b a copy of run a (click times in s): at one lag, do four or more clicks and three quarters of the shorter
    run fall on each other within `slack`?"""
    need = max(4, int(np.ceil(0.75 * min(len(a), len(b)))))
    lags = np.sort((b[:, None] - a[None, :]).ravel())
    return len(lags) >= need and bool((lags[need - 1 :] - lags[: len(lags) - need + 1] < slack).any())


def sharpness(job):
    """How far each click of a file (times in s) stands out (dB) from the sound 3 to 15 ms before and 8 to 20 ms after it.
    A click lasts a few ms, the noise pulses of a ship tens of ms. NaN at the very ends of the file."""
    data, wire, stem, times = job
    e = (ac.bandpass(ac.samples(data / "S08C" / f"{stem}.flac").astype(np.float32))[list(wire[0])] ** 2).mean(0)
    top, ms, out = ac.uniform_filter1d(e.astype(float), 25), ac.FS // 1000, []
    for p in (int(t * ac.FS) for t in times):
        if not 22 * ms < p < len(e) - 22 * ms:
            out.append(np.nan)
            continue
        near = np.concatenate([e[p - 15 * ms : p - 3 * ms], e[p + 8 * ms : p + 20 * ms]]).mean()
        out.append(10 * np.log10(top[p - ms : p + ms].max() / near))
    return out


def stretches(data, stems):
    """Files that follow each other without a gap. A file that stops early ends its stretch."""
    out = []
    for part in ac.segments(stems):
        out.append([])
        for k, stem in enumerate(part):
            out[-1].append(stem)
            if length(data / "S08C" / f"{stem}.flac") < ac.MINUTE - 0.1 and k + 1 < len(part):
                out.append([])
    return out


def spread(c, r):
    """Standard deviation (ms) of the delays of a run's clicks."""
    got = []
    for t in r[0] + np.concatenate([[0], np.cumsum(r[7])]):
        near = c[np.searchsorted(c[:, 0], t - 1e-6) : np.searchsorted(c[:, 0], t + 1e-6), 2]
        got.append(near[np.abs(near - r[3]).argmin()])
    return np.std(got, ddof=1)


def directions(delay):
    """How many directions sent at least five clicks: the fullest 0.5 ms is taken out with 1 ms around it, repeatedly."""
    d, n = np.sort(delay), 0
    while len(d):
        inside = np.searchsorted(d, d + 0.5, "right") - np.arange(len(d))
        k = int(inside.argmax())
        if inside[k] < 5:
            break
        n, d = n + 1, d[(d < d[k] - 1) | (d > d[k] + 1.5)]
    return n


def build(data, e, pool):
    """The rows of one encounter for both tables."""
    ac.wiring = lambda stem: e["wire"]
    zero, codas, minutes, every = midnight(e["encounter"]), [], [], []
    for part in stretches(data, e["files"]):
        base = (ac.when(part[0]) - zero).total_seconds()
        found = pool.map(minute, [(data, e["wire"], x) for x in ac.neighbours(part)], chunksize=2)
        for i, (c, level, sound) in enumerate(found):
            c[:, 0] += base + ac.MINUTE * i
            good = c[:, 3] < ac.HIGH
            minutes.append([base + ac.MINUTE * i, part[i], f"{sound:.0f}", good.sum(), (~good).sum(), directions(c[good, 2]), level])
        noise = np.concatenate([level for _, level, _ in found])
        end = base + ac.MINUTE * (len(part) - 1) + found[-1][2]
        c = np.concatenate([c for c, *_ in found])
        c = c[np.argsort(c[:, 0], kind="stable")]
        for r in ac.table(c):
            every.append(r[0] + np.concatenate([[0], np.cumsum(r[7])]))
            if r[5] == "coda":
                near = noise[int((r[0] - base) * 2) : int((r[1] - base) * 2) + 1]
                beside = c[np.searchsorted(c[:, 0], r[0] - NEAR[0]) : np.searchsorted(c[:, 0], r[1] + NEAR[0], "right")]
                own = (beside[:, 0] >= r[0] - 1e-6) & (beside[:, 0] <= r[1] + 1e-6)
                others = int((~own & (np.abs(beside[:, 2] - r[3]) < NEAR[1])).sum())
                codas.append((*r, others, spread(c, r), np.median(near), min(r[0] - base, end - r[1])))
    began, double = np.array([a[0] for a in every]), []
    for r in codas:
        lo, hi = np.searchsorted(began, (r[0] - DOUBLE, r[0]))
        own = r[0] + np.concatenate([[0], np.cumsum(r[7])])
        double.append(any(copied(a, own) for a in every[lo:hi]))
    stems = sorted(e["files"], key=ac.when)
    starts = np.array([(ac.when(s) - zero).total_seconds() for s in stems])
    whose = np.concatenate([np.full(r[2], i) for i, r in enumerate(codas)] or [np.zeros(0, int)])
    times = np.concatenate([r[0] + np.concatenate([[0], np.cumsum(r[7])]) for r in codas] or [np.zeros(0)])
    file = np.searchsorted(starts, times, "right") - 1
    used = np.unique(file)
    found = pool.map(sharpness, [(data, e["wire"], stems[k], times[file == k] - starts[k]) for k in used], chunksize=2)
    value = np.empty(len(times))
    for k, got in zip(used, found, strict=True):
        value[file == k] = got
    sharp = [np.nanmedian(value[whose == i]) for i in range(len(codas))]
    sail = ship(data, e, np.array([m[0] + 30 for m in minutes]))
    turn = ship(data, e, np.array([r[0] for r in codas]))[4] if codas else []
    rows = []
    for i, (t0, t1, n, delay, level, kind, stray, gaps, near, sd, noise, edge) in enumerate(codas):
        full = e["full"]
        flags = {"loose": stray > STRAY, "endfire": abs(delay) > full - END, "turning": turn[i] >= fg.TURN,
                 "edge": edge < EDGE, "echo": echoed(gaps), "double": double[i]}  # fmt: skip
        b0, b1, b2, b3 = LIKELY
        likely = 1 / (1 + np.exp(-(b0 + b1 * sharp[i] + b2 * np.log1p(near) + b3 * np.log1p(100 * sd))))
        angle = np.degrees(np.arccos(np.clip(e["ahead"] * delay / full, -1, 1)))
        rows.append([e["encounter"], f"{t0:.4f}", f"{t1:.4f}", n, f"{delay:.3f}", f"{level:.1f}", kind, stray,
                     " ".join(f"{1000 * g:.1f}" for g in gaps), f"{sd:.3f}", f"{angle:.0f}", f"{noise:.1f}", f"{sharp[i]:.1f}", near, f"{likely:.2f}",
                     " ".join(k for k, v in flags.items() if v), whales(e["encounter"], t0)])  # fmt: skip
    show = lambda v, f: "" if np.isnan(v) else f"{v:{f}}"  # noqa: E731
    table = [
        [e["encounter"], f"{t:.0f}", *some, f"{np.median(level):.1f}", f"{level.max():.1f}"]
        + [show(v, f) for v, f in zip(s, (".2f", ".1f", ".1f", ".1f", ".1f"), strict=True)]
        for (t, *some, level), s in zip(minutes, sail.T, strict=True)
    ]
    return rows, table


def length(path):
    """Seconds of sound in a FLAC file, from its header."""
    with path.open("rb") as f:
        head = f.read(26)
    return (int.from_bytes(head[21:26], "big") & (1 << 36) - 1) / ac.FS


def minute(job):
    """Clicks and noise of a minute, and its seconds of sound. A few files stop early: nothing after that counts."""
    data, wire, x = job
    ac.wiring = lambda stem: wire
    (c, level), sound = ac.one_minute((data, *x)), length(data / "S08C" / f"{x[0]}.flac")
    if sound > ac.MINUTE - 0.1:
        return c, level, float(ac.MINUTE)
    level = level[: max(1, int(sound * 2))]
    return c[c[:, 0] < sound], np.pad(level, (0, 2 * ac.MINUTE - len(level)), mode="edge"), sound


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--only", nargs="+", metavar="ENCOUNTER")
    ap.add_argument("--procs", type=int, default=1)
    ap.add_argument("--out", type=Path, default=HERE)
    args = ap.parse_args()
    chosen = {k: e for k, e in encounters().items() if not args.only or k in args.only}
    codas, minutes = [], []
    with multiprocessing.get_context("fork").Pool(args.procs) as pool:
        if args.fetch:
            for folder in ("S08C", "samos"):
                (args.data / folder).mkdir(parents=True, exist_ok=True)
            jobs = [(args.data, s, *x) for e in chosen.values() for s, x in e["files"].items()]
            pool.map(fetch, jobs, chunksize=1)
            for name in sorted({x for e in chosen.values() for x in track_files(e)}):
                path = args.data / "samos" / Path(name).name
                if not path.exists():
                    path.write_bytes(urllib.request.urlopen(SAMOS + name).read())
            return
        for e in chosen.values():
            a, b = build(args.data, e, pool)
            codas, minutes = codas + a, minutes + b
            print(f"{e['encounter']}: {len(b)} minutes, {sum(r[6] == 'coda' for r in a)} codas, "
                  f"{sum(r[6] == 'coda' and not r[-2] for r in a)} without a flag", flush=True)  # fmt: skip
    for name, head, rows in (("hawaii-codas.csv", CODA, codas), ("hawaii-codas-minutes.csv", MINUTE, minutes)):
        with (args.out / name).open("w", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows([head, *rows])


if __name__ == "__main__":
    main()
