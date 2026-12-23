"""Split the museum's stereo master files (C12, C34) into mono channel files, sample for sample.

  python3 -I w04_split_stereo.py OUT_DIR 90009C12.wav 90009C34.wav ...

<tape>C12.wav gives OUT_DIR/<tape>/<tape>C12L.wav (channel 1) and ...C12R.wav (channel 2).
The museum files declare one channel at 121,200 Hz, but hold two interleaved channels at 60,600 Hz:
neighbouring samples are nearly unrelated and every second one is nearly equal. The script checks
this before it splits such a file. A data chunk whose declared size is 0 is read to the end of the
file. Needs numpy.
"""
import struct
import sys
import wave
from pathlib import Path

import numpy as np


def header(path):
    with open(path, "rb") as f:
        head = f.read(12)
        assert head[:4] == b"RIFF" and head[8:12] == b"WAVE", path
        while True:
            cid, size = struct.unpack("<4sI", f.read(8))
            if cid == b"fmt ":
                fmt = f.read(size + size % 2)
                ch, sr = struct.unpack("<HI", fmt[2:8])
                bits = struct.unpack("<H", fmt[14:16])[0]
            elif cid == b"data":
                return ch, sr, bits, f.tell(), size
            else:
                f.seek(size + size % 2, 1)


for name in sys.argv[2:]:
    path = Path(name)
    ch, sr, bits, start, size = header(path)
    assert ch in (1, 2) and bits == 16, (path.name, ch, bits)
    room = path.stat().st_size - start
    n = (room if size == 0 or size > room else size) // 4
    x = np.memmap(path, dtype="<i2", mode="r", offset=start, shape=(n, 2))
    if ch == 1:
        y = np.memmap(path, dtype="<i2", mode="r", offset=start)
        y = y[len(y) // 3:len(y) // 3 + 2_000_000].astype(float)
        lag1, lag2 = (np.corrcoef(y[:-k], y[k:])[0, 1] for k in (1, 2))
        assert lag2 > 0.9 and lag1 < 0.5, f"{path.name}: not two interleaved channels ({lag1:.2f}, {lag2:.2f})"
        sr //= 2
    out = Path(sys.argv[1]) / path.stem[:5]
    out.mkdir(parents=True, exist_ok=True)
    for i, side in enumerate("LR"):
        with wave.open(str(out / f"{path.stem}{side}.wav"), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes(np.ascontiguousarray(x[:, i]).tobytes())
    print(f"{path.name}: {sr} Hz, {n / sr / 60:.2f} min, declared data size {size}; left peak "
          f"{int(np.abs(x[:, 0].astype(np.int32)).max())}, right peak {int(np.abs(x[:, 1].astype(np.int32)).max())}")
