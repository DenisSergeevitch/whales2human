"""Compare the four S06 calibrations on a common set of turn windows."""
import argparse
import csv
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
FILES = {
    "sw14_106b": "88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae",
    "sw14_114b": "f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6",
}
FIELDS = ["fs", "p", "pitch", "roll", "head", "A", "M", "Aw", "Mw"]


def pinned_input(folder, tag):
    path = folder / f"{tag}prh10.mat"
    if sha256(path.read_bytes()).hexdigest() != FILES[tag]:
        raise ValueError(f"{path.name} does not match its S06 v2 pin")
    return path


def pinned_blob(relative):
    return subprocess.check_output(["git", "show", f"{BASE}:{relative}"], cwd=ROOT)


@lru_cache
def stay_rows():
    return tuple(csv.DictReader(pinned_blob("experiments/nose-axis/stays.csv").decode().splitlines()))


def fixed_stays(tag):
    return [(float(row["from_s"]), float(row["to_s"]),
             np.array([[float(row[f"{axis}_{dim}"]) for dim in "xyz"]
                       for axis in ("forward", "right", "up")]))
            for row in stay_rows() if row["tag"] == tag
            and (row["drifts"] == "1" or float(row["off"]) >= 20)]


def summaries(folder):
    reader = ROOT / "tools/s06.py"
    if reader.read_bytes().replace(b"\r\n", b"\n") != pinned_blob("tools/s06.py"):
        raise ValueError("Reader pin mismatch")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(ROOT / "tools"))
    import s06

    # Read frames from the pinned Git object, including in sparse checkouts.
    s06.stays = fixed_stays
    for tag in FILES:
        raw = s06.loadmat(pinned_input(folder, tag), repair=("faults", "end"),
                          variable_names=FIELDS)
        if np.asarray(raw["fs"]).item() != 10:
            raise ValueError(f"Unexpected sample rate for {tag}")
        base = raw["head"].ravel()
        pressure = raw["p"].ravel()
        pitch = raw["pitch"].ravel()
        posture = s06.straighten(raw, tag, 10)
        fixed = posture["head"].ravel()
        headings = [base, fixed]
        for sensor in ("acc", "mag"):
            for record in (raw, posture):
                axes = {name: np.asarray(raw[name] if name in ("A", "M") else record[name], float)
                        for name in ("A", "M", "Aw", "Mw")}
                headings.append(s06.unmirror(axes, sensor)["head"])

        headings = np.stack(headings)
        for step in (100, 1):
            start = np.arange(0, len(pressure) - 100, step)
            end = start + 100
            in_stay = np.zeros(len(start), dtype=bool)
            for lo, hi, _ in s06.stays(tag):
                in_stay |= (start >= lo * 10) & (end < hi * 10)
            deep = (pressure[start] > 100) & (pressure[end] > 100)
            shallow_pitch = (abs(pitch[start]) < np.radians(60)) & (abs(pitch[end]) < np.radians(60))
            finite = np.isfinite(headings[:, start]).all(axis=0) & np.isfinite(headings[:, end]).all(axis=0)
            remaining = np.ones(len(start), dtype=bool)
            excluded = []
            for screen in (in_stay, deep, shallow_pitch, finite):
                excluded.append(int(np.count_nonzero(remaining & ~screen)))
                remaining &= screen

            delta = headings[:, end[remaining]] - headings[:, start[remaining]]
            angle = abs(np.degrees(np.angle(np.exp(1j * delta))))
            if not angle.shape[1]:
                raise ValueError(f"No common windows for {tag} step {step}")
            large = angle > 10
            switches = []
            for old, new in ((0, 2), (2, 3), (0, 4), (4, 5)):
                switches.append((int((large[old] & ~large[new]).sum()),
                                 int((~large[old] & large[new]).sum())))
            yield tag, step, angle.shape[1], excluded, np.median(angle, axis=1), large.sum(1), switches


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    for tag, step, n, excluded, medians, large, switches in summaries(parser.parse_args().folder):
        print(f"{tag} step={step} eligible={n} excluded={excluded}")
        print("  raw fixed compass-acc both-acc compass-mag both-mag")
        print("  median_degrees=" + ",".join(f"{value:.6f}" for value in medians))
        print("  over_10=" + ",".join(map(str, large)))
        print(f"  (removed, added) rawв†’acc, accв†’both, rawв†’mag, magв†’both: {switches}")


if __name__ == "__main__":
    main()
