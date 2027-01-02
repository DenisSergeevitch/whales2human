"""Three base sensors only. All returned lag coordinates are integer sixteenths of a sample."""
import itertools
from pathlib import Path
import numpy as np
from scipy import signal, interpolate
import soundfile as sf

GRID = np.arange(-144, 145)
PAIRS = ((0, 1), (0, 2), (1, 2))
MAIN, ALT = (signal.butter(4, [f, 7200], fs=16000, btype="bandpass", output="sos")
             for f in (2500, 3200))


def cut(folder, site, tick):
    path = Path(folder) / "AMAR{device}.{stamp}.flac".format(**site)
    with sf.SoundFile(path) as src:
        assert src.format == "FLAC" and src.samplerate == 16000 and src.channels == 4
        assert 3200 <= tick <= len(src) - 3200
        src.seek(tick - 3200)
        return src.read(6400)


def correlations(z):
    assert z.shape == (6400, 4)
    x = z[:, 1:].copy()
    assert np.isfinite(x).all()
    basic = signal.sosfiltfilt(MAIN, x, axis=0)
    high = signal.sosfiltfilt(ALT, x, axis=0)
    energy = np.r_[0, np.diff(x[:, 1])**2]
    starts = np.arange(3168, 3233)
    score = energy[starts[:, None] + np.arange(-4, 4)].sum(axis=1)
    pick = int(starts[score.argmax()])
    out = []
    for start, width in [(3176, 96), (3152, 96), (pick - 32, 64)]:
        sl = slice(start, start + width)
        pulse = (basic if width == 96 else high)[sl] * np.hanning(width)[:, None]
        norm = np.linalg.norm(pulse, axis=0)
        if max(abs(x[sl]).ravel()) >= 1-2**-23 or min(norm) == 0:
            return None, pick - 3200
        vals = []
        for i, j in PAIRS:
            if width == 96:
                a = np.fft.rfft(pulse[:, i], 192)
                b = np.fft.rfft(pulse[:, j], 192)
                c = a * b.conj()
                c[-1] /= 2
                value = 16 * np.fft.irfft(c, 3072)[GRID]
            else:
                c = np.correlate(pulse[:, i], pulse[:, j], "full")
                value = interpolate.CubicSpline(np.arange(-63, 64), c)(GRID / 16)
            vals.append(value / (norm[i] * norm[j]))
        out.append(vals)
    return np.asarray(out), pick - 3200


def peaks(z):
    c, shift = correlations(z)
    if c is None:
        return {"shift": shift, "reason": "clip or zero"}
    best = c.max(axis=2)
    where = GRID[c.argmax(axis=2)]
    good = (c >= .4)
    good[:, :, 1:] &= c[:, :, 1:] >= c[:, :, :-1]
    good[:, :, :-1] &= c[:, :, :-1] >= c[:, :, 1:]
    rival = [[GRID[v].tolist() for v in row] for row in good]
    return dict(shift=shift, reason="" if best.min() >= .4 else "weak",
                best=where.tolist(), score=np.round(best, 7).tolist(), all=rival)


def measure(data, folder, offset=0):
    y = []
    for s in data["sites"]:
        a, b = [peaks(cut(folder, s, tick + offset)) for tick in s["ticks"]]
        gap = s["ticks"][1] - s["ticks"][0]
        y.append(dict(pulses=[a, b], gaps=[gap, gap + b["shift"] - a["shift"]]))
    return y


def test_cuts(mm):
    """Normals mirrored through the base have exactly the same base delays."""
    r = np.array([[0., 0., .5], [mm[0]/1000, 0., 0.],
                  [0., 0., 0.], [0., mm[1]/1000, 0.]])
    for signs in itertools.product([-1., 1.], repeat=3):
        n = np.asarray(signs)*[1., 2., 2.] / 3
        phase = 16000*(r @ n)/1500
        lag = [phase[j+1] - phase[i+1] for i, j in PAIRS]
        s = np.arange(-3200., 3200.)[:, None] + phase
        yield np.exp(-s*s/128) * np.cos(2*np.pi*4300*s/16000), np.array(lag)


def synthetic(devices):
    err, count = 0., 0
    for dev in devices:
        for z, lag in test_cuts(dev["mm"]):
            # As written, all sixteen fail. Preserve the failure (simulation.md).
            assert z[3200, 2] == 1 and peaks(z)["reason"] == "clip or zero"
            z *= .5
            a = peaks(z)
            assert not a["reason"]
            err = max(err, float(np.max(abs(np.array(a["best"]) / 16 - lag))))
            z[:, 0] = np.where(np.arange(len(z)) % 2, 1., -1.)
            assert peaks(z) == a
            count += 1
    assert count == 16 and err <= .5
    return err


if __name__ == "__main__":
    import json
    import sys
    roster = json.loads(Path(sys.argv[1]).read_text())
    print("16/16 unit pulses clipped. Maximum half-scale error", synthetic(roster["9"]["sites"]))
    for i, pair in roster.items():
        for off in (0, -1600, 1600):
            y = measure(pair, sys.argv[2], off)
            a = [v for k in y for v in k["pulses"]]
            print(i, off, [k["gaps"] for k in y], sum(not v["reason"] for v in a),
                  [round(float(np.min(v["score"])), 3) if "score" in v else "-" for v in a])
            if not off and i in ("9", "18"):
                for v in a:
                    print(v.get("best"), "peaks", sum(len(w) for u in v.get("all", []) for w in u))
