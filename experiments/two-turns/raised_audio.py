"""Recreate T-4961 omitted channel measurements from two local SADEON files."""

import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

import numpy as np
from scipy import interpolate, signal
import soundfile as sf


HERE = Path(__file__).resolve().parent
FILES = {
    "AMAR384.20191030T100618Z.flac": "a79c62fe7f9541ecb7b94c0c8c14fbf65e5b82046c406ecc74a1b9f097456792",
    "AMAR705.20191030T095956Z.flac": "77d3e269aaf1e0bbd7e73058ee3d24209bf3fb9f3c31d0167a45249ef2deba07",
}
BASE_HASH = "5cd760c1bd759f704b3dcd9085f4b5ad5c4f91de58e455e821385fd6c60ece99"
GRID = np.arange(-144, 145)
PAIRS = tuple(combinations(range(4), 2))  # 12,13,14,23,24,34
FILTERS = [signal.butter(4, (lo, 7200), btype="bandpass", fs=16000, output="sos")
           for lo in (2500, 3200)]


def curve(x, y):
    """Peak lag for first minus second. Units of the stored lags are 1/16 sample."""
    den = np.linalg.norm(x) * np.linalg.norm(y)
    if den == 0:
        return [None, 0, []]
    if len(x) == 96:
        cross = np.fft.rfft(x, 192) * np.conj(np.fft.rfft(y, 192))
        cross[-1] *= 0.5
        z = 16 * np.fft.irfft(cross, 3072)[GRID] / den
    else:
        raw = np.correlate(x, y, "full")
        z = interpolate.CubicSpline(np.arange(-63, 64), raw)(GRID / 16) / den
    k = int(z.argmax())
    local = z >= 0.4
    local[1:] &= z[1:] >= z[:-1]
    local[:-1] &= z[:-1] >= z[1:]
    return [int(GRID[k]), round(float(z[k]), 9), GRID[local].tolist()]


def pulse(x, shift, base):
    if x.shape != (6400, 4) or not np.isfinite(x).all():
        raise ValueError("Incomplete or nonfinite cut")
    energy = np.r_[0., np.diff(x[:, 2])**2]
    trial = np.arange(3168, 3233)
    peak = int(trial[energy[trial[:, None] + np.arange(-4, 4)].sum(axis=1).argmax()])
    if peak - 3200 != shift:
        raise ValueError("Different channel-3 peak")
    broad, narrow = (signal.sosfiltfilt(sos, x, axis=0) for sos in FILTERS)
    result = []
    for row, (start, count) in zip(base, [(3176, 96), (3152, 96), (peak-32, 64)], strict=True):
        sl = slice(start, start + count)
        clip = bool(np.max(abs(x[sl])) >= 1 - 2**-23)
        y = (broad if count == 96 else narrow)[sl] * np.hanning(count)[:, None]
        pairs = [curve(y[:, i], y[:, j]) for i, j in PAIRS]
        if [p[0] for p in pairs[3:]] != row or not all(p[2] for p in pairs[3:]):
            raise ValueError("Base lag or threshold mismatch")
        result.append([clip, *pairs[:3]])
    return result


def extract(folder):
    b = (HERE / "readings.json").read_bytes().replace(b"\r\n", b"\n")
    if sha256(b).hexdigest() != BASE_HASH:
        raise ValueError("Restore the frozen readings.json (LF)")
    original = json.loads(b)
    data = {}
    for i, site in enumerate(original["instruments"]):
        path = folder / "AMAR{device}.{stamp}.flac".format(**site)
        if sha256(path.read_bytes()).hexdigest() != FILES[path.name]:
            raise ValueError(path.name)
        with sf.SoundFile(path) as f:
            if f.format != "FLAC" or f.channels != 4 or f.samplerate != 16000:
                raise ValueError(path.name)
            for n in ("1", "3"):
                for letter, obs in zip("AB", original[n][i], strict=True):
                    t, pick = obs["mark"]
                    f.seek(t - 3200)
                    key = n + letter + str(site["device"])
                    data[key] = pulse(f.read(6400), pick - t, obs["peaks"])
    if len(data) != 8:
        raise ValueError("Incomplete panel")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audio", type=Path)
    parser.add_argument("--output", type=Path, help="Write measurements to a new path instead of comparing")
    args = parser.parse_args()
    data = extract(args.audio)
    print("Base lags matched 72/72, including all repicks")
    if args.output:
        with args.output.open("x", encoding="utf8", newline="\n") as fh:
            fh.write("{\n" + ",\n".join(f'  "{k}": {json.dumps(v)}' for k, v in data.items()) + "\n}\n")
        return
    expected = json.loads((HERE / "raised.json").read_text())
    if expected.keys() != data.keys():
        raise ValueError("Pulse list changed")
    for k in data:
        for row, ref in zip(data[k], expected[k], strict=True):
            if row[0] != ref[0]:
                raise ValueError(k + " clipping")
            for a, b in zip(row[1:], ref[1:], strict=True):
                if a[0] != b[0] or a[2] != b[2] or abs(a[1] - b[1]) > 1e-8:
                    raise ValueError(k + " correlation")
    print("Raised winners, local maxima and peak heights reproduced")


if __name__ == "__main__":
    main()
