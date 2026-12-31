"""Optional, unmasked verification using local AEON FLACs. Never downloads audio."""
import argparse
import hashlib
import io
import json
import os
import sys
from collections import Counter
from datetime import timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pilot

SOURCES = {
    "adeon/lander.py": "0fef9cd4561e12d8aa492e74a53f5a68be614b195b7105654a00ece6f8cc5643",
    "slow-listeners/slow.py": "884795cb61d1e70e53d9e325521dae14f9b5ed32e075393367b5b9d740e96bbe",
    "slow-listeners/array.json": "4013ffa398d70a07ba42b07fdb3ceb2764e8d9285e17cd279e487bb7e8d50ab1",
    "slow-audience/hours.py": "075d81f51f7f018ad77f529d63c83dce9da7874c29988311d17c650a2f2d5568",
}
# SHA-256 over 288 consecutive 32-byte file digests, sorted by UTC start.
AUDIO = "491bf86fb83eb742462029c7d1347ac042c1257b80cafa8c3ff4da9200776629"


def recordings(folder, selected):
    devices = {"2023": "AMAR700", "2024": "AMAR370"}
    paths = {}
    for (year, _), cells in selected.items():
        for h in cells:
            dt = pilot.audit.EPOCH + timedelta(hours=h)
            pattern = f"{devices[year]}.{dt:%Y%m%dT%H}????Z.flac"
            rows = sorted(folder.glob(pattern))
            if len(rows) != 3:
                raise ValueError("Expected three local FLACs for every sampled hour")
            paths[h] = rows
    digest = hashlib.sha256()
    for h in sorted(paths):
        for path in paths[h]:
            digest.update(hashlib.sha256(path.read_bytes()).digest())
    if digest.hexdigest() != AUDIO:
        raise ValueError("Audio version mismatch")
    return paths


def detector():
    for name, digest in SOURCES.items():
        if hashlib.sha256((pilot.audit.DATA / name).read_bytes()).hexdigest() != digest:
            raise ValueError("Check detector version " + name)
    for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                "VECLIB_MAXIMUM_THREADS", "NUMBA_NUM_THREADS", "BLIS_NUM_THREADS"):
        os.environ[var] = "1"
    os.environ["NUMBA_DISABLE_CUDA"] = "1"
    sys.path.insert(0, str(HERE.parent))
    import hours
    return hours


class Clicks(io.BytesIO):
    stem = "recording"


def score(hours, cal, path, first, checks):
    """Use slow.clicks' processing after decode and the original hours.recording."""
    import numpy as np
    import soundfile as sf

    lander = hours.slow.lander
    pcm, rate = sf.read(path, dtype="float32")
    if rate != lander.FS or pcm.shape[1:] != (4,):
        raise ValueError("Expected four channels at 16 kHz")

    def clicks(x):
        if lander.quiet(x, lander.SOS)[0]:
            return np.empty((0, 10))
        return lander.usable(lander.detect(x)[0])

    if first:
        short = clicks(pcm.T[:, :45*rate])
        if len(short) < 30:
            checks["few"] += 1
        elif np.median(short[:, 8]) >= 4.4:
            checks["high"] += 1
        else:
            checks["pass"] += 1
    with Clicks() as buf:
        np.savez(buf, d=clicks(pcm.T).astype("f4"))
        buf.seek(0)
        return list(map(int, hours.recording((buf, cal))[1].split()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Local directory of original FLACs")
    args = parser.parse_args()
    groups, selected, _ = pilot.frame()
    totals = pilot.read_totals(groups, selected)
    paths = recordings(args.folder, selected)
    hours = detector()
    arrays = json.loads((hours.slow.HERE / "array.json").read_text())
    checks = Counter()
    for key, cells in selected.items():
        cal = {k: hours.np.array(v) for k, v in arrays[key[0]].items()}
        actual = Counter(N=len(groups[key]))
        for h, uses in cells.items():
            rows = [score(hours, cal, path, i == 0, checks) for i, path in enumerate(paths[h])]
            actual.update(pilot.measure(rows, uses))
        if dict(actual) != totals[key]:
            raise ValueError(f"Different aggregate scores in {key}")
    if checks != {"few": 83, "high": 13}:
        raise ValueError(f"Different first-file screen counts {checks}")
    print("288 FLACs verified. All ten cells and the 96 first-file screens match.")


if __name__ == "__main__":
    main()
