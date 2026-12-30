"""Stationary spectral coloration and comparisons across recorders."""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import controls as c
import pathfit as p


def spec(z, high):
    x = z[:, 60:241]
    raw = (x - x.mean(1, keepdims=True)) * np.hanning(181)
    en = abs(np.fft.rfft(raw, 600)) ** 2
    bands = en[:, 20 : high * 10].reshape(len(x), high - 2, 10).sum(2)
    assert (bands > 0).all()
    db = 10 * np.log10(bands)
    return db - db.mean(1, keepdims=True)


def score(a, b, high):
    x, y = spec(a, high), spec(b, high)
    offset = (y - x)[1:4].mean(0)

    def rms(delta):
        return -np.sqrt(np.mean(delta**2, axis=-1))

    diff = y[4:, None, :] - x[None, 4:, :]
    return (
        rms(diff - offset),
        rms(diff),
        rms(y[4:] - y[1:4].mean(0)),
        float(np.mean(rms((y - x)[1:4] - offset))),
    )


def main(folder, dest):
    records, grid, signals, controls = [], [], {}, []
    for dev, t, z in p.read(folder):
        times = p.early(z, t)
        buff = p.extract(z, times + 3150, 600)
        d, _, _ = p.locate(times, buff, p.PRIMARY)
        signals[dev + "X"] = p.extract(z, times, 150)
        signals[dev + "Y"] = p.gather(buff, 600 + d, 150)
        a, early, backgrounds, arms = c.prepare(dev, t, z)
        for mode in ("stable", "cycle", "repeat"):
            for ms in c.SHIFTS:
                buf = np.rint(np.clip(backgrounds[ms] + arms[mode], -32768, 32767))
                lag, _, rails = p.locate(a, buf, p.PRIMARY)
                late = p.gather(buf, 600 + lag, 150)
                assert not rails[1:].any() and abs(late[1:, 60:241]).max() < 32767
                controls.append(
                    dict(
                        device=dev,
                        mode=mode,
                        shift=ms,
                        **p.metrics(*score(early, late, 20)),
                    )
                )
    for source, target in [
        ("a15X", "a15Y"),
        ("b19X", "b19Y"),
        ("a15X", "b19X"),
        ("b19X", "a15X"),
        ("a15Y", "b19Y"),
        ("b19Y", "a15Y"),
    ]:
        u, v = signals[source], signals[target]
        assert max(abs(u[1:]).max(), abs(v[1:]).max()) < 32767
        # The frame constructor expects the target center at index 600.
        x, y = p.frames(u, np.pad(v, ((0, 0), (450, 450))), np.zeros(7, int))
        ev = p.evaluate(x, y, p.PRIMARY)
        for kind, res in [
            ("FIR", ev[:4]),
            ("2-20", score(u, v, 20)),
            ("2-10", score(u, v, 10)),
        ]:
            records.append(
                dict(source=source, target=target, method=kind, **p.metrics(*res))
            )
            for j, k in np.ndindex(3, 3):
                grid.append(
                    {
                        "source": source,
                        "target": target,
                        "method": kind,
                        "click": j + 5,
                        "donor": k + 5,
                        "score": round(float(res[0][j, k]), 7),
                        "common": round(float(res[2][j]), 7),
                    }
                )
    p.table(dest / "spectra.tsv", records)
    p.table(dest / "spectral-grid.tsv", grid)
    p.table(dest / "spectral-controls.tsv", controls)
    for mode in ("stable", "cycle", "repeat"):
        both = np.array([s["gate"] for s in controls if s["mode"] == mode]).reshape(
            2, 24
        )
        print(mode, both.sum(1), "joint", both.prod(0).sum())


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
