"""Separate count and fit for the one stereo file. Extra S06 check after scoring."""
import os
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

from pathlib import Path
import runpy
import sys
import wave
import numpy as np
import soundfile as sf

audit = runpy.run_path(str(Path(__file__).with_name("audit.py")))
folder, s06 = map(Path, sys.argv[1:])
counts = []
for name in ("may-audio", "paired-opening"):
    for row in Path("experiments", name+".sha256").read_text().splitlines():
        pin, file = row.split()
        if not file.endswith((".WAV", ".flac")):
            continue
        path = folder/Path(file).name
        audit["checked"](path, pin)
        if file.endswith(".flac"):
            with path.open("rb") as f:
                header = f.read(26)
            assert header[:4] == b"fLaC" and (header[4] & 127) == 0
            counts.append(1+((header[20] >> 1) & 7))
        else:
            with wave.open(str(path)) as handle:
                counts.append(handle.getnchannels())
print("mono stereo", counts.count(1), counts.count(2))
assert counts.count(1) == 59 and counts.count(2) == 1

pin, name = Path("experiments/vertical.sha256").read_text().splitlines()[0].split()
path = s06/name
audit["checked"](path, pin)
with wave.open(str(path)) as f:
    fs = f.getframerate()
    a = np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, 5)
print("S06 nonzero samples by channel", *np.count_nonzero(a, axis=0))
power = (a[:, 0].astype(float)**2).reshape(-1, 1000, fs//1000).sum(axis=2)
t = (np.arange(len(power))*1000+power.argmax(axis=1))*(fs//1000)+fs//2000
audit["compare"]("exploratory1-3", a[:, 0]/32768., a[:, 2]/32768., fs, t)
del a

# Recheck fixed and adaptive errors through a stacked design matrix.
audio, marks, _ = audit["inventory"](folder, audit["pairs"]())[0]["CETI22-027"]
signal, fs = sf.read(audio)
h = fs//200
bg = [c for c in range(fs//2, len(signal)-fs//2+1, fs) if min(abs(marks-c)) >= fs//20]


def window(c):
    idx = np.arange(c-h, c+h)
    return signal[idx[:, None]+np.arange(-10, 11), 0], signal[idx, 1]


pairs = [window(c) for c in bg if c < len(signal)/3]
a, b = (np.concatenate(col) for col in zip(*pairs))
ridge = (1e-8*np.square(a).sum()/21)**.5
w = np.linalg.lstsq(np.vstack([a, ridge*np.eye(21)]), np.r_[b, np.zeros(21)], rcond=None)[0]
for label, times in [("background", bg), ("marks", marks)]:
    fixed, local, lag = [], [], []
    for c in times:
        if c < len(signal)/3:
            continue
        x, y = window(c)
        prediction = np.einsum("ij,j->i", x, w)
        fixed.append((np.linalg.norm(y-prediction)/np.linalg.norm(y))**2)
        local.append(1.-(np.dot(y, prediction)/np.linalg.norm(y)/np.linalg.norm(prediction))**2)
        lag.append(np.argmax(abs(y @ x)/np.linalg.norm(x, axis=0))-10)
    print(label, len(lag), f"{np.median(fixed):.8f}", f"{np.median(local):.8f}",
          "lag +1 count", lag.count(1))
