"""Stress-test the component choices at 500 kHz using the same recording."""

import numpy as np
import soundfile as sf
from common import table
from ocean import NATIVE as FS
from scipy import signal


def run(path, rows, out):
    scale = FS / 72000
    filt = signal.butter(4, (2000, 20000), btype="bandpass", fs=FS, output="sos")
    report = []
    with sf.SoundFile(path) as audio:
        for i, t in enumerate((9.14, 9.69, 10.24)):
            start = round(t * FS) - FS // 40
            audio.seek(start)
            raw = audio.read(FS // 20, dtype="int16")
            data = signal.sosfiltfilt(filt, raw.astype(float).T, axis=-1)
            pulse = rows[6 * i : 6 * i + 6]
            # Seed phone 2 independently of its own late pick.
            ticks = np.array([row["late"] for row in pulse], dtype=float)
            ticks[1] = ticks[0] + (ticks[2] - ticks[0]) * pulse[1]["h_cm"] / pulse[2]["h_cm"]
            gap = round(pulse[4]["delta"] * scale)
            env = abs(signal.hilbert(data, axis=-1))
            seeds = np.rint(ticks * scale).astype(int) - start
            late = [j - 125 + v[j - 125 : j + 126].argmax() for j, v in zip(seeds, env)]
            for width in (350, 175, 700):
                delays = []
                for ch, (x, a) in enumerate(zip(data, late), 1):
                    w, h = round(width / 2), 750
                    f = x[a - w : a + w + 1]
                    g = x[a - gap - w - h : a - gap + w + h + 1]
                    r = np.correlate(g, f, "valid") / np.sqrt(
                        (f @ f) * np.correlate(g * g, np.ones(len(f)), "valid")
                    )
                    assert len(r) == 2 * h + 1 and np.isfinite(r).all()
                    u, v = abs(r).argmax(), r.argmin()
                    delays.append(2 * (gap + h - v))
                    report.append(
                        {
                            "pos": i + 1,
                            "radius_us": width,
                            "ch": ch,
                            "late_tick": start + a,
                            "shift_us": int((a - seeds[ch - 1]) * 2),
                            "absbest_us": int(2 * (gap + h - u)),
                            "absbest_r": round(r[u], 5),
                            "inv_us": int(delays[-1]),
                            "inv_r": round(r[v], 5),
                        }
                    )
                if width == 350:
                    print(
                        "Native inverted delays (µs)",
                        i + 1,
                        *delays,
                        "minimum common-lag tolerance",
                        (max(delays) - min(delays)) / 2,
                    )
    table(out, "peaks.tsv", report)
