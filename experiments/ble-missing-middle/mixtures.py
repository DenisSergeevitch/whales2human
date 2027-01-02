"""T-3326. Build paired known-input trials. python -IB mixtures.py DATA_DIR OUTPUT_DIR [development|test]"""

import base64
import csv
import gzip
import hashlib
import itertools
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import NamedTuple

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audio
import cancel
from predict import TABLES, Test, clicks, delays, verify

START = {"2023": "20230214", "2024": "20240419", "2022": "20220107", "VAC2019-510": "20191022"}
PANELS = {"development": ("2023", "2024"), "test": ("2022", "VAC2019-510")}


def arc(a, b):
    return (a - b + 1800) % 3600 - 1800


def select_files(dev):
    """Choose one file pair per eligible 21-day block using only the file and track summaries."""
    first = datetime.strptime(START[dev], "%Y%m%d")
    with (TABLES / "days.csv").open() as f:
        good = {r["day"] for r in csv.DictReader(f) if r["recorder"] == dev and r["kind"] == "sperm"}
    with gzip.open(TABLES / f"recordings/{dev}.csv.gz", "rt") as f:
        keep = {r["recording"] for r in csv.DictReader(f) if r["whales"] == "1" and float(r["fit"] or 0) >= 70}
    blocks = defaultdict(list)
    with gzip.open(TABLES / f"whales/{dev}.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            stamp = r["recording"]
            if stamp not in keep or stamp[:8] not in good:
                continue
            if int(r["steady"] or 0) < 60 or not 0.5 <= float(r["uneven"] or 0) < 10:
                continue
            block, day = divmod((datetime.strptime(stamp[:8], "%Y%m%d") - first).days, 21)
            if block >= 0 and day < 14:
                blocks[block].append((stamp, day, round(10 * float(r["bearing"])), float(r["loud"]), int(r["steady"])))
    for k, entries in sorted(blocks.items()):
        valid = [
            (a, b)
            for a, b in itertools.combinations(sorted(entries), 2)
            if b[1] - a[1] >= 3 and abs(arc(a[2], b[2])) >= 300
        ]
        if valid:
            yield k, min(valid, key=lambda p: (-min(v[3] for v in p), -min(v[4] for v in p), p))


class Donor(NamedTuple):
    t: int
    bearing: float
    delay: np.ndarray
    cut: np.ndarray  # 1 s with margins for all placements and background
    response: np.ndarray


def donors(path, rec, bearing, marks, flow, clipping=None):
    """All screening precedes output scoring. Take separate flanks for every accepted centre."""
    samples, sr = sf.read(path, dtype="float32", always_2d=True)
    if sr != 16000 or samples.shape[1] != 4:
        raise ValueError("unexpected sampling")
    all_times = np.array(sorted(marks))
    track = [t for t in sorted(marks) if marks[t]["whale"] >= 0 and not marks[t]["echo"]]
    pool = []
    flow.append(len(track))
    for lft, t, rgt in zip(track, track[1:], track[2:], strict=False):
        if not 16000 <= t <= len(samples) - 16000:
            continue
        a, b = t - lft, rgt - t
        if not (5600 <= min(a, b) and max(a, b) <= 32000 and 5 * abs(b - a) < a):
            continue
        angles = [round(marks[j]["bearing"] * 10) for j in (lft, t, rgt)]
        step = arc(angles[2], angles[0])
        if max(abs(arc(v, bearing)) for v in angles) > 60 or abs(step) > 60:
            continue
        if (np.abs(all_times - t) <= 768).sum() != 1 or np.any(np.abs(all_times - (t - 1920)) <= 768):
            continue
        # A flank can approach a file edge even with the one-second centre guard.
        if lft < 128 or rgt + 128 > len(samples):
            continue
        if any(np.abs(samples[j - 128 : j + 128]).max() >= 0.999 for j in (lft, t, rgt, t - 1920)):
            continue
        key = hashlib.sha256(f"{path.name}:{t}".encode("ascii")).digest()
        pool.append((key, t, angles[0] + step / 2, lft, rgt))
    flow.append(len(pool))
    chosen = []
    for _, t, direction, lft, rgt in sorted(pool):
        if any(abs(x.t - t) < 96000 for x in chosen):
            continue
        rms = np.sqrt(np.mean(np.diff(samples[t - 32 : t + 32].astype(float), axis=0) ** 2))
        if not rms > 0:
            raise ValueError("degenerate click")
        cut = samples[t - 11200 : t + 9600].astype(float) / rms
        if clipping is not None:
            zones = [
                (t - 10176, t + 8256),
                (t - 232, t + 184),
                (t - 2104, t - 1736),
                (lft - 128, lft + 128),
                (rgt - 128, rgt + 128),
            ]
            clipping.append([np.count_nonzero(abs(samples[lo:hi]) >= 0.999) for lo, hi in zones])
        lag = delays(rec, marks[lft], marks[rgt])
        pattern = cancel.response(lag, [samples[j - 64 : j + 64] for j in (lft, rgt)])
        chosen.append(Donor(t, direction, lag, cut, pattern))
        if len(chosen) == 8:
            break
    flow.append(len(chosen))
    return chosen


def conditions(x, y, ta, tb, db):
    def source(donor, pos, noise=0):
        i = 11200 - pos - noise
        return donor.cut[i : i + 16000]

    scale = 10 ** (db / 20)
    a, na = source(x, ta), source(x, ta, 1920)
    b, nb = scale * source(y, tb), scale * source(y, tb, 1920)
    copy = a.copy()
    copy[48:] += 0.5 * a[:-48]
    return a + b, a + nb, na + b, na + nb, copy + nb


def peaks(mixture, calibration, detector, expected, single):
    picked = audio.pick_at_both_widths(mixture.astype("f4"), detector, calibration)
    flags = []
    for width in (8, 2):
        t, angle = picked[width]
        found = all(np.any((abs(t - s) <= 32) & (abs(arc(angle, u)) <= 60)) for s, u in expected)
        flags.append(str(int(found)))
    if single is not None:
        for width in (8, 2):
            t = picked[width][0]
            flags.append(str(int(np.sum((t >= single - 32) & (t <= single + 384)) >= 2)))
    return "".join(flags)


def trials(x, y, rank, calibration, detector, other):
    normal, reverse = Test(x.delay, y.delay), Test(x.delay, -y.delay)
    for ms, db in itertools.product((*range(8), 32), (-6, 0, 6)):
        half = ms * 8 * (1 if rank % 2 else -1)
        ta, tb = 8000 - half, 8000 + half
        expected = ((ta, x.bearing), (tb, y.bearing))
        mixes = conditions(x, y, ta, tb, db)
        values = []
        for mix, single in zip(mixes, (None, ta, tb, None, None), strict=True):
            values.append(peaks(mix, calibration, detector, expected, single))
        result = ["-"] * 6
        pattern = ["-"] * 7
        tests = "-"
        if ms < 8:
            result = [normal.decide(mix[7872:8128]) for mix in mixes]
            result.append(reverse.decide(mixes[0][7872:8128]))
            tests = normal.tests(mixes[0][7872:8128])
            a, b = x.response, y.response
            waves = [cancel.spectra(mix[7936:8064]) for mix in mixes]
            pattern = [cancel.decide(w, a, b) for w in waves]
            pattern.append(cancel.decide(waves[0], a, b.conj()))
            pattern.append("-" if other is None else cancel.decide(waves[0], a, other.response))
        yield (ms, db, *result, *values, tests, *pattern)


def inputs(folder, recorders, panel="development"):
    with (HERE / ("donors.csv" if panel == "development" else "test-files.csv")).open() as f:
        manifest = list(csv.DictReader(f))
    jobs = []
    for dev in PANELS[panel]:
        for k, pair in select_files(dev):
            for stamp, _, bearing, *_ in pair:
                name = recorders[dev]["amar"] + "." + stamp + (".wav" if dev == "2022" else ".flac")
                jobs.append((dev, str(k), name, bearing))
    if [job[:3] for job in jobs] != [(r["deployment"], r["block"], r["file"]) for r in manifest]:
        raise ValueError("file selection differs")
    for r in manifest:
        p = folder / r["file"]
        with p.open("rb") as f:
            digest = base64.b64encode(hashlib.file_digest(f, "md5").digest()).decode()
        if digest != r["md5"] or p.stat().st_size != int(r["bytes"]):
            raise ValueError(f"input changed: {p}")
    return jobs


def decoy(blocks, block, x, y):
    keys = list(blocks)
    i = keys.index(block)
    for key in keys[i + 1 :] + keys[:i]:
        for z in blocks[key][1]:
            if min(abs(arc(z.bearing, d.bearing)) for d in (x, y)) >= 200:
                return key, z
    return "-", None


def deployments(folder, panel, clipping=None):
    recorders = verify(folder, panel)
    jobs = inputs(folder, recorders, panel)
    for dev, group in itertools.groupby(jobs, key=lambda j: j[0]):
        files = list(group)
        records = clicks(folder, dev, [j[2].split(".")[1] for j in files])
        rec = recorders[dev]
        blocks, selection = {}, []
        for block, pair in itertools.groupby(files, key=lambda j: j[1]):
            selected = []
            for _, _, name, bearing in pair:
                flow = [dev, block, name]
                selected.append(donors(folder / name, rec, bearing, records[name.split(".")[1]], flow, clipping))
                selection.append(flow)
            blocks[block] = selected
        yield dev, rec, blocks, selection


def run(folder, dest, panel="development"):
    sys.path.insert(0, str(HERE.parent / "adeon"))
    import lander

    dest.mkdir(parents=True, exist_ok=True)
    with (dest / "selection.csv").open("w", newline="") as log, (dest / "mix.csv").open("w", newline="") as out:
        track = csv.writer(log, lineterminator="\n")
        write = csv.writer(out, lineterminator="\n")
        track.writerow(["year", "block", "file", "marks", "eligible", "taken"])
        write.writerow(
            [
                "year",
                "block",
                "rank",
                "a",
                "b",
                "ms",
                "db",
                "dual",
                "Aonly",
                "Bonly",
                "noise",
                "copy",
                "reverse",
                "peaks",
                "A",
                "B",
                "N",
                "C",
                "tests",
                "both",
                "onlyA",
                "onlyB",
                "background",
                "delayed",
                "conjugate",
                "decoy",
                "otherblock",
                "othercentre",
            ]
        )
        for dev, rec, blocks, selection in deployments(folder, panel):
            track.writerows(selection)
            cal = audio.geometry(rec, lander)
            for block, selected in blocks.items():
                print(dev, block, *map(len, selected), flush=True)
                for rank, (x, y) in enumerate(zip(*selected, strict=False), 1):
                    if abs(arc(x.bearing, y.bearing)) < 200:
                        continue
                    key, other = decoy(blocks, block, x, y)
                    for trial in trials(x, y, rank, cal, lander, other):
                        write.writerow((dev, block, rank, x.t, y.t, *trial, key, other.t if other else "-"))
                out.flush()
                log.flush()


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), *sys.argv[3:])
