"""Independent construction and count, sharing only the original detector and array."""
from pathlib import Path
import json
import sys
import hashlib

import numpy as np
import soundfile as sf

root = Path(__file__).resolve().parents[2]
for line in (root / "experiments/slow-probes/inputs.sha256").read_text().splitlines():
    digest, filename = line.split()
    assert hashlib.sha256((root / filename).read_bytes()).hexdigest() == digest
sys.path.insert(0, str(root / "experiments/adeon"))
import lander

cal = json.loads((root / "experiments/slow-listeners/array.json").read_text())["2022"]
matrix, up = np.array(cal["T"]), np.array(cal["up"])
fs = 16000
data = [
    ("20220507T022110Z", 235, 278.63, 323.15, 31.4, -167),
    ("20220825T220110Z", 322, 365.14, 443.74, 21.8, -137),
]


def detect(wav):
    raw, noise = lander.detect(np.ascontiguousarray(wav.T))
    d = lander.usable(raw).astype("float32")
    vec = (matrix @ d[:, 2:5].T).T
    norm = np.linalg.norm(vec, axis=1)
    keep = (d[:, 1] > 11.8) & (d[:, 7] > .4) & (abs(norm - 1) < .12)
    angles = lander.azel(vec[keep] / norm[keep, None], up)[0]
    return [(round(float(r[0])*fs), float(r[1]), float(r[5]), float(r[9]), az)
            for r, az in zip(d[keep], angles)], noise


def inside(x, center):
    return min(abs(x-center), 360-abs(x-center)) < 6


def extract(stamp, origin, lo, hi, a, b):
    f = Path(sys.argv[1]) / (stamp + ".pcm")
    assert hashlib.sha256(f.read_bytes()).hexdigest() in (Path(__file__).with_name("plan.md")).read_text()
    wav, _ = sf.read(f, channels=4, samplerate=fs, format="RAW", subtype="PCM_24",
                     endian="LITTLE", dtype="float32")
    rows, nf = detect(wav)
    start, stop = round((lo-origin)*fs), round((hi-origin)*fs)
    candidates = [r for r in rows if start-800 <= r[0] <= stop+800 and r[3] > .55 and inside(r[-1], a)]
    picked = []
    while candidates:
        best = max(candidates, key=lambda x: x[1])
        picked.append(best)
        candidates = [r for r in candidates if abs(best[0]-r[0]) > 40000]
    probe = max((r for r in rows if inside(r[-1], b) and start-640000 <= r[0] < start-80000),
                key=lambda x: x[1])
    return wav, sorted(picked), probe, nf


def paste(y, dest, raw, mark, level, noise, shift, span):
    left, right = span
    ramp = np.r_[np.arange(80)/80, np.ones(left+right-160), np.arange(79, -1, -1)/80]
    gain = np.sqrt(noise) * 10**((level-mark[1]-mark[2])/20)
    j = mark[0] + shift
    y[dest-left:dest+right] += ((gain*ramp[:, None]) * raw[j-left:j+right]).astype("f4")


def present(y, b, pos):
    peaks, _ = detect(y)
    return {i for i, t in enumerate(pos) if any(abs(q[0]-t) <= 32 and inside(q[-1], b) for q in peaks)}


def verify(rec, donor, index):
    stamp, origin, _, _, _, b = data[index]
    raw, marks, probe, nf = rec
    lines = Path(__file__).with_name("hits.txt").read_text().splitlines()
    actual = [line.split()[3:] for line in lines if line.startswith(stamp[:8])]
    assert len(actual) == 2*len(marks)
    counts = np.zeros((2, 8), int)
    total = 0
    for i, mark in enumerate(marks):
        sample = mark[0]
        block, phase = divmod(sample, fs)
        target = fs + phase
        positions = list(range(target, target+4000, 160))
        previous = raw[(block-3)*fs:block*fs]
        scenes = [previous, raw[(block-1)*fs:(block+2)*fs]]
        for level in (17, 23):
            for shift, span in [(0, (800,5600)), (-32000, (800,5600)), (0, (160,160))]:
                y = previous.copy()
                paste(y, target, donor[0], donor[1][i % len(donor[1])], level, nf[block-2], shift, span)
                scenes.append(y)
        exclude = set().union(*(present(y, b, positions) for y in scenes))
        total += len(positions) - len(exclude)
        for k, pos in enumerate(positions):
            for h, strength in enumerate([14, 20]):
                for c, y in enumerate(scenes):
                    result = "-"
                    if k not in exclude:
                        z = y.copy()
                        paste(z, pos, raw, probe, strength, nf[block-2], 0, (160,160))
                        result = str(int(bool(present(z, b, [pos]))))
                        counts[h, c] += int(result)
                    assert actual[2*i+h][c][k] == result, (stamp, i, strength, c, k)
    print(stamp, "matched", total * 16, "decisions, probe sample", probe[0] + origin*fs)
    print("hits at 14 and 20 dB", counts.tolist())
    print("sea interaction numerator", counts[0,3] + counts[1,6] - counts[0,6] - counts[1,3], "of", total)


both = [extract(*d) for d in data]
verify(both[0], both[1], 0)
verify(both[1], both[0], 1)
