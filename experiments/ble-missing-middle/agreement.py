"""T-3326. How often do the same intersensor delays survive three window lengths?"""

import csv
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from joint import FS, MARGINS, PRIMARY, TIMES, C, correlations, filtered, projections
from rays import mobile, source


def marks(row, audio):
    time = Fraction(row["T_H0_clust"])
    first = mobile.point(audio, time)
    if first is None:
        return
    m = round(time * FS)
    audio.seek(m - 833)
    x = audio.read(1665, always_2d=True)[:, 0]
    if abs(x[65:1602]).max() >= 0.999:
        return
    eng = np.convolve(np.diff(x) ** 2, np.ones(128), mode="same")
    wider = m - 768 + np.argmax(eng[64:1601])
    lags = np.array([float(row[f"B{k}_samples"]) for k in ("01", "02", "12")])
    return time, round(first * FS), wider, lags


def replay(root, session, rows):
    wav = source(root, f"20230504_{session:06d}UTC_V12.wav")
    with sf.SoundFile(wav) as f:
        assert f.samplerate == FS and f.channels == 5 and len(f) == 24714720
        usable = [v for row in rows if (v := marks(row, f)) is not None]

    def focal(t):
        return session == 81356 and t in TIMES

    others = [v for v in usable if not focal(v[0])]
    shifts = [abs(a - b) for _, a, b, _ in others]
    print(
        session,
        "assigned, other assigned, other retained, moved, >1 ms",
        len(rows),
        sum(not focal(Fraction(r["T_H0_clust"])) for r in rows),
        len(others),
        np.count_nonzero(shifts),
        sum(x > 256 for x in shifts),
    )
    idx, _ = projections(0.02)
    j, k = np.array(np.unravel_index(idx, (201, 201))) - 100
    grid = np.column_stack((j, k, k - j))
    ticks = sorted({t for v in usable for t in v[1:3]})
    windows = {}
    for cut in (3000, 4000, 5000):
        x = filtered(wav, PRIMARY, cut)
        windows[cut] = {t: x[:, t - 356 : t + 356].copy() for t in ticks}
        del x

    def tests(t, lags, other):
        loss = []
        for samples in windows.values():
            cc = np.stack([correlations(samples[t], 356, w).ravel()[idx] for w in (512, 256, 128)])
            loss.append(cc.max(axis=1, keepdims=True) - cc)
        best = np.min([x[0] for x in loss], axis=0)
        stable = np.min([x.max(axis=0) for x in loss], axis=0)

        def close(target):
            return np.max(abs(grid - target), axis=1) * C / FS <= 0.02

        own = close(lags)
        nxt = close(other) if other is not None else False
        return np.array(
            [
                [
                    (stable <= s).any(),
                    ((best <= s) & own).any(),
                    ((stable <= s) & own).any(),
                    ((stable <= s) & nxt).any(),
                ]
                for s in MARGINS
            ],
            dtype=int,
        )

    for i, name in enumerate(("primary", "wider"), 1):
        totals = sum(tests(v[i], v[-1], following[-1]) for v, following in zip(others, others[1:] + others[:1]))
        for slack, row in zip(MARGINS, totals):
            print(name, slack, *row)
        for v in usable:
            if focal(v[0]):
                result = tests(v[i], v[-1], None)
                print("focal", v[i], "0.05 then 0.10", *result[:, :3].ravel())


def main(root):
    print("Any nested lag, published lags 512, published nested, rotated nested. Focal omits rotation.")
    with source(root, "localization_optical_dataset.csv").open() as f:
        table = [
            r
            for r in csv.DictReader(f)
            if r["optical_subset"] == "1" and r["final_ID"] in ("Ali", "Daren") and r["T_H0_clust"]
        ]
    for session in (81356, 85452):
        replay(root, session, [r for r in table if int(r["session_id"]) == session])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
