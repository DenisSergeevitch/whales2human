"""T-3326 audio follow-up. Supply the Parquet directory and a directory of original FLACs."""

import csv
import hashlib
import re
import runpy
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
T = HERE.parent / "whale-minutes"


def check(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"input changed: {path}")


def picks(path, detector):
    """Same calibration as whale-minutes/listen.py and tables.py, without tracking."""
    unit, stamp, _ = path.name.split(".")
    with (T / "recorders.csv").open() as f:
        row, = [r for r in csv.DictReader(f) if r["recorder"].endswith("-" + unit[4:]) and
                r["recorder"].startswith("BLE")]
    with (T / "moved.csv").open() as f:
        for r in csv.DictReader(f):
            if r["recorder"] == row["recorder"] and r["from"] <= stamp:
                row.update(r)
    if row["corner"] != "3":
        raise ValueError("unexpected array")
    arms = [float(row[k])/100 for k in ("x_cm", "y_cm", "up_cm")]
    mat = (detector.VERT[[1, 3, 0]] - detector.VERT[2]) / np.array(arms)[:, None]
    tilt, az = np.radians([float(row["lean"]), float(row["toward"])])
    up = np.array([np.sin(tilt)*np.cos(az), np.sin(tilt)*np.sin(az), np.cos(tilt)])
    audio, rate = sf.read(path, dtype="float32", always_2d=True)
    if rate != 16000 or audio.shape[1] != 4:
        raise ValueError("unexpected audio")
    results = {}
    for width in (8, 2):
        data, _ = detector.detect(audio.T, mind=width * 16)
        d = detector.usable(data).astype("f4")
        v = d[:, 2:5].astype(float) @ mat.T
        v /= np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None]
        bearing = (detector.azel(v, up)[0] + 270) % 360 - 180
        results[width] = (np.rint(d[:, 0].astype(float) * rate).astype(int),
                          np.rint(bearing * 10).astype(int))
    return results


def missed(data, offset, event, width, tol=32, shift=0, swap=False):
    """Return bit mask 1/2 for first/second missing, 3 for both."""
    times, angles = data[width]
    mask = 0
    for i, t in enumerate(event):
        pred = t.centre + offset + shift * 16
        b = event[1-i if swap else i].bearing
        lo, hi = np.searchsorted(times, [pred-tol, pred+tol+1])
        if not (abs((angles[lo:hi]-b+1800) % 3600 - 1800) <= 60).any():
            mask |= 1 << i
    return mask


def replay(folder, audio):
    pins = re.findall(r"[a-f0-9]{64}", (HERE / "audio-plan.md").read_text())
    for name, sha in zip([HERE.parent / "adeon/lander.py", T / "recorders.csv", T / "moved.csv"], pins, strict=True):
        check(name, sha)
    sys.path.append(str(HERE.parent / "adeon"))
    import lander

    cases = runpy.run_path(str(HERE / "recount.py"))["checked"](folder)
    by_file = defaultdict(list)
    for i, (row, loc) in enumerate(cases, 1):
        stamp = row[1] if row[4] == "384" else row[3]
        by_file[f"AMAR{row[4]}.{stamp}.flac"].append((i, row, loc))
    manifest = {n: h for h, n in (line.split() for line in (HERE / "audio.sha256").read_text().splitlines())}
    if set(by_file) != set(manifest):
        raise ValueError("target files differ")
    for name, sha in manifest.items():
        check(audio / name, sha)
    rows = []
    for name, group in sorted(by_file.items()):
        data = picks(audio / name, lander)
        for i, row, (offset, close, control) in group:
            agreement = [missed(data, offset, event, 8, tol=192) == int(row[13+j])
                         for j, event in enumerate((close, control))]
            def both(event, **options):
                return tuple(missed(data, offset, event, width, **options) for width in (8, 2))

            wkeys = {(name, track, offset+t.witness) for track, t in zip(row[5].split("/")[::2], close)}
            rows.append((i, row[0], row[4], wkeys, agreement, both(close), both(control),
                         both(close, shift=120), both(close, shift=-120),
                         both(close, swap=True) if int(row[9]) > 64 else None))
    return sorted(rows)


def stats(label, rows, col=5):
    pairs = [r[col] for r in rows if r[col] is not None]
    before = sum(x == 0 for x, _ in pairs)
    after = sum(y == 0 for _, y in pairs)
    wins = sum(x != 0 and y == 0 for x, y in pairs)
    losses = sum(x == 0 and y != 0 for x, y in pairs)
    print(f"{label:16} {len(pairs):3} {before:3} {after:3} {wins:5} {losses:4} {wins-losses:+4}")


def report(rows):
    used, keep = set(), []
    print("Pair   day       R    disjoint  same12  close control +120 -120 swap  (missing masks 8/2 ms)")
    for i, day, dev, keys, same, *outcomes in rows:
        new = not (used & keys)
        if new:
            used.update(keys)
            keep.append(rows[i-1])
        print(f"{i:3}  {day}  {dev}      {int(new)}        {sum(same)}    ",
              "  ".join("-/-" if x is None else f"{x[0]}/{x[1]}" for x in outcomes))
    print("Agreement within 12 ms:", sum(sum(row[4]) for row in rows), "of", 2*len(rows))
    print("Both directions:   n  8ms 2ms  gain loss  net")
    for k, label in enumerate(["close", "control", "+120 ms", "-120 ms", "swapped"], 5):
        stats(label, rows, k)
    stats("disjoint", keep)
    for dev in ["384", "705"]:
        stats("target " + dev, [r for r in rows if r[2] == dev])
    for day in sorted({r[1] for r in rows}):
        stats(day, [r for r in rows if r[1] == day])
        stats("omit " + day, [r for r in rows if r[1] != day])


if __name__ == "__main__":
    report(replay(Path(sys.argv[1]), Path(sys.argv[2])))
