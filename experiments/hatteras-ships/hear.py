"""From where do two ships sound at once? Four hydrophones, two directions, by the least that is left when both are taken out (deterministic maximum likelihood)"""
import base64
import hashlib
import io
import sys
from pathlib import Path

import numpy as np
import soundfile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "whale-minutes")]
import listen  # noqa: E402

NAME, RATE, N, BLOCK, LOW, HIGH, SOUND = "HAT2018-381", 8000, 512, 5.0, 400, 3500, 1500.0
F = np.fft.rfftfreq(N, 1 / RATE)
BAND = np.flatnonzero((F >= LOW) & (F <= HIGH))[::2]      # every second line: with the window beside each other they say the same


def ears():
    """Where the hydrophones are, metres"""
    r = listen.recorders()[NAME]
    out = np.zeros((4, 3))
    ends, arms = listen.ends(r), [float(r[k]) / 100 for k in ("x_cm", "y_cm", "up_cm")]
    for k, (e, a) in enumerate(zip(ends, arms)):
        out[e, k] = a
    return out


EARS = ears()


def sound(parts, keep):
    """Four hydrophones of a recording. The files stay in the folder `keep`, outside the repository"""
    x = []
    for name, md5, _ in parts:
        path = keep / name.split("/")[-1]
        if not path.exists():
            path.write_bytes(listen.lander.fetch(name))
        b = path.read_bytes()
        if base64.b64encode(hashlib.md5(b).digest()).decode() != md5:
            raise ValueError("not the file of the list")
        y, rate = soundfile.read(io.BytesIO(b), dtype="float32", always_2d=True)
        if rate != RATE:
            raise ValueError(rate)
        x.append(y.T)
    return np.concatenate(x)


def spectra(x):
    """How the four hydrophones go together: block, line, 4, 4. Each line of each block has the same weight"""
    step, w = int(BLOCK * RATE), np.hanning(N).astype("f4")
    out = np.empty((x.shape[1] // step, len(BAND), 4, 4), "c8")
    at = np.arange((step - N) // (N // 2) + 1)[:, None] * (N // 2) + np.arange(N)
    for b in range(len(out)):
        s = np.fft.rfft(x[:, b * step : (b + 1) * step][:, at] * w, axis=2)[:, :, BAND]
        s /= np.sqrt((abs(s) ** 2).mean((0, 1), keepdims=True)) + 1e-20
        out[b] = np.einsum("itf,jtf->fij", s, s.conj()) / s.shape[1]
    return out


def ray(bearing, height):
    """Unit vector towards a source. Bearings as in the tables: from the first level arm to the second, degrees"""
    b, h = np.radians(bearing), np.radians(height)
    return np.stack([np.cos(h) * np.cos(b), np.cos(h) * np.sin(b), np.sin(h) * np.ones_like(b)], -1)


def waves(u):
    """line, 4 for each direction: how a plane wave from there comes to the hydrophones"""
    return np.exp(2j * np.pi * F[BAND][:, None] * (u @ EARS.T)[..., None, :] / SOUND) / 2


def one(r, a):
    """Share of the sound that comes from one direction"""
    return np.einsum("...fi,fij,...fj->...", a.conj(), r, a).real / len(BAND) / 4


def two(r, a, b):
    """Share that comes from two directions together. r: line, 4, 4, a and b: ..., line, 4"""
    m = (a.conj() * b).sum(-1)
    ra, rb = np.einsum("fij,...fj->...fi", r, a), np.einsum("fij,...fj->...fi", r, b)
    aa, bb, ab = (a.conj() * ra).sum(-1).real, (b.conj() * rb).sum(-1).real, (a.conj() * rb).sum(-1)
    return ((aa + bb - 2 * (ab * m.conj()).real) / np.maximum(1 - abs(m) ** 2, 0.02)).sum(-1) / len(BAND) / 4


# ---- two ships whose ways are known

WIDE, EDGE, TOGETHER = 24.0, 20.0, 3                       # degrees on each side of the way that are searched, farthest that counts as heard, blocks of 5 s taken together
OFF, UPS = np.arange(-WIDE, WIDE + 1, 4.0), np.array([-15.0, -5.0, 3.0, 10.0, 20.0, 35.0])


def blocks(c):
    """Blocks of 15 s: their middles in seconds, and how the hydrophones go together"""
    n = len(c) // TOGETHER
    return (np.arange(n) + 0.5) * BLOCK * TOGETHER, c[: n * TOGETHER].reshape(n, TOGETHER, *c.shape[1:]).mean(1)


_B, _E = (x.ravel() for x in np.meshgrid(np.arange(-180, 180, 6.0), np.arange(-20, 60, 8.0), indexing="ij"))
_ALL = waves(ray(_B, _E))


def best_one(r, tries):
    """The most that one direction can explain, anywhere"""
    return max(one(r, _ALL).max(), tries)


def fit(r, ways):
    """For a block: bearing off the way and height of both ships, and what each adds to the other, as a share of what the other leaves over. r: line, 4, 4"""
    cand = [np.stack(np.meshgrid(w + OFF, UPS, indexing="ij"), -1).reshape(-1, 2) for w in ways]
    a, b = (waves(ray(q[:, 0], q[:, 1])) for q in cand)
    al, bl = a.transpose(1, 0, 2), b.transpose(1, 0, 2)                                                        # line, direction, 4
    ra, rb = al @ r.transpose(0, 2, 1), bl @ r.transpose(0, 2, 1)
    aa, bb = (al.conj() * ra).sum(-1).real, (bl.conj() * rb).sum(-1).real
    ab, m = al.conj() @ rb.transpose(0, 2, 1), al.conj() @ bl.transpose(0, 2, 1)
    v = ((aa[:, :, None] + bb[:, None] - 2 * (ab * m.conj()).real) / np.maximum(1 - abs(m) ** 2, 0.02)).sum(0) / len(BAND) / 4
    i, j = np.unravel_index(v.argmax(), v.shape)
    x, top = np.r_[cand[0][i], cand[1][j]], v[i, j]
    for step in (2.0, 1.0, 0.5, 0.25):
        for _ in range(12):
            near = x + step * np.r_[np.zeros((1, 4)), np.eye(4), -np.eye(4), [[1, 0, 1, 0], [-1, 0, -1, 0], [1, 0, -1, 0], [-1, 0, 1, 0]]]
            near[:, [1, 3]] = near[:, [1, 3]].clip(-40, 80)
            u = two(r, waves(ray(near[:, 0], near[:, 1])), waves(ray(near[:, 2], near[:, 3])))
            if u.argmax() == 0:
                break
            x, top = near[u.argmax()], u.max()
    sa, sb = one(r, waves(ray(x[None, 0], x[None, 1])))[0], one(r, waves(ray(x[None, 2], x[None, 3])))[0]
    off = [(x[k] - w + 180) % 360 - 180 for k, w in ((0, ways[0]), (2, ways[1]))]
    return off[0], off[1], (top - sb) / (1 - sb), (top - sa) / (1 - sa), x[1], x[3]


# ---- the same over three minutes at once: each ship keeps off its way by a number of degrees that changes evenly

RATES = np.array([-2.0, 0.0, 2.0])                         # degrees a minute, first guesses


def track(c, minutes, ways, rough=None):
    """c: block, line, 4, 4. minutes: from the middle of the stretch. ways: 2, block. Returns off, rate and height of each ship, and what each adds to the other"""
    def value(x):
        a, b = (waves(ray(ways[k] + x[3 * k] + x[3 * k + 1] * minutes, x[3 * k + 2])) for k in (0, 1))
        m = (a.conj() * b).sum(-1)
        ra, rb = (c @ a[..., None])[..., 0], (c @ b[..., None])[..., 0]
        aa, bb, ab = (a.conj() * ra).sum(-1).real, (b.conj() * rb).sum(-1).real, (a.conj() * rb).sum(-1)
        both = (aa + bb - 2 * (ab * m.conj()).real) / np.maximum(1 - abs(m) ** 2, 0.02)
        return both.mean() / 4, aa.mean() / 4, bb.mean() / 4

    seeds = rough if rough is not None else [(0, 0, 5, 0, 0, 5)]
    best = max(((value(np.array(s, float))[0], tuple(s)) for s in seeds))
    x, top = np.array(best[1], float), best[0]
    for off, rate, high in ((4, 1.5, 8), (2, 0.8, 4), (1, 0.4, 2), (0.5, 0.2, 1), (0.25, 0.1, 0.5), (0.1, 0.04, 0.25)):
        step = np.array([off, rate, high] * 2)
        for _ in range(25):
            moved = False
            for k in range(6):
                for sign in (1, -1):
                    y = x.copy()
                    y[k] += sign * step[k]
                    if abs(y[0]) > WIDE or abs(y[3]) > WIDE or abs(y[1]) > 8 or abs(y[4]) > 8 or not -40 < y[2] < 80 or not -40 < y[5] < 80:
                        continue
                    v = value(y)[0]
                    if v > top:
                        x, top, moved = y, v, True
                        break
            if not moved:
                break
    v, a, b = value(x)
    return x, (v - b) / (1 - b), (v - a) / (1 - a)


def seeds(c, ways):
    """First guesses: each ship alone at the best place near its way, then the other beside it"""
    middle = c.mean(0)
    f = fit(c[len(c) // 2 - 1 : len(c) // 2 + 1].mean(0), ways[:, len(c) // 2])
    out = [(f[0], 0, f[4], f[1], 0, f[5]), (0, 0, 5, 0, 0, 5)]
    out += [(p, 0, h, q, 0, g) for p in (-10, 0, 10) for q in (-10, 0, 10) for h in (0, 20) for g in (0, 20)]
    return out
